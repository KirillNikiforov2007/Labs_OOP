import sys
import tkinter as tk
from collections import deque

import winipc
from utils import parse_points, plot_graph, unpack_ints


class Object3Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Object3 — графік")
        self.geometry("640x480")

        self.queue = deque()
        self.points = []
        self.message_window = winipc.MessageWindow(winipc.OBJ3_CLASS, self.on_message)

        self.info = tk.Label(self, text="Очікування команди від Lab6...", anchor="w")
        self.info.pack(fill="x", padx=6, pady=4)

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.redraw)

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
                if command == winipc.CMD_PLOT:
                    self.plot(data)
        except Exception as error:
            self.info.config(text=f"Помилка: {error}")
        self.after(30, self.poll)

    def plot(self, data):
        count, left, top, width, height = unpack_ints(data)
        self.geometry(f"{width}x{height}+{left}+{top}")
        self.deiconify()
        self.lift()

        text = winipc.clipboard_get_text(self.message_window.hwnd)
        self.points = parse_points(text)
        self.info.config(text=f"Прочитано з Clipboard точок: {len(self.points)} (очікувалось {count})")
        self.redraw()

    def redraw(self, event=None):
        plot_graph(self.canvas, self.canvas.winfo_width(), self.canvas.winfo_height(), self.points)

    def close(self):
        self.message_window.destroy()
        self.destroy()


if __name__ == "__main__":
    if winipc.find_window(winipc.OBJ3_CLASS):
        sys.exit(0)
    Object3Window().mainloop()