from shapes import PointShape, LineShape, RectShape, EllipseShape, LineOShape, CubeShape

SHAPE_TYPES = [PointShape, LineShape, RectShape, EllipseShape, LineOShape, CubeShape]


class MyEditor:
    N = 117

    def __init__(self, canvas):
        self.canvas = canvas
        self.pcshape = [None] * self.N
        self.count = 0
        self.type = 0
        self.current = None
        self.start = (0, 0)

    def set_type(self, index):
        self.type = index

    def on_press(self, x, y):
        if self.current or self.count >= self.N:
            self.canvas.bell()
            return
        self.start = (x, y)
        self.current = SHAPE_TYPES[self.type]()
        self._update(x, y, rubber=True)

    def on_motion(self, x, y):
        if self.current:
            self._update(x, y, rubber=True)

    def on_release(self, x, y):
        if not self.current:
            return
        self._update(x, y, rubber=False)
        self.pcshape[self.count] = self.current
        self.count += 1
        self.current = None

    def _update(self, x, y, rubber):
        self.current.hide(self.canvas)
        self.current.set(*self.start, x, y)
        self.current.show(self.canvas, rubber)

    def destroy(self):
        for i in range(self.count):
            self.pcshape[i].hide(self.canvas)
            self.pcshape[i] = None
        if self.current:
            self.current.hide(self.canvas)
            self.current = None
        self.count = 0