import tkinter as tk
from tkinter import messagebox

import editor
import toolbar


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("800x600")

        self.type_var = tk.StringVar()
        self.editor = None

        self.create_menu()

        self.toolbar = toolbar.ShapeToolbar(self, editor.TYPES, self.type_var, self.select_type)
        self.toolbar.pack(side="top", fill="x")

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)

        self.editor = editor.ShapeEditor(self.canvas)
        self.select_type(editor.TYPES[0][0])

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Вихід", command=self.on_close)

        objects_menu = tk.Menu(menubar, tearoff=False)
        for key, label, shape_class in editor.TYPES:
            objects_menu.add_command(label=label, command=lambda key=key: self.select_type(key))

        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="Про програму", command=self.show_about)

        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Об’єкти", menu=objects_menu)
        menubar.add_cascade(label="Довідка", menu=help_menu)
        self.config(menu=menubar)

    def select_type(self, key):
        self.editor.set_type(key)
        self.type_var.set(key)
        self.title(f"Lab4 — {editor.LABELS[key]}")

    def show_about(self):
        messagebox.showinfo("Довідка", "Lab4. Графічний редактор об’єктів")

    def on_press(self, event):
        self.editor.press(event.x, event.y)

    def on_move(self, event):
        self.editor.drag(event.x, event.y)

    def on_release(self, event):
        if not self.editor.release(event.x, event.y):
            messagebox.showinfo("Lab4", f"Масив заповнений: {editor.SIZE} об’єктів")

    def on_close(self):
        self.editor.clear()
        self.editor = None
        self.destroy()


if __name__ == "__main__":
    MainWindow().mainloop()