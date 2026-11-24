import importlib
import tkinter as tk
from tkinter import filedialog, messagebox

SHAPE_MODULES = ("shapes",)
for _m in SHAPE_MODULES:
    importlib.import_module(_m)

from editor import MyEditor
from toolbar import AppToolbar
from my_table import TableWindow


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("900x600")
        self.var = tk.IntVar(value=0)
        self.table_var = tk.BooleanVar(value=False)
        self.table = None

        self.editor = MyEditor.get_instance()
        self.editor.add_listener(self.on_editor_event)
        self.names = [t.name for t in self.editor.types()]

        self._build_menu()
        self.toolbar = AppToolbar(self.root, self.editor.types(), self.select)
        self.toolbar.pack(side="top", fill="x")
        self.canvas = tk.Canvas(self.root, bg="white", cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)
        self.editor.attach(self.canvas)

        self.canvas.bind("<ButtonPress-1>", lambda e: self.editor.on_press(e.x, e.y))
        self.canvas.bind("<B1-Motion>", lambda e: self.editor.on_motion(e.x, e.y))
        self.canvas.bind("<ButtonRelease-1>", lambda e: self.editor.on_release(e.x, e.y))
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.select(0)

    def _build_menu(self):
        bar = tk.Menu(self.root)
        file_m, obj_m, win_m, help_m = (tk.Menu(bar, tearoff=0) for _ in range(4))
        file_m.add_command(label="Зберегти...", command=self.save)
        file_m.add_command(label="Завантажити...", command=self.load)
        file_m.add_separator()
        file_m.add_command(label="Вихід", command=self.on_close)
        for i, n in enumerate(self.names):
            obj_m.add_radiobutton(label=n, variable=self.var, value=i, command=lambda i=i: self.select(i))
        win_m.add_checkbutton(label="Таблиця об'єктів", variable=self.table_var, command=self.toggle_table)
        help_m.add_command(label="Про програму",
                           command=lambda: messagebox.showinfo("Про програму", "Lab5: багатовіконний редактор"))
        bar.add_cascade(label="Файл", menu=file_m)
        bar.add_cascade(label="Об'єкти", menu=obj_m)
        bar.add_cascade(label="Вікно", menu=win_m)
        bar.add_cascade(label="Довідка", menu=help_m)
        self.root.config(menu=bar)

    def select(self, index):
        self.editor.set_type(index)
        self.var.set(index)
        self.toolbar.select(index)
        self.root.title(f"Lab5 - {self.names[index]}")

    def toggle_table(self):
        if self.table_var.get():
            self.table = TableWindow(self.root, ("Тип", "x1", "y1", "x2", "y2"))
            self.table.on_select = self.editor.highlight
            self.table.on_delete = self.editor.remove
            self.table.on_close = self._table_closed
            self.table.set_rows(self.editor.rows())
        elif self.table:
            self.table.close()

    def _table_closed(self):
        self.table = None
        self.table_var.set(False)

    def on_editor_event(self, event, index=None):
        if self.table:
            self.table.set_rows(self.editor.rows())

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Текст", "*.txt")])
        if path:
            self.editor.save(path)

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("Текст", "*.txt")])
        if path:
            ok, bad = self.editor.load(path)
            if bad:
                messagebox.showwarning("Завантаження", f"Завантажено: {ok}, пропущено рядків: {bad}")

    def on_close(self):
        if self.table:
            self.table.close()
        MyEditor.release_instance()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()