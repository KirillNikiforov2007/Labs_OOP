import random
import sys
import tkinter as tk
from collections import deque
from tkinter import ttk

import winipc
from utils import format_points, unpack_ints


class Object2Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Object2 — дані")
        self.geometry("360x480")

        self.queue = deque()
        self.message_window = winipc.MessageWindow(winipc.OBJ2_CLASS, self.on_message)

        self.info = tk.Label(self, text="Очікування команди від Lab6...", anchor="w")
        self.info.pack(fill="x", padx=6, pady=4)

        frame = tk.Frame(self)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(frame, columns=("number", "x", "y"), show="headings")
        for name, title, width in (("number", "№", 60), ("x", "x", 100), ("y", "y", 100)):
            self.tree.heading(name, text=title)
            self.tree.column(name, width=width, anchor="center")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(30, self.poll)

    def on_message(self, msg, wparam, lparam):
        if msg == winipc.WM_COPYDATA:
            command, data = winipc.read_copydata(lparam)
            self.queue.append((command, data))
            return 1
        if msg == winipc.MSG_QUIT:
            self.queue.append((-1, b""))
            return 0
        return None

    def poll(self):
        try:
            while self.queue:
                command, data = self.queue.popleft()
                if command == -1:
                    self.close()
                    return
                if command == winipc.CMD_GENERATE:
                    self.generate(data)
        except Exception as error:
            self.info.config(text=f"Помилка: {error}")
        self.after(30, self.poll)

    def generate(self, data):
        count, x_min, x_max, y_min, y_max, left, top, width, height = unpack_ints(data)
        self.geometry(f"{width}x{height}+{left}+{top}")
        self.deiconify()
        self.lift()

        points = [(random.randint(x_min, x_max), random.randint(y_min, y_max)) for _ in range(count)]

        self.tree.delete(*self.tree.get_children())
        for number, (x, y) in enumerate(points, 1):
            self.tree.insert("", "end", values=(number, x, y))
        self.info.config(text=f"Згенеровано {count} пар: x ∈ [{x_min}; {x_max}], y ∈ [{y_min}; {y_max}]")

        winipc.clipboard_set_text(self.message_window.hwnd, format_points(points))
        manager = winipc.find_window(winipc.LAB6_CLASS)
        if manager:
            winipc.post_message(manager, winipc.MSG_DATA_READY, count, self.message_window.hwnd)

    def close(self):
        self.message_window.destroy()
        self.destroy()


if __name__ == "__main__":
    if winipc.find_window(winipc.OBJ2_CLASS):
        sys.exit(0)
    Object2Window().mainloop()