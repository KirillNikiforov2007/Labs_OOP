import os
import subprocess
import sys
import time
import tkinter as tk
from collections import deque
from tkinter import messagebox

import winipc
from utils import pack_ints

HERE = os.path.dirname(os.path.abspath(__file__))
OBJECTS = {"object2": winipc.OBJ2_CLASS, "object3": winipc.OBJ3_CLASS}
MANAGER_WIDTH = 360
START_TIMEOUT = 15
READY_TIMEOUT = 10000


def python_executable():
    executable = sys.executable
    windowed = os.path.join(os.path.dirname(executable), "pythonw.exe")
    return windowed if os.path.exists(windowed) else executable


class ParamDialog(tk.Toplevel):
    FIELDS = [("nPoint", "20"), ("xMin", "0"), ("xMax", "100"), ("yMin", "-50"), ("yMax", "50")]

    def __init__(self, parent, on_ok):
        super().__init__(parent)
        self.title("Параметри")
        self.resizable(False, False)
        self.transient(parent)
        self.on_ok = on_ok
        self.entries = {}

        for row, (name, default) in enumerate(self.FIELDS):
            tk.Label(self, text=name).grid(row=row, column=0, padx=8, pady=3, sticky="e")
            entry = tk.Entry(self, width=12)
            entry.insert(0, default)
            entry.grid(row=row, column=1, padx=8, pady=3)
            self.entries[name] = entry

        buttons = tk.Frame(self)
        buttons.grid(row=len(self.FIELDS), column=0, columnspan=2, pady=8)
        tk.Button(buttons, text="Так", width=10, command=self.accept).pack(side="left", padx=6)
        tk.Button(buttons, text="Відміна", width=10, command=self.destroy).pack(side="left", padx=6)

        self.bind("<Return>", lambda event: self.accept())
        self.bind("<Escape>", lambda event: self.destroy())
        self.grab_set()
        self.entries["nPoint"].focus_set()

    def accept(self):
        try:
            values = {name: int(entry.get()) for name, entry in self.entries.items()}
        except ValueError:
            messagebox.showerror("Помилка", "Усі параметри мають бути цілими числами", parent=self)
            return
        if not 1 <= values["nPoint"] <= 10000 or values["xMin"] > values["xMax"] or values["yMin"] > values["yMax"]:
            messagebox.showerror("Помилка", "Потрібно: 1 ≤ nPoint ≤ 10000, xMin ≤ xMax, yMin ≤ yMax", parent=self)
            return
        self.destroy()
        self.on_ok(values)


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab6 — менеджер")

        left, top, width, height = winipc.work_area()
        self.area = (left, top, width, height)
        self.geometry(f"{MANAGER_WIDTH}x{height}+{left}+{top}")

        self.queue = deque()
        self.message_window = winipc.MessageWindow(winipc.LAB6_CLASS, self.on_message)
        self.launched = {}
        self.noted = set()
        self.busy = False
        self.params = None
        self.started = 0
        self.timeout_id = None
        self.rect2 = None
        self.rect3 = None

        self.create_menu()

        self.log_box = tk.Text(self, state="disabled", wrap="word")
        self.log_box.pack(fill="both", expand=True)
        self.log("Готово. Меню «Робота → Виконати...».")

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(30, self.poll)

    def create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Вихід", command=self.on_close)

        work_menu = tk.Menu(menubar, tearoff=False)
        work_menu.add_command(label="Виконати...", command=self.open_dialog)

        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Робота", menu=work_menu)
        self.config(menu=menubar)

    def log(self, text):
        self.log_box.config(state="normal")
        self.log_box.insert("end", time.strftime("%H:%M:%S ") + text + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def on_message(self, msg, wparam, lparam):
        if msg == winipc.MSG_DATA_READY:
            self.queue.append(wparam)
            return 0
        return None

    def poll(self):
        while self.queue:
            self.on_ready(self.queue.popleft())
        self.after(30, self.poll)

    def open_dialog(self):
        if not self.busy:
            ParamDialog(self, self.start_job)

    def start_job(self, params):
        self.busy = True
        self.params = params
        self.started = time.time()
        self.noted = set()
        self.log(f"Параметри: {params}")
        self.wait_objects()

    def wait_objects(self):
        missing = False
        for name, class_name in OBJECTS.items():
            if winipc.find_window(class_name):
                if name not in self.noted:
                    self.noted.add(name)
                    self.log(f"{name} уже запущено — використовую його")
                continue
            missing = True
            process = self.launched.get(name)
            if process is None or process.poll() is not None:
                script = os.path.join(HERE, name + ".py")
                self.launched[name] = subprocess.Popen([python_executable(), script], cwd=HERE)
                self.log(f"Запуск {name}")
        if not missing:
            self.send_generate()
        elif time.time() - self.started > START_TIMEOUT:
            self.fail("Не вдалося дочекатися запуску Object2/Object3")
        else:
            self.after(100, self.wait_objects)

    def send_generate(self):
        left, top, width, height = self.area
        rest = width - MANAGER_WIDTH
        width2 = int(rest * 0.4)
        self.rect2 = (left + MANAGER_WIDTH, top, width2, height)
        self.rect3 = (left + MANAGER_WIDTH + width2, top, rest - width2, height)

        p = self.params
        payload = pack_ints(p["nPoint"], p["xMin"], p["xMax"], p["yMin"], p["yMax"], *self.rect2)
        winipc.send_copydata(winipc.find_window(winipc.OBJ2_CLASS), winipc.CMD_GENERATE, payload, self.message_window.hwnd)
        self.log("Lab6 → Object2: CMD_GENERATE (параметри + розташування вікна)")
        self.timeout_id = self.after(READY_TIMEOUT, lambda: self.fail("Object2 не відповів"))

    def on_ready(self, count):
        if not self.busy:
            return
        if self.timeout_id is not None:
            self.after_cancel(self.timeout_id)
            self.timeout_id = None
        self.log(f"Object2 → Lab6: MSG_DATA_READY, nPoint={count}")

        hwnd3 = winipc.find_window(winipc.OBJ3_CLASS)
        if not hwnd3:
            self.fail("Object3 не знайдено")
            return
        winipc.send_copydata(hwnd3, winipc.CMD_PLOT, pack_ints(count, *self.rect3), self.message_window.hwnd)
        self.log("Lab6 → Object3: CMD_PLOT (читати Clipboard, малювати графік)")
        self.busy = False
        self.log("Готово. Можна виконати ще раз.")

    def fail(self, text):
        self.busy = False
        self.log("ПОМИЛКА: " + text)

    def on_close(self):
        for class_name in OBJECTS.values():
            hwnd = winipc.find_window(class_name)
            if hwnd:
                winipc.post_message(hwnd, winipc.MSG_QUIT)
        for process in self.launched.values():
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
        self.message_window.destroy()
        self.destroy()


if __name__ == "__main__":
    MainWindow().mainloop()