import tkinter as tk
from tkinter import ttk


class TableWindow(tk.Toplevel):
    def __init__(self, parent, columns, on_select, on_delete, on_close):
        super().__init__(parent)
        self.title("Таблиця об’єктів")
        self.geometry("460x320")
        self.on_select = on_select
        self.on_delete = on_delete
        self.on_close = on_close
        self.protocol("WM_DELETE_WINDOW", self.close)

        frame = tk.Frame(self)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(frame, columns=("number",) + tuple(columns), show="headings", selectmode="browse")
        self.tree.heading("number", text="№")
        self.tree.column("number", width=40, anchor="center")
        for position, name in enumerate(columns):
            self.tree.heading(name, text=name)
            self.tree.column(name, width=150 if position == 0 else 60, anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Button(self, text="Видалити вибраний", command=self.handle_delete).pack(fill="x")

        self.tree.bind("<<TreeviewSelect>>", self.handle_select)
        self.tree.bind("<Delete>", self.handle_delete)

    def set_rows(self, rows):
        self.tree.delete(*self.tree.get_children())
        for index, row in enumerate(rows):
            self.tree.insert("", "end", iid=str(index), values=(index + 1,) + tuple(row))

    def selected_index(self):
        selection = self.tree.selection()
        return int(selection[0]) if selection else None

    def handle_select(self, event=None):
        self.on_select(self.selected_index())

    def handle_delete(self, event=None):
        index = self.selected_index()
        if index is not None:
            self.on_delete(index)

    def close(self):
        self.destroy()
        self.on_close()