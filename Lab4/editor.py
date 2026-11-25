import shapes

SIZE = 117

TYPES = [
    ("dot", "Крапка", shapes.Dot),
    ("line", "Лінія", shapes.Line),
    ("rectangle", "Прямокутник", shapes.Rectangle),
    ("ellipse", "Еліпс", shapes.Ellipse),
    ("line_circles", "Лінія з кружечками", shapes.LineCircles),
    ("cube", "Каркас куба", shapes.Cube),
]

LABELS = {key: label for key, label, shape_class in TYPES}


class ShapeEditor:
    def __init__(self, canvas):
        self.canvas = canvas
        self.items = [None] * SIZE
        self.count = 0
        self.current_type = TYPES[0][0]
        self.shape = None
        self.start_x = 0
        self.start_y = 0

    def set_type(self, key):
        self.current_type = key

    def create_shape(self):
        for key, label, shape_class in TYPES:
            if key == self.current_type:
                return shape_class()

    def press(self, x, y):
        self.start_x = x
        self.start_y = y
        self.shape = self.create_shape()
        self.drag(x, y)

    def drag(self, x, y):
        if self.shape is None:
            return
        self.shape.set(self.start_x, self.start_y, x, y)
        self.canvas.delete(shapes.RUBBER_TAG)
        self.shape.show_rubber(self.canvas)

    def release(self, x, y):
        if self.shape is None:
            return True
        self.shape.set(self.start_x, self.start_y, x, y)
        self.canvas.delete(shapes.RUBBER_TAG)
        saved = self.add(self.shape)
        self.shape = None
        self.redraw()
        return saved

    def add(self, shape):
        if self.count >= SIZE:
            return False
        self.items[self.count] = shape
        self.count += 1
        return True

    def redraw(self):
        self.canvas.delete(shapes.SHAPE_TAG)
        for index in range(self.count):
            self.items[index].show(self.canvas)

    def clear(self):
        self.canvas.delete(shapes.SHAPE_TAG)
        self.canvas.delete(shapes.RUBBER_TAG)
        self.items = [None] * SIZE
        self.count = 0
        self.shape = None