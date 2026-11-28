import tkinter as tk
import tkinter.font as tkfont
from abc import ABC, abstractmethod
from xml.sax.saxutils import escape

FONT_FAMILY = "Courier New"
FONT_SIZE = 12


class Renderer(ABC):
    @abstractmethod
    def rectangle(self, x, y, w, h, fill, outline, width):
        pass

    @abstractmethod
    def line(self, points, color, width):
        pass

    @abstractmethod
    def polygon(self, points, fill, outline):
        pass

    @abstractmethod
    def text(self, x, y, text, anchor, bold=False, italic=False):
        pass


class CanvasRenderer(Renderer):
    def __init__(self, canvas):
        self.canvas = canvas
        self.scale = 1.0
        self.fonts = {}

    def flat(self, points):
        return [value * self.scale for point in points for value in point]

    def font(self, bold, italic):
        size = max(6, round(FONT_SIZE * self.scale))
        key = (size, bold, italic)
        if key not in self.fonts:
            self.fonts[key] = tkfont.Font(
                root=self.canvas, family=FONT_FAMILY, size=-size,
                weight="bold" if bold else "normal", slant="italic" if italic else "roman",
            )
        return self.fonts[key]

    def rectangle(self, x, y, w, h, fill, outline, width):
        self.canvas.create_rectangle(
            x * self.scale, y * self.scale, (x + w) * self.scale, (y + h) * self.scale,
            fill=fill, outline=outline, width=width,
        )

    def line(self, points, color, width):
        self.canvas.create_line(*self.flat(points), fill=color, width=width)

    def polygon(self, points, fill, outline):
        self.canvas.create_polygon(*self.flat(points), fill=fill, outline=outline)

    def text(self, x, y, text, anchor, bold=False, italic=False):
        self.canvas.create_text(
            x * self.scale, y * self.scale, text=text, anchor=anchor, font=self.font(bold, italic),
        )


class SvgRenderer(Renderer):
    def __init__(self):
        self.elements = []

    def rectangle(self, x, y, w, h, fill, outline, width):
        self.elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{fill}" stroke="{outline}" stroke-width="{width}"/>'
        )

    def line(self, points, color, width):
        path = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        self.elements.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="{width}"/>')

    def polygon(self, points, fill, outline):
        path = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        self.elements.append(f'<polygon points="{path}" fill="{fill}" stroke="{outline}"/>')

    def text(self, x, y, text, anchor, bold=False, italic=False):
        align = "middle" if anchor == "n" else "start"
        style = (' font-weight="bold"' if bold else "") + (' font-style="italic"' if italic else "")
        self.elements.append(
            f'<text x="{x:.1f}" y="{y + FONT_SIZE * 0.85:.1f}" text-anchor="{align}"{style}>{escape(text)}</text>'
        )

    def save(self, path, bounds):
        left, top, right, bottom = bounds
        width, height = right - left, bottom - top
        with open(path, "w", encoding="utf-8") as file:
            file.write(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
                f'viewBox="{left:.1f} {top:.1f} {width:.1f} {height:.1f}" '
                f"font-family=\"{FONT_FAMILY}, monospace\" font-size=\"{FONT_SIZE}\">\n"
            )
            file.write(f'<rect x="{left:.1f}" y="{top:.1f}" width="{width:.1f}" height="{height:.1f}" fill="white"/>\n')
            file.write("\n".join(self.elements))
            file.write("\n</svg>\n")