import shape_types
import shapes

SIZE = 117

ITEM_TAG = "item"
SELECTION_TAG = "selection"
SELECTION_COLOR = "blue"


def to_number(text):
    value = float(text)
    return int(value) if value.is_integer() else value


class ShapeEditor:
    instance = None

    def __init__(self, canvas):
        if ShapeEditor.instance is not None:
            raise RuntimeError("ShapeEditor is a singleton: use get_instance()")
        self.canvas = canvas
        self.items = [None] * SIZE
        self.count = 0
        self.current_type = shape_types.TYPES[0][0]
        self.shape = None
        self.start_x = 0
        self.start_y = 0
        self.listeners = []

    @classmethod
    def get_instance(cls, canvas=None):
        if cls.instance is None:
            cls.instance = cls(canvas)
        return cls.instance

    @classmethod
    def release_instance(cls):
        if cls.instance is not None:
            cls.instance.clear()
            cls.instance = None

    def add_listener(self, callback):
        self.listeners.append(callback)

    def notify(self):
        for callback in self.listeners:
            callback()

    def set_type(self, key):
        self.current_type = key

    def press(self, x, y):
        self.start_x = x
        self.start_y = y
        self.shape = shape_types.create(self.current_type)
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
        if saved:
            self.notify()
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
            self.items[index].show(self.canvas, ITEM_TAG + str(index))

    def rows(self):
        result = []
        for index in range(self.count):
            shape = self.items[index]
            label = shape_types.LABELS[shape_types.key_of(shape)]
            result.append((label, shape.x1, shape.y1, shape.x2, shape.y2))
        return result

    def select(self, index):
        self.canvas.delete(SELECTION_TAG)
        if index is None or not 0 <= index < self.count:
            return
        box = self.canvas.bbox(ITEM_TAG + str(index))
        if box:
            x1, y1, x2, y2 = box
            self.canvas.create_rectangle(
                x1 - 4, y1 - 4, x2 + 4, y2 + 4,
                outline=SELECTION_COLOR, width=2, tags=SELECTION_TAG,
            )

    def remove(self, index):
        if not 0 <= index < self.count:
            return
        self.select(None)
        for position in range(index, self.count - 1):
            self.items[position] = self.items[position + 1]
        self.count -= 1
        self.items[self.count] = None
        self.redraw()
        self.notify()

    def clear(self):
        self.canvas.delete(shapes.SHAPE_TAG)
        self.canvas.delete(shapes.RUBBER_TAG)
        self.canvas.delete(SELECTION_TAG)
        self.items = [None] * SIZE
        self.count = 0
        self.shape = None

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            for index in range(self.count):
                shape = self.items[index]
                key = shape_types.key_of(shape)
                file.write(f"{key} {shape.x1} {shape.y1} {shape.x2} {shape.y2}\n")

    def load(self, path):
        self.clear()
        loaded = 0
        skipped = 0
        with open(path, encoding="utf-8") as file:
            for line in file:
                parts = line.split()
                if not parts:
                    continue
                shape = shape_types.create(parts[0]) if len(parts) == 5 else None
                try:
                    numbers = [to_number(part) for part in parts[1:]]
                except ValueError:
                    shape = None
                if shape is None or self.count >= SIZE:
                    skipped += 1
                    continue
                shape.set(*numbers)
                self.items[self.count] = shape
                self.count += 1
                loaded += 1
        self.redraw()
        self.notify()
        return loaded, skipped