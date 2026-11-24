import tkinter as tk
from tkinter import messagebox
from editor import MyEditor, SHAPE_TYPES

NAMES = [t.name for t in SHAPE_TYPES]


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("900x600")
        self.editor = None
        self.var = tk.IntVar(value=0)

        self._build_menu()
        from toolbar import AppToolbar
        self.toolbar = AppToolbar(self.root, NAMES, self.select)
        self.toolbar.pack(side="top", fill="x")
        self.canvas = tk.Canvas(self.root, bg="white", cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<ButtonPress-1>", lambda e: self.editor.on_press(e.x, e.y))
        self.canvas.bind("<B1-Motion>", lambda e: self.editor.on_motion(e.x, e.y))
        self.canvas.bind("<ButtonRelease-1>", lambda e: self.editor.on_release(e.x, e.y))
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.start()

    def _build_menu(self):
        bar = tk.Menu(self.root)
        file_m, obj_m, help_m = tk.Menu(bar, tearoff=0), tk.Menu(bar, tearoff=0), tk.Menu(bar, tearoff=0)
        file_m.add_command(label="Вихід", command=self.on_close)
        for i, n in enumerate(NAMES):
            obj_m.add_radiobutton(label=n, variable=self.var, value=i, command=lambda i=i: self.select(i))
        help_m.add_command(label="Про програму",
                           command=lambda: messagebox.showinfo("Про програму", "Lab4: графічний редактор об'єктів"))
        bar.add_cascade(label="Файл", menu=file_m)
        bar.add_cascade(label="Об'єкти", menu=obj_m)
        bar.add_cascade(label="Довідка", menu=help_m)
        self.root.config(menu=bar)

    def start(self):
        self.editor = MyEditor(self.canvas)
        self.select(0)

    def select(self, index):
        self.editor.set_type(index)
        self.var.set(index)
        self.toolbar.select(index)
        self.root.title(f"Lab4 - {NAMES[index]}")

    def on_close(self):
        self.editor.destroy()
        self.editor = None
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()