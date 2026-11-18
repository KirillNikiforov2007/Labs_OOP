import tkinter as tk
from tkinter import messagebox

import editor


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab2")
        self.geometry("800x600")

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)

        self.editor = editor.ShapeEditor(self.canvas)
        self.type_vars = {key: tk.BooleanVar() for key, label, shape_class in editor.TYPES}

        self.create_menu()

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Вихід", command=self.destroy)

        objects_menu = tk.Menu(menubar, tearoff=False, postcommand=self.on_init_menu_popup)
        for key, label, shape_class in editor.TYPES:
            objects_menu.add_checkbutton(
                label=label,
                variable=self.type_vars[key],
                command=lambda key=key: self.select_type(key),
            )

        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="Про програму", command=self.show_about)

        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Об’єкти", menu=objects_menu)
        menubar.add_cascade(label="Довідка", menu=help_menu)
        self.config(menu=menubar)

    def on_init_menu_popup(self):
        for key, var in self.type_vars.items():
            var.set(key == self.editor.current_type)

    def select_type(self, key):
        self.editor.set_type(key)

    def show_about(self):
        messagebox.showinfo("Довідка", "Lab2. Графічний редактор об’єктів")

    def on_press(self, event):
        self.editor.press(event.x, event.y)

    def on_move(self, event):
        self.editor.drag(event.x, event.y)

    def on_release(self, event):
        if not self.editor.release(event.x, event.y):
            messagebox.showinfo("Lab2", f"Масив заповнений: {editor.SIZE} об’єктів")


if __name__ == "__main__":
    MainWindow().mainloop()