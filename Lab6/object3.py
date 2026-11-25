import sys
import tkinter as tk
from collections import deque

import winipc as w
from utils import parse_points, plot_graph, unpack_ints


class Object3:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Object3 - графік")
        self.root.geometry("640x480")
        self.queue = deque()
        self.points = []
        self.msgwin = w.MessageWindow(w.OBJ3_CLASS, self.on_message)

        self.info = tk.Label(self.root, text="Очікування команди від Lab6...", anchor="w")
        self.info.pack(fill="x", padx=6, pady=4)
        self.canvas = tk.Canvas(self.root, bg="white")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self.redraw())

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
                if cmd == w.CMD_PLOT:
                    self.plot(data)
        except Exception as e:
            self.info.config(text=f"Помилка: {e}")
        self.root.after(30, self.poll)

    def plot(self, data):
        n, x, y, wd, ht = unpack_ints(data)
        self.root.geometry(f"{wd}x{ht}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        text = w.clipboard_get_text(self.msgwin.hwnd)
        self.points = parse_points(text)
        self.info.config(text=f"Прочитано з Clipboard точок: {len(self.points)} (очікувалось {n})")
        self.redraw()

    def redraw(self):
        plot_graph(self.canvas, self.canvas.winfo_width(), self.canvas.winfo_height(), self.points)

    def close(self):
        self.msgwin.destroy()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    if w.find_window(w.OBJ3_CLASS):
        sys.exit(0)
    Object3().run()