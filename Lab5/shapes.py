from abc import ABC, abstractmethod

SHAPE_TAG = "shape"
RUBBER_TAG = "rubber"

OUTLINE_COLOR = "black"
RUBBER_COLOR = "red"
RUBBER_DASH = (4, 4)
RECT_FILL = "gray"
DOT_RADIUS = 2
CIRCLE_RADIUS = 6
CIRCLE_FILL = "yellow"
LINE_CIRCLES_COLOR = "blue"
CUBE_COLOR = "darkred"


class Shape(ABC):
    fill = ""
    outline = OUTLINE_COLOR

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

    def show(self, canvas, item_tag=None):
        tag = SHAPE_TAG if item_tag is None else (SHAPE_TAG, item_tag)
        self.draw(canvas, self.fill, self.outline, tag, None)

    def show_rubber(self, canvas):
        self.draw(canvas, "", RUBBER_COLOR, RUBBER_TAG, RUBBER_DASH)

    def draw_part(self, part, canvas, fill, color, tag, dash, x1, y1, x2, y2):
        saved = (self.x1, self.y1, self.x2, self.y2)
        self.set(x1, y1, x2, y2)
        part.draw(self, canvas, fill, color, tag, dash)
        self.set(*saved)

    @abstractmethod
    def draw(self, canvas, fill, color, tag, dash):
        pass


class Dot(Shape):
    def draw(self, canvas, fill, color, tag, dash):
        canvas.create_oval(
            self.x2 - DOT_RADIUS, self.y2 - DOT_RADIUS,
            self.x2 + DOT_RADIUS, self.y2 + DOT_RADIUS,
            outline=color, fill=color, tags=tag,
        )


class Line(Shape):
    def draw(self, canvas, fill, color, tag, dash):
        canvas.create_line(
            self.x1, self.y1, self.x2, self.y2,
            fill=color, width=1, tags=tag, dash=dash,
        )


class Rectangle(Shape):
    fill = RECT_FILL

    def draw(self, canvas, fill, color, tag, dash):
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        canvas.create_rectangle(
            self.x1 - dx, self.y1 - dy, self.x1 + dx, self.y1 + dy,
            outline=color, fill=fill, tags=tag, dash=dash,
        )


class Ellipse(Shape):
    def draw(self, canvas, fill, color, tag, dash):
        canvas.create_oval(
            self.x1, self.y1, self.x2, self.y2,
            outline=color, fill=fill, tags=tag, dash=dash,
        )


class LineCircles(Line, Ellipse):
    fill = CIRCLE_FILL
    outline = LINE_CIRCLES_COLOR

    def draw(self, canvas, fill, color, tag, dash):
        x1, y1, x2, y2 = self.x1, self.y1, self.x2, self.y2
        Line.draw(self, canvas, fill, color, tag, dash)
        r = CIRCLE_RADIUS
        for x, y in ((x1, y1), (x2, y2)):
            self.draw_part(Ellipse, canvas, fill, color, tag, dash, x - r, y - r, x + r, y + r)


class Cube(Line, Rectangle):
    fill = ""
    outline = CUBE_COLOR

    def draw(self, canvas, fill, color, tag, dash):
        ax, ay, bx, by = self.x1, self.y1, self.x2, self.y2
        dx = (bx - ax) / 4
        dy = (by - ay) / 4
        front = (ax, ay + dy, bx - dx, by)
        back = (ax + dx, ay, bx, by - dy)
        for x1, y1, x2, y2 in (front, back):
            self.draw_part(Rectangle, canvas, fill, color, tag, dash, (x1 + x2) / 2, (y1 + y2) / 2, x2, y2)
        fx1, fy1, fx2, fy2 = front
        for x, y in ((fx1, fy1), (fx2, fy1), (fx1, fy2), (fx2, fy2)):
            self.draw_part(Line, canvas, fill, color, tag, dash, x, y, x + dx, y - dy)