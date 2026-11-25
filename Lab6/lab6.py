import os
import subprocess
import sys
import time
import tkinter as tk
from collections import deque
from tkinter import messagebox

import winipc as w
from utils import pack_ints

HERE = os.path.dirname(os.path.abspath(__file__))
OBJECTS = {"Object2": w.OBJ2_CLASS, "Object3": w.OBJ3_CLASS}
LEFT_W = 360


def python_exe():
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), "pythonw.exe")
    return pyw if os.path.exists(pyw) else exe


class ParamDialog(tk.Toplevel):
    FIELDS = [("nPoint", "20"), ("xMin", "0"), ("xMax", "100"), ("yMin", "-50"), ("yMax", "50")]

    def __init__(self, master, on_ok):
        super().__init__(master)
        self.title("Параметри")
        self.resizable(False, False)
        self.transient(master)
        self.on_ok = on_ok
        self.entries = {}
        for r, (name, default) in enumerate(self.FIELDS):
            tk.Label(self, text=name).grid(row=r, column=0, padx=8, pady=3, sticky="e")
            e = tk.Entry(self, width=12)
            e.insert(0, default)
            e.grid(row=r, column=1, padx=8, pady=3)
            self.entries[name] = e
        bf = tk.Frame(self)
        bf.grid(row=len(self.FIELDS), column=0, columnspan=2, pady=8)
        tk.Button(bf, text="Так", width=10, command=self.ok).pack(side="left", padx=6)
        tk.Button(bf, text="Відміна", width=10, command=self.destroy).pack(side="left", padx=6)
        self.bind("<Return>", lambda _e: self.ok())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.grab_set()
        self.entries["nPoint"].focus_set()

    def ok(self):
        try:
            v = {k: int(e.get()) for k, e in self.entries.items()}
        except ValueError:
            messagebox.showerror("Помилка", "Усі параметри мають бути цілими числами", parent=self)
            return
        if not 1 <= v["nPoint"] <= 10000 or v["xMin"] > v["xMax"] or v["yMin"] > v["yMax"]:
            messagebox.showerror("Помилка", "Потрібно: 1 ≤ nPoint ≤ 10000, xMin ≤ xMax, yMin ≤ yMax", parent=self)
            return
        self.destroy()
        self.on_ok(v)


class Lab6App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Lab6 - менеджер")
        ax, ay, aw, ah = w.work_area()
        self.area = (ax, ay, aw, ah)
        self.root.geometry(f"{LEFT_W}x{ah}+{ax}+{ay}")

        self.queue = deque()
        self.msgwin = w.MessageWindow(w.LAB6_CLASS, self.on_message)
        self.launched = {}
        self.busy = False
        self.params = None
        self.timeout_id = None

        bar = tk.Menu(self.root)
        file_m, work_m = tk.Menu(bar, tearoff=0), tk.Menu(bar, tearoff=0)
        file_m.add_command(label="Вихід", command=self.on_close)
        work_m.add_command(label="Виконати...", command=self.open_dialog)
        bar.add_cascade(label="Файл", menu=file_m)
        bar.add_cascade(label="Робота", menu=work_m)
        self.root.config(menu=bar)

        self.logbox = tk.Text(self.root, state="disabled", wrap="word")
        self.logbox.pack(fill="both", expand=True)
        self.log("Готово. Меню «Робота → Виконати...».")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(30, self.poll)

    def log(self, text):
        self.logbox.config(state="normal")
        self.logbox.insert("end", time.strftime("%H:%M:%S ") + text + "\n")
        self.logbox.see("end")
        self.logbox.config(state="disabled")

    def on_message(self, msg, wparam, lparam):
        if msg == w.MSG_DATA_READY:
            self.queue.append(("ready", wparam))
            return 0
        return None

    def poll(self):
        while self.queue:
            kind, value = self.queue.popleft()
            if kind == "ready":
                self.on_ready(value)
        self.root.after(30, self.poll)

    def open_dialog(self):
        if self.busy:
            return
        ParamDialog(self.root, self.start_job)

    def start_job(self, params):
        self.busy = True
        self.params = params
        self.t0 = time.time()
        self.noted = set()
        self.log(f"Параметри: {params}")
        self.wait_objects()

    def wait_objects(self):
        missing = False
        for name, cls in OBJECTS.items():
            if w.find_window(cls):
                if name not in self.noted:
                    self.noted.add(name)
                    self.log(f"{name} уже запущено - використовую його")
                continue
            missing = True
            p = self.launched.get(name)
            if p is None or p.poll() is not None:
                self.launched[name] = subprocess.Popen([python_exe(), os.path.join(HERE, name + ".py")], cwd=HERE)
                self.log(f"Запуск {name}")
        if not missing:
            self.send_generate()
        elif time.time() - self.t0 > 15:
            self.fail("Не вдалося дочекатися запуску Object2/Object3")
        else:
            self.root.after(100, self.wait_objects)

    def send_generate(self):
        ax, ay, aw, ah = self.area
        rest = aw - LEFT_W
        w2 = int(rest * 0.4)
        self.rect2 = (ax + LEFT_W, ay, w2, ah)
        self.rect3 = (ax + LEFT_W + w2, ay, rest - w2, ah)
        p = self.params
        payload = pack_ints(p["nPoint"], p["xMin"], p["xMax"], p["yMin"], p["yMax"], *self.rect2)
        w.send_copydata(w.find_window(w.OBJ2_CLASS), w.CMD_GENERATE, payload, self.msgwin.hwnd)
        self.log("Lab6 -> Object2: CMD_GENERATE (параметри + розташування вікна)")
        self.timeout_id = self.root.after(10000, lambda: self.fail("Object2 не відповів"))

    def on_ready(self, n):
        if not self.busy:
            return
        if self.timeout_id:
            self.root.after_cancel(self.timeout_id)
            self.timeout_id = None
        self.log(f"Object2 -> Lab6: MSG_DATA_READY, nPoint={n}")
        hwnd3 = w.find_window(w.OBJ3_CLASS)
        if not hwnd3:
            self.fail("Object3 не знайдено")
            return
        w.send_copydata(hwnd3, w.CMD_PLOT, pack_ints(n, *self.rect3), self.msgwin.hwnd)
        self.log("Lab6 -> Object3: CMD_PLOT (читати Clipboard, малювати графік)")
        self.busy = False
        self.log("Готово. Можна виконати ще раз.")

    def fail(self, text):
        self.busy = False
        self.log("ПОМИЛКА: " + text)

    def on_close(self):
        for cls in OBJECTS.values():
            hwnd = w.find_window(cls)
            if hwnd:
                w.post_message(hwnd, w.MSG_QUIT)
        for p in self.launched.values():
            try:
                p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                p.kill()
        self.msgwin.destroy()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Lab6App().run()