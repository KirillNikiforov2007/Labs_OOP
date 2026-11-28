from abc import ABC, abstractmethod

from model import INHERITANCE

H_GAP = 40
V_GAP = 60
MARGIN = 30
MAX_WIDTH = 1500


class Layout(ABC):
    @abstractmethod
    def arrange(self, diagram):
        pass

    def place_rows(self, rows, top):
        widest = max(sum(box.width for box in row) + H_GAP * (len(row) - 1) for row in rows)
        y = top
        for row in rows:
            width = sum(box.width for box in row) + H_GAP * (len(row) - 1)
            x = MARGIN + (widest - width) / 2
            for box in row:
                box.x = x
                box.y = y
                x += box.width + H_GAP
            y += max(box.height for box in row) + V_GAP
        return y

    def wrap(self, boxes):
        rows = [[]]
        width = 0
        for box in boxes:
            if rows[-1] and width + box.width > MAX_WIDTH:
                rows.append([])
                width = 0
            rows[-1].append(box)
            width += box.width + H_GAP
        return rows


class LayeredLayout(Layout):
    def levels(self, diagram):
        parents = {name: [] for name in diagram.boxes}
        for link in diagram.links:
            if link.kind == INHERITANCE:
                parents[link.source].append(link.target)
        result = {}

        def level_of(name, path=()):
            if name in result:
                return result[name]
            if name in path:
                return 0
            result[name] = 1 + max((level_of(item, path + (name,)) for item in parents[name]), default=-1)
            return result[name]

        for name in diagram.boxes:
            level_of(name)
        return result

    def arrange(self, diagram):
        linked = {name for link in diagram.links for name in (link.source, link.target)}
        levels = self.levels(diagram)
        bases = {link.target for link in diagram.links if link.kind == INHERITANCE}
        rows = []
        for level in range(max(levels.values(), default=-1) + 1):
            names = sorted((name for name in linked if levels[name] == level), key=lambda name: (name in bases, name))
            if names:
                rows.extend(self.wrap([diagram.boxes[name] for name in names]))
        top = MARGIN
        if rows:
            top = self.place_rows(rows, MARGIN)
        loose = [diagram.boxes[name] for name in sorted(diagram.boxes) if name not in linked]
        if loose:
            self.place_rows(self.wrap(loose), top)


class GridLayout(Layout):
    def arrange(self, diagram):
        boxes = sorted(diagram.boxes.values(), key=lambda box: (box.info.module, box.info.name))
        if boxes:
            self.place_rows(self.wrap(boxes), MARGIN)