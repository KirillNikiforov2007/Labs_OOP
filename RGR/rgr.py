import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

from diagram import Diagram
from layout import GridLayout, LayeredLayout
from renderer import CanvasRenderer, SvgRenderer
from source_parser import ProjectParser

LAYOUTS = {
    "layered": ("Ієрархічне", LayeredLayout),
    "grid": ("Сітка за модулями", GridLayout),
}

LEGEND = (
    "Лінія з порожнім трикутником — успадкування (дочірній → базовий)\n"
    "Лінія з чорним ромбом — композиція (клас створює об’єкт іншого класу)\n"
    "Лінія зі стрілкою — асоціація (клас використовує інший клас)\n\n"
    "+ публічний   # захищений (_x)   - приватний (__x)\n"
    "Блакитний блок і курсив — абстрактний клас\n\n"
    "Клік — виділення класу, перетягування — переміщення,\n"
    "колесо миші — масштаб."
)


class MainWindow(tk.Tk):
    def __init__(self, path=None):
        super().__init__()
        self.title("Діаграми класів проєкту")
        self.geometry("1100x750")
        self.diagram = None
        self.scale = 1.0
        self.dragged = None
        self.last = (0.0, 0.0)
        self.layout_var = tk.StringVar(value="layered")
        self.status_var = tk.StringVar(value="Файл → Відкрити проєкт...")

        self.create_menu()
        tk.Label(self, textvariable=self.status_var, anchor="w", relief="sunken").pack(side="bottom", fill="x")
        self.create_canvas()

        self.show_hint()
        self.after(100, lambda: self.open_path(path) if path else self.open_project())

    def create_menu(self):
        bar = tk.Menu(self)

        file_menu = tk.Menu(bar, tearoff=False)
        file_menu.add_command(label="Відкрити проєкт...", command=self.open_project)
        file_menu.add_command(label="Зберегти як SVG...", command=self.export_svg)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.destroy)

        view_menu = tk.Menu(bar, tearoff=False)
        for key, (title, strategy) in LAYOUTS.items():
            view_menu.add_radiobutton(label=title, variable=self.layout_var, value=key, command=self.relayout)
        view_menu.add_separator()
        view_menu.add_command(label="Збільшити", command=lambda: self.zoom(1.1))
        view_menu.add_command(label="Зменшити", command=lambda: self.zoom(1 / 1.1))
        view_menu.add_command(label="Масштаб 100%", command=lambda: self.zoom(1 / self.scale))

        help_menu = tk.Menu(bar, tearoff=False)
        help_menu.add_command(label="Умовні позначення", command=lambda: messagebox.showinfo("Умовні позначення", LEGEND))

        bar.add_cascade(label="Файл", menu=file_menu)
        bar.add_cascade(label="Вигляд", menu=view_menu)
        bar.add_cascade(label="Довідка", menu=help_menu)
        self.config(menu=bar)

    def create_canvas(self):
        frame = tk.Frame(self)
        frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(frame, bg="white", highlightthickness=0, cursor="hand2")
        horizontal = tk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        vertical = tk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
        horizontal.pack(side="bottom", fill="x")
        vertical.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.renderer = CanvasRenderer(self.canvas)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<MouseWheel>", self.on_wheel)
        self.canvas.bind("<Button-4>", self.on_wheel)
        self.canvas.bind("<Button-5>", self.on_wheel)

    def show_hint(self):
        self.canvas.create_text(20, 20, anchor="nw", text="Оберіть теку з Python-проєктом: Файл → Відкрити проєкт...")

    def open_project(self):
        path = filedialog.askdirectory(title="Оберіть теку проєкту")
        if path:
            self.open_path(path)

    def open_path(self, path):
        model = ProjectParser(path).parse()
        if not model.classes:
            messagebox.showinfo("Діаграма класів", "У проєкті не знайдено жодного класу.")
            return
        self.diagram = Diagram(model)
        self.title(f"Діаграми класів — {os.path.basename(os.path.abspath(path))}")
        self.status_var.set(f"Класів: {len(model.classes)}, зв’язків: {len(model.relations)}")
        self.relayout()

    def relayout(self):
        if self.diagram is None:
            return
        LAYOUTS[self.layout_var.get()][1]().arrange(self.diagram)
        self.redraw()

    def redraw(self):
        self.renderer.scale = self.scale
        self.canvas.delete("all")
        self.diagram.draw(self.renderer)
        left, top, right, bottom = self.canvas.bbox("all")
        self.canvas.configure(scrollregion=(left - 30, top - 30, right + 30, bottom + 30))

    def to_model(self, event):
        return self.canvas.canvasx(event.x) / self.scale, self.canvas.canvasy(event.y) / self.scale

    def on_press(self, event):
        if self.diagram is None:
            return
        x, y = self.to_model(event)
        self.dragged = self.diagram.box_at(x, y)
        self.last = (x, y)
        self.diagram.selected = self.dragged.info.name if self.dragged else None
        self.redraw()

    def on_move(self, event):
        if self.dragged is None:
            return
        x, y = self.to_model(event)
        self.dragged.x += x - self.last[0]
        self.dragged.y += y - self.last[1]
        self.last = (x, y)
        self.redraw()

    def on_release(self, event):
        self.dragged = None

    def on_wheel(self, event):
        self.zoom(1.1 if event.delta > 0 or event.num == 4 else 1 / 1.1)

    def zoom(self, factor):
        if self.diagram is not None:
            self.scale = min(3.0, max(0.2, self.scale * factor))
            self.redraw()

    def export_svg(self):
        if self.diagram is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".svg", filetypes=[("SVG", "*.svg")])
        if path:
            renderer = SvgRenderer()
            self.diagram.draw(renderer)
            renderer.save(path, self.diagram.bounds(20))


if __name__ == "__main__":
    MainWindow(sys.argv[1] if len(sys.argv) > 1 else None).mainloop()