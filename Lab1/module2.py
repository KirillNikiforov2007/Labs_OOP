import tkinter as tk
from tkinter import ttk

import utils

TITLE = "Вибір числа"
PROMPT = "Виберіть число від 1 до 100:"

MIN_VALUE = 1
MAX_VALUE = 100
PAGE_SIZE = 10
TOTAL_RANGE = MAX_VALUE - MIN_VALUE + PAGE_SIZE


class ScrollDialog:
    def __init__(self, parent, on_ok):
        self.on_ok = on_ok
        self.value = MIN_VALUE

        self.window = utils.make_dialog(parent, TITLE)
        body = ttk.Frame(self.window, padding=16)
        body.pack(fill="both", expand=True)

        ttk.Label(body, text=PROMPT).pack(anchor="w")
        self.value_label = ttk.Label(body, text=str(self.value), font=("Segoe UI", 16, "bold"))
        self.value_label.pack(pady=6)

        self.scrollbar = tk.Scrollbar(body, orient="horizontal", width=18, command=self.on_scroll)
        self.scrollbar.pack(fill="x", pady=4, ipadx=120)
        self.update_scrollbar()

        buttons = ttk.Frame(body)
        buttons.pack(anchor="e", pady=(12, 0))
        ttk.Button(buttons, text="Так", command=self.accept).pack(side="left", padx=4)
        ttk.Button(buttons, text="Відміна", command=self.cancel).pack(side="left")

        self.window.bind("<Return>", lambda event: self.accept())
        self.window.bind("<Escape>", lambda event: self.cancel())
        self.window.protocol("WM_DELETE_WINDOW", self.cancel)

        utils.show_dialog(self.window, parent)

    def set_value(self, value):
        self.value = max(MIN_VALUE, min(MAX_VALUE, int(value)))
        self.value_label.config(text=str(self.value))
        self.update_scrollbar()

    def update_scrollbar(self):
        start = (self.value - MIN_VALUE) / TOTAL_RANGE
        self.scrollbar.set(start, start + PAGE_SIZE / TOTAL_RANGE)

    def on_scroll(self, action, *args):
        if action == "moveto":
            self.set_value(round(float(args[0]) * TOTAL_RANGE) + MIN_VALUE)
        elif action == "scroll":
            step = int(args[0])
            unit = args[1]
            self.set_value(self.value + step * (PAGE_SIZE if unit == "pages" else 1))

    def accept(self):
        self.window.destroy()
        self.on_ok(self.value)

    def cancel(self):
        self.window.destroy()


def show(parent, on_ok):
    return ScrollDialog(parent, on_ok).window