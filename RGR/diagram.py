import math

from model import COMPOSITION, INHERITANCE

CHAR_WIDTH = 7.4
LINE_HEIGHT = 18
PADDING = 8
MIN_WIDTH = 100
MAX_LINES = 12

NORMAL_FILL = "#fff8dc"
ABSTRACT_FILL = "#e3ecff"
OUTLINE = "#333333"
SELECTED = "#d62828"
LINK_COLOR = "#444444"
HIGHLIGHT = "#1d6fd1"


def limited(lines):
    if len(lines) <= MAX_LINES:
        return lines
    return lines[: MAX_LINES - 1] + [f"… ще {len(lines) - MAX_LINES + 1}"]


class ClassBox:
    def __init__(self, info):
        self.info = info
        self.x = 0.0
        self.y = 0.0
        self.header = (["«abstract»"] if info.abstract else []) + [info.name]
        self.attributes = limited(info.attributes)
        self.methods = limited(info.methods)
        longest = max(len(line) for line in self.header + self.attributes + self.methods)
        self.width = max(MIN_WIDTH, longest * CHAR_WIDTH + 2 * PADDING)
        self.header_height = len(self.header) * LINE_HEIGHT + PADDING
        self.attributes_height = self.compartment_height(self.attributes)
        self.height = self.header_height + self.attributes_height + self.compartment_height(self.methods)

    def compartment_height(self, lines):
        return len(lines) * LINE_HEIGHT + PADDING if lines else PADDING

    def center(self):
        return self.x + self.width / 2, self.y + self.height / 2

    def contains(self, px, py):
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def border_point(self, tx, ty):
        cx, cy = self.center()
        dx, dy = tx - cx, ty - cy
        if dx == 0 and dy == 0:
            return cx, cy
        scale_x = (self.width / 2) / abs(dx) if dx else math.inf
        scale_y = (self.height / 2) / abs(dy) if dy else math.inf
        scale = min(scale_x, scale_y)
        return cx + dx * scale, cy + dy * scale

    def draw_lines(self, renderer, lines, top, italic):
        for index, line in enumerate(lines):
            renderer.text(self.x + PADDING, top + PADDING / 2 + index * LINE_HEIGHT, line, "nw", italic=italic)

    def draw(self, renderer, selected):
        fill = ABSTRACT_FILL if self.info.abstract else NORMAL_FILL
        renderer.rectangle(self.x, self.y, self.width, self.height, fill, SELECTED if selected else OUTLINE,
                           3.0 if selected else 1.2)
        y = self.y + PADDING / 2
        for index, line in enumerate(self.header):
            is_name = index == len(self.header) - 1
            renderer.text(self.x + self.width / 2, y, line, "n", bold=is_name, italic=is_name and self.info.abstract)
            y += LINE_HEIGHT
        y = self.y + self.header_height
        renderer.line([(self.x, y), (self.x + self.width, y)], OUTLINE, 1.0)
        self.draw_lines(renderer, self.attributes, y, False)
        y += self.attributes_height
        renderer.line([(self.x, y), (self.x + self.width, y)], OUTLINE, 1.0)
        self.draw_lines(renderer, self.methods, y, False)


class Link:
    SIZE = 13

    def __init__(self, source, target, kind):
        self.source = source
        self.target = target
        self.kind = kind

    def draw(self, renderer, source_box, target_box, color):
        start = source_box.border_point(*target_box.center())
        end = target_box.border_point(*source_box.center())
        length = math.hypot(end[0] - start[0], end[1] - start[1])
        if length < 1:
            return
        ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
        nx, ny = -uy, ux
        size = self.SIZE
        if self.kind == INHERITANCE:
            base = (end[0] - ux * size, end[1] - uy * size)
            renderer.line([start, base], color, 1.4)
            wing = size / 2.2
            renderer.polygon([end, (base[0] + nx * wing, base[1] + ny * wing),
                              (base[0] - nx * wing, base[1] - ny * wing)], "white", color)
        elif self.kind == COMPOSITION:
            far = (start[0] + ux * size * 1.3, start[1] + uy * size * 1.3)
            middle = (start[0] + ux * size * 0.65, start[1] + uy * size * 0.65)
            wing = size / 3
            renderer.line([far, end], color, 1.4)
            renderer.polygon([start, (middle[0] + nx * wing, middle[1] + ny * wing), far,
                              (middle[0] - nx * wing, middle[1] - ny * wing)], color, color)
        else:
            base = (end[0] - ux * size, end[1] - uy * size)
            wing = size / 2.6
            renderer.line([start, end], color, 1.4)
            renderer.line([(base[0] + nx * wing, base[1] + ny * wing), end,
                           (base[0] - nx * wing, base[1] - ny * wing)], color, 1.4)


class Diagram:
    def __init__(self, model):
        self.boxes = {name: ClassBox(info) for name, info in model.classes.items()}
        self.links = [Link(item.source, item.target, item.kind) for item in model.relations]
        self.selected = None

    def box_at(self, x, y):
        for box in reversed(list(self.boxes.values())):
            if box.contains(x, y):
                return box
        return None

    def bounds(self, margin=0.0):
        if not self.boxes:
            return 0.0, 0.0, 0.0, 0.0
        boxes = self.boxes.values()
        return (
            min(box.x for box in boxes) - margin, min(box.y for box in boxes) - margin,
            max(box.x + box.width for box in boxes) + margin, max(box.y + box.height for box in boxes) + margin,
        )

    def draw(self, renderer):
        for link in self.links:
            color = HIGHLIGHT if self.selected in (link.source, link.target) else LINK_COLOR
            link.draw(renderer, self.boxes[link.source], self.boxes[link.target], color)
        for name, box in self.boxes.items():
            box.draw(renderer, name == self.selected)