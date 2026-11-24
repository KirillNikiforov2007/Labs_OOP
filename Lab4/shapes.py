from abc import ABC, abstractmethod
from contextlib import contextmanager


class Shape(ABC):
    name = "Фігура"

    def __init__(self):
        self.x1 = self.y1 = self.x2 = self.y2 = 0
        self.ids = []

    def set(self, x1, y1, x2, y2):
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2

    @abstractmethod
    def show(self, canvas, rubber=False):
        pass

    def hide(self, canvas):
        for i in self.ids:
            canvas.delete(i)
        self.ids.clear()

    @contextmanager
    def _coords(self, x1, y1, x2, y2):
        old = (self.x1, self.y1, self.x2, self.y2)
        Shape.set(self, x1, y1, x2, y2)
        try:
            yield
        finally:
            Shape.set(self, *old)

    @staticmethod
    def _style(rubber, outline, fill):
        if rubber:
            return dict(outline="black", dash=(4, 4), fill="")
        return dict(outline=outline, fill=fill or "")


class PointShape(Shape):
    name = "Крапка"

    def set(self, x1, y1, x2, y2):
        Shape.set(self, x2, y2, x2, y2)

    def show(self, canvas, rubber=False):
        r = 3
        st = self._style(rubber, "black", "black")
        self.ids.append(canvas.create_oval(self.x2 - r, self.y2 - r, self.x2 + r, self.y2 + r, **st))


class LineShape(Shape):
    name = "Лінія"
    line_color = "black"

    def show(self, canvas, rubber=False):
        kw = dict(fill="black", dash=(4, 4)) if rubber else dict(fill=self.line_color)
        self.ids.append(canvas.create_line(self.x1, self.y1, self.x2, self.y2, **kw))


class RectShape(Shape):
    name = "Прямокутник"
    outline = "black"
    fill_color = "gray"

    def set(self, x1, y1, x2, y2):
        Shape.set(self, 2 * x1 - x2, 2 * y1 - y2, x2, y2)

    def show(self, canvas, rubber=False):
        st = self._style(rubber, self.outline, self.fill_color)
        self.ids.append(canvas.create_rectangle(self.x1, self.y1, self.x2, self.y2, **st))


class EllipseShape(Shape):
    name = "Еліпс"
    outline = "black"
    fill_color = None

    def show(self, canvas, rubber=False):
        st = self._style(rubber, self.outline, self.fill_color)
        self.ids.append(canvas.create_oval(self.x1, self.y1, self.x2, self.y2, **st))


class LineOShape(LineShape, EllipseShape):
    name = "Лінія з кружечками"
    line_color = "blue"
    fill_color = "yellow"
    R = 8

    def show(self, canvas, rubber=False):
        ax, ay, bx, by = self.x1, self.y1, self.x2, self.y2
        R = self.R
        LineShape.show(self, canvas, rubber)
        for cx, cy in ((ax, ay), (bx, by)):
            with self._coords(cx - R, cy - R, cx + R, cy + R):
                EllipseShape.show(self, canvas, rubber)


class CubeShape(LineShape, RectShape):
    name = "Каркас куба"
    line_color = "darkred"
    fill_color = None

    def set(self, x1, y1, x2, y2):
        Shape.set(self, x1, y1, x2, y2)

    def show(self, canvas, rubber=False):
        ax, ay, bx, by = self.x1, self.y1, self.x2, self.y2
        dx, dy = (bx - ax) / 4, (by - ay) / 4
        fx1, fy1, fx2, fy2 = ax, ay + dy, bx - dx, by
        for (p, q, r, s) in ((fx1, fy1, fx2, fy2),
                             (fx1 + dx, fy1 - dy, fx2 + dx, fy2 - dy)):
            with self._coords(p, q, r, s):
                RectShape.show(self, canvas, rubber)
        for (p, q) in ((fx1, fy1), (fx2, fy1), (fx1, fy2), (fx2, fy2)):
            with self._coords(p, q, p + dx, q - dy):
                LineShape.show(self, canvas, rubber)