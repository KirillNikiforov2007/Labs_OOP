from abc import ABC, abstractmethod

SHAPE_TAG = "shape"
RUBBER_TAG = "rubber"

OUTLINE_COLOR = "black"
RUBBER_COLOR = "red"
RECT_FILL = "gray"
DOT_RADIUS = 2


class Shape(ABC):
    fill = ""

    def __init__(self):
        self.x1 = 0
        self.y1 = 0
        self.x2 = 0
        self.y2 = 0

    def set(self, x1, y1, x2, y2):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2

    def show(self, canvas):
        self.draw(canvas, self.fill, OUTLINE_COLOR, SHAPE_TAG)

    def show_rubber(self, canvas):
        self.draw(canvas, "", RUBBER_COLOR, RUBBER_TAG)

    @abstractmethod
    def draw(self, canvas, fill, color, tag):
        pass


class Dot(Shape):
    def draw(self, canvas, fill, color, tag):
        canvas.create_oval(
            self.x2 - DOT_RADIUS, self.y2 - DOT_RADIUS,
            self.x2 + DOT_RADIUS, self.y2 + DOT_RADIUS,
            outline=color, fill=color, tags=tag,
        )


class Line(Shape):
    def draw(self, canvas, fill, color, tag):
        canvas.create_line(
            self.x1, self.y1, self.x2, self.y2,
            fill=color, width=1, tags=tag,
        )


class Rectangle(Shape):
    fill = RECT_FILL

    def draw(self, canvas, fill, color, tag):
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        canvas.create_rectangle(
            self.x1 - dx, self.y1 - dy, self.x1 + dx, self.y1 + dy,
            outline=color, fill=fill, tags=tag,
        )


class Ellipse(Shape):
    def draw(self, canvas, fill, color, tag):
        canvas.create_oval(
            self.x1, self.y1, self.x2, self.y2,
            outline=color, fill=fill, tags=tag,
        )