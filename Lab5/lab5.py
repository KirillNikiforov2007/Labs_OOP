import tkinter as tk
from tkinter import filedialog, messagebox

import editor
import my_table
import shape_types
import toolbar

TABLE_COLUMNS = ("Тип", "x1", "y1", "x2", "y2")
FILE_TYPES = [("Текстові файли", "*.txt")]


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("800x600")

        self.type_var = tk.StringVar()
        self.table_var = tk.BooleanVar(value=False)
        self.table = None

        self.create_menu()

        self.toolbar = toolbar.ShapeToolbar(self, shape_types.TYPES, self.type_var, self.select_type)
        self.toolbar.pack(side="top", fill="x")

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)

        self.editor = editor.ShapeEditor.get_instance(self.canvas)
        self.editor.add_listener(self.refresh_table)
        self.select_type(shape_types.TYPES[0][0])

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Зберегти...", command=self.save_file)
        file_menu.add_command(label="Завантажити...", command=self.load_file)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.on_close)

        objects_menu = tk.Menu(menubar, tearoff=False)
        for key, label, shape_class in shape_types.TYPES:
            objects_menu.add_command(label=label, command=lambda key=key: self.select_type(key))

        window_menu = tk.Menu(menubar, tearoff=False)
        window_menu.add_checkbutton(label="Таблиця об’єктів", variable=self.table_var, command=self.toggle_table)

        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="Про програму", command=self.show_about)

        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Об’єкти", menu=objects_menu)
        menubar.add_cascade(label="Вікно", menu=window_menu)
        menubar.add_cascade(label="Довідка", menu=help_menu)
        self.config(menu=menubar)

    def select_type(self, key):
        self.editor.set_type(key)
        self.type_var.set(key)
        self.title(f"Lab5 — {shape_types.LABELS[key]}")

    def show_about(self):
        messagebox.showinfo("Довідка", "Lab5. Багатовіконний графічний редактор")

    def toggle_table(self):
        if self.table_var.get():
            self.table = my_table.TableWindow(
                self, TABLE_COLUMNS, self.editor.select, self.editor.remove, self.table_closed,
            )
            self.table.set_rows(self.editor.rows())
        elif self.table is not None:
            self.table.close()

    def table_closed(self):
        self.table = None
        self.table_var.set(False)

    def refresh_table(self):
        if self.table is not None:
            self.table.set_rows(self.editor.rows())

    def save_file(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=FILE_TYPES)
        if path:
            self.editor.save(path)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=FILE_TYPES)
        if path:
            loaded, skipped = self.editor.load(path)
            if skipped:
                messagebox.showwarning("Lab5", f"Завантажено: {loaded}, пропущено рядків: {skipped}")

    def on_press(self, event):
        self.editor.press(event.x, event.y)

    def on_move(self, event):
        self.editor.drag(event.x, event.y)

    def on_release(self, event):
        if not self.editor.release(event.x, event.y):
            messagebox.showinfo("Lab5", f"Масив заповнений: {editor.SIZE} об’єктів")

    def on_close(self):
        if self.table is not None:
            self.table.close()
        editor.ShapeEditor.release_instance()
        self.destroy()


if __name__ == "__main__":
    MainWindow().mainloop()