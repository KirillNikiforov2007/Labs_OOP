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

    def __init__(self, master, index, tip, command):
        super().__init__(master, width=self.S, height=self.S, relief="raised", borderwidth=2,
                         highlightthickness=0, cursor="hand2")
        self.index = index
        self._draw_icon()
        self.bind("<Button-1>", lambda _e: command(index))
        Tooltip(self, tip)

    def select(self, on):
        self.configure(relief="sunken" if on else "raised", bg="#d0d8e8" if on else "#f0f0f0")

    def _draw_icon(self):
        c, i = self.create_line, self.index
        if i == 0:
            self.create_oval(13, 13, 19, 19, fill="black")
        elif i == 1:
            c(6, 24, 24, 6)
        elif i == 2:
            self.create_rectangle(6, 9, 24, 21)
        elif i == 3:
            self.create_oval(6, 8, 24, 22)
        elif i == 4:
            c(9, 21, 21, 9)
            self.create_oval(5, 19, 11, 25)
            self.create_oval(19, 5, 25, 11)
        elif i == 5:
            self.create_rectangle(6, 12, 19, 25)
            self.create_rectangle(11, 6, 24, 19)
            for a, b, p, q in ((6, 12, 11, 6), (19, 12, 24, 6), (6, 25, 11, 19), (19, 25, 24, 19)):
                c(a, b, p, q)


class AppToolbar(tk.Frame):
    def __init__(self, master, names, on_select):
        super().__init__(master, relief="groove", borderwidth=1)
        self.buttons = [ToolButton(self, i, n, on_select) for i, n in enumerate(names)]
        for b in self.buttons:
            b.pack(side="left", padx=2, pady=2)

    def select(self, index):
        for b in self.buttons:
            b.select(b.index == index)