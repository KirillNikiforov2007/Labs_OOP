import os
import tkinter as tk

import tooltip

ICONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")


class ShapeToolbar(tk.Frame):
    def __init__(self, parent, types, type_var, on_select):
        super().__init__(parent, borderwidth=1, relief="raised")
        self.icons = {}
        self.tips = []

        for key, label, shape_class in types:
            icon = tk.PhotoImage(file=os.path.join(ICONS_DIR, key + ".png"))
            self.icons[key] = icon
            button = tk.Radiobutton(
                self, image=icon, variable=type_var, value=key,
                indicatoron=False, selectcolor="#cfe2f3",
                padx=4, pady=4, command=lambda key=key: on_select(key),
            )
            button.pack(side="left", padx=2, pady=2)
            self.tips.append(tooltip.ToolTip(button, label))