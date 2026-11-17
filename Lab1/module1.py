import tkinter as tk
from tkinter import ttk

import utils

TITLE = "Введення тексту"
PROMPT = "Введіть рядок тексту:"
EMPTY_ERROR = "Рядок не може бути порожнім"


class TextDialog:
    def __init__(self, parent, on_ok):
        self.on_ok = on_ok
        self.text = tk.StringVar()

        self.window = utils.make_dialog(parent, TITLE)
        body = ttk.Frame(self.window, padding=16)
        body.pack(fill="both", expand=True)

        ttk.Label(body, text=PROMPT).pack(anchor="w")
        self.entry = ttk.Entry(body, textvariable=self.text, width=40)
        self.entry.pack(fill="x", pady=(6, 2))
        self.error_label = ttk.Label(body, text="", foreground="red")
        self.error_label.pack(anchor="w")

        buttons = ttk.Frame(body)
        buttons.pack(anchor="e", pady=(10, 0))
        ttk.Button(buttons, text="Так", command=self.accept).pack(side="left", padx=4)
        ttk.Button(buttons, text="Відміна", command=self.cancel).pack(side="left")

        self.window.bind("<Return>", lambda event: self.accept())
        self.window.bind("<Escape>", lambda event: self.cancel())
        self.window.protocol("WM_DELETE_WINDOW", self.cancel)

        utils.show_dialog(self.window, parent)
        self.entry.focus_set()

    def accept(self):
        value = self.text.get()
        if not value.strip():
            self.error_label.config(text=EMPTY_ERROR)
            self.entry.focus_set()
            return
        self.window.destroy()
        self.on_ok(value)

    def cancel(self):
        self.window.destroy()


def show(parent, on_ok):
    return TextDialog(parent, on_ok).window