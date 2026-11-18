from abc import ABC, abstractmethod

SHAPE_TAG = "shape"
RUBBER_TAG = "rubber"

OUTLINE_COLOR = "black"
RECT_FILL = "orange"
ELLIPSE_FILL = "white"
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
        self.draw(canvas, self.fill, SHAPE_TAG)

    def show_rubber(self, canvas):
        self.draw(canvas, "", RUBBER_TAG)

    @abstractmethod
    def draw(self, canvas, fill, tag):
        pass


class Dot(Shape):
    def draw(self, canvas, fill, tag):
        canvas.create_oval(
            self.x2 - DOT_RADIUS, self.y2 - DOT_RADIUS,
            self.x2 + DOT_RADIUS, self.y2 + DOT_RADIUS,
            outline=OUTLINE_COLOR, fill=OUTLINE_COLOR, tags=tag,
        )


class Line(Shape):
    def draw(self, canvas, fill, tag):
        canvas.create_line(
            self.x1, self.y1, self.x2, self.y2,
            fill=OUTLINE_COLOR, width=1, tags=tag,
        )


class Rectangle(Shape):
    fill = RECT_FILL

    def draw(self, canvas, fill, tag):
        canvas.create_rectangle(
            self.x1, self.y1, self.x2, self.y2,
            outline=OUTLINE_COLOR, fill=fill, tags=tag,
        )


class Ellipse(Shape):
    fill = ELLIPSE_FILL

    def draw(self, canvas, fill, tag):
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        canvas.create_oval(
            self.x1 - dx, self.y1 - dy, self.x1 + dx, self.y1 + dy,
            outline=OUTLINE_COLOR, fill=fill, tags=tag,
        )