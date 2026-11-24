import random
import sys
import tkinter as tk
from collections import deque
from tkinter import ttk

import winipc as w
from utils import format_points, unpack_ints


class Object2:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Object2 - дані")
        self.root.geometry("360x480")
        self.queue = deque()
        self.msgwin = w.MessageWindow(w.OBJ2_CLASS, self.on_message)

        self.info = tk.Label(self.root, text="Очікування команди від Lab6...", anchor="w")
        self.info.pack(fill="x", padx=6, pady=4)
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame, columns=("n", "x", "y"), show="headings")
        for c, t, wd in (("n", "№", 60), ("x", "x", 100), ("y", "y", 100)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=wd, anchor="center")
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(30, self.poll)

    def on_message(self, msg, wparam, lparam):
        if msg == w.WM_COPYDATA:
            cmd, data = w.read_copydata(lparam)
            self.queue.append((cmd, data))
            return 1
        if msg == w.MSG_QUIT:
            self.queue.append((-1, b""))
            return 0
        return None

    def poll(self):
        try:
            while self.queue:
                cmd, data = self.queue.popleft()
                if cmd == -1:
                    self.close()
                    return
                if cmd == w.CMD_GENERATE:
                    self.generate(data)
        except Exception as e:
            self.info.config(text=f"Помилка: {e}")
        self.root.after(30, self.poll)

    def generate(self, data):
        n, xmin, xmax, ymin, ymax, x, y, wd, ht = unpack_ints(data)
        self.root.geometry(f"{wd}x{ht}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        pts = [(random.randint(xmin, xmax), random.randint(ymin, ymax)) for _ in range(n)]

        self.tree.delete(*self.tree.get_children())
        for i, (px, py) in enumerate(pts, 1):
            self.tree.insert("", "end", values=(i, px, py))
        self.info.config(text=f"Згенеровано {n} пар: x∈[{xmin};{xmax}], y∈[{ymin};{ymax}]")

        w.clipboard_set_text(self.msgwin.hwnd, format_points(pts))
        lab6 = w.find_window(w.LAB6_CLASS)
        if lab6:
            w.post_message(lab6, w.MSG_DATA_READY, n, self.msgwin.hwnd)

    def close(self):
        self.msgwin.destroy()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    if w.find_window(w.OBJ2_CLASS):
        sys.exit(0)
    Object2().run()