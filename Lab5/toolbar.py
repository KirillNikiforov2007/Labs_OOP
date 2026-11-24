import tkinter as tk


class Tooltip:
    def __init__(self, widget, text):
        self.widget, self.text, self.tip, self.job = widget, text, None, None
        widget.bind("<Enter>", self._enter, add="+")
        widget.bind("<Leave>", self._leave, add="+")
        widget.bind("<ButtonPress>", self._leave, add="+")

    def _enter(self, _):
        self.job = self.widget.after(500, self._show)

    def _show(self):
        x = self.widget.winfo_rootx() + 4
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        tk.Label(self.tip, text=self.text, bg="#ffffe0", relief="solid", borderwidth=1).pack()

    def _leave(self, _=None):
        if self.job:
            self.widget.after_cancel(self.job)
            self.job = None
        if self.tip:
            self.tip.destroy()
            self.tip = None


class ToolButton(tk.Canvas):
    S = 30

    def __init__(self, master, index, shape_cls, command):
        super().__init__(master, width=self.S, height=self.S, relief="raised", borderwidth=2,
                         highlightthickness=0, cursor="hand2", bg="#f0f0f0")
        self.index = index
        shape_cls.icon(self)
        self.bind("<Button-1>", lambda _e: command(index))
        Tooltip(self, shape_cls.name)

    def select(self, on):
        self.configure(relief="sunken" if on else "raised", bg="#d0d8e8" if on else "#f0f0f0")


class AppToolbar(tk.Frame):
    def __init__(self, master, shape_types, on_select):
        super().__init__(master, relief="groove", borderwidth=1)
        self.buttons = [ToolButton(self, i, t, on_select) for i, t in enumerate(shape_types)]
        for b in self.buttons:
            b.pack(side="left", padx=2, pady=2)

    def select(self, index):
        for b in self.buttons:
            b.select(b.index == index)