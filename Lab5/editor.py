from shapes import Shape


class MyEditor:
    N = 117
    _instance = None

    def __init__(self):
        if MyEditor._instance is not None:
            raise RuntimeError("MyEditor - Singleton: використовуйте MyEditor.get_instance()")
        self.canvas = None
        self.pcshape = [None] * self.N
        self.count = 0
        self.type = 0
        self.current = None
        self.start = (0, 0)
        self.sel_id = None
        self._listeners = []

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def release_instance(cls):
        if cls._instance is not None:
            cls._instance.clear()
            cls._instance = None

    def attach(self, canvas):
        self.canvas = canvas

    def add_listener(self, callback):
        self._listeners.append(callback)

    def _notify(self, event, index=None):
        for cb in self._listeners:
            cb(event, index)

    @staticmethod
    def types():
        return Shape.registry

    def set_type(self, index):
        self.type = index

    def on_press(self, x, y):
        if self.current or self.count >= self.N:
            self.canvas.bell()
            return
        self.start = (x, y)
        self.current = Shape.registry[self.type]()
        self._update(x, y, rubber=True)

    def on_motion(self, x, y):
        if self.current:
            self._update(x, y, rubber=True)

    def on_release(self, x, y):
        if not self.current:
            return
        self._update(x, y, rubber=False)
        self.highlight(None)
        self.pcshape[self.count] = self.current
        self.count += 1
        self.current = None
        self._notify("added", self.count - 1)

    def _update(self, x, y, rubber):
        self.current.hide(self.canvas)
        self.current.set(*self.start, x, y)
        self.current.show(self.canvas, rubber)

    def rows(self):
        return [(s.name, *s.coords()) for s in self.pcshape[:self.count]]

    def highlight(self, index):
        if self.sel_id is not None:
            self.canvas.delete(self.sel_id)
            self.sel_id = None
        if index is not None and 0 <= index < self.count:
            box = self.canvas.bbox(*self.pcshape[index].ids)
            if box:
                x1, y1, x2, y2 = box
                self.sel_id = self.canvas.create_rectangle(x1 - 4, y1 - 4, x2 + 4, y2 + 4,
                                                           outline="red", width=2)

    def remove(self, index):
        if not 0 <= index < self.count:
            return
        self.highlight(None)
        self.pcshape[index].hide(self.canvas)
        for i in range(index, self.count - 1):
            self.pcshape[i] = self.pcshape[i + 1]
        self.count -= 1
        self.pcshape[self.count] = None
        self._notify("removed", index)

    def clear(self):
        self.highlight(None)
        for i in range(self.count):
            self.pcshape[i].hide(self.canvas)
            self.pcshape[i] = None
        if self.current:
            self.current.hide(self.canvas)
            self.current = None
        self.count = 0

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Lab5: тип x1 y1 x2 y2\n")
            for s in self.pcshape[:self.count]:
                f.write(s.to_line() + "\n")

    def load(self, path):
        loaded = skipped = 0
        self.clear()
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                shape = Shape.create(parts[0]) if len(parts) == 5 else None
                try:
                    nums = [float(p) for p in parts[1:]]
                except ValueError:
                    shape = None
                if shape is None or self.count >= self.N:
                    skipped += 1
                    continue
                shape.restore(*nums)
                shape.show(self.canvas)
                self.pcshape[self.count] = shape
                self.count += 1
                loaded += 1
        self._notify("loaded")
        return loaded, skipped