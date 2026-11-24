import tkinter as tk
from tkinter import ttk


class TableWindow:
    def __init__(self, master, columns, title="Таблиця об'єктів"):
        self.on_select = None
        self.on_delete = None
        self.on_close = None

        self.win = tk.Toplevel(master)
        self.win.title(title)
        self.win.geometry("420x320")
        self.win.protocol("WM_DELETE_WINDOW", self.close)

        frame = tk.Frame(self.win)
        frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame, columns=("n",) + tuple(columns), show="headings", selectmode="browse")
        self.tree.heading("n", text="№")
        self.tree.column("n", width=40, anchor="center")
        for c in columns:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=70 if c != columns[0] else 150, anchor="center")
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        tk.Button(self.win, text="Видалити вибраний", command=self._delete).pack(fill="x")
        self.tree.bind("<<TreeviewSelect>>", self._selected)
        self.tree.bind("<Delete>", lambda _e: self._delete())

    def set_rows(self, rows):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            self.tree.insert("", "end", iid=str(i), values=(i + 1,) + tuple(row))

    def _current(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _selected(self, _e=None):
        if self.on_select:
            self.on_select(self._current())

    def _delete(self):
        i = self._current()
        if i is not None and self.on_delete:
            self.on_delete(i)

    def close(self):
        self.win.destroy()
        if self.on_close:
            self.on_close()