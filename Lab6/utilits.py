import math
import struct


def pack_ints(*vals):
    return struct.pack(f"<{len(vals)}i", *vals)


def unpack_ints(data):
    n = len(data) // 4
    return struct.unpack(f"<{n}i", data[:n * 4])


def format_points(points):
    return "".join(f"{x}\t{y}\r\n" for x, y in points)


def parse_points(text):
    pts = []
    for line in text.replace(";", " ").splitlines():
        parts = line.split()
        if len(parts) == 2:
            try:
                pts.append((int(parts[0]), int(parts[1])))
            except ValueError:
                pass
    return pts


def nice_ticks(lo, hi, target=8):
    if hi <= lo:
        lo, hi = lo - 1, hi + 1
    raw = (hi - lo) / target
    mag = 10 ** math.floor(math.log10(raw))
    step = 10 * mag
    for m in (1, 2, 5, 10):
        if raw <= m * mag:
            step = m * mag
            break
    v = math.ceil(lo / step) * step
    ticks = []
    while v <= hi + step * 1e-9:
        ticks.append(round(v, 10))
        v += step
    return ticks


def _padded(lo, hi):
    if lo == hi:
        return lo - 1, hi + 1
    pad = (hi - lo) * 0.05
    return lo - pad, hi + pad


def plot_graph(canvas, width, height, points):
    canvas.delete("all")
    left, right, top, bottom = 55, 25, 25, 30
    pw, ph = width - left - right, height - top - bottom
    if not points or pw < 20 or ph < 20:
        return
    pts = sorted(points)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    xlo, xhi = _padded(min(xs), max(xs))
    ylo, yhi = _padded(min(ys), max(ys))

    def sx(x):
        return left + (x - xlo) / (xhi - xlo) * pw

    def sy(y):
        return top + ph - (y - ylo) / (yhi - ylo) * ph

    ax_y = sy(0) if ylo <= 0 <= yhi else top + ph
    ax_x = sx(0) if xlo <= 0 <= xhi else left
    canvas.create_line(left, ax_y, left + pw, ax_y, arrow="last")
    canvas.create_line(ax_x, top + ph, ax_x, top, arrow="last")
    canvas.create_text(left + pw, ax_y - 6, text="x", anchor="se")
    canvas.create_text(ax_x + 6, top, text="y", anchor="nw")
    origin = xlo <= 0 <= xhi and ylo <= 0 <= yhi
    for v in nice_ticks(xlo, xhi):
        x = sx(v)
        canvas.create_line(x, ax_y - 3, x, ax_y + 3)
        canvas.create_text(x, ax_y + 5, text=f"{v:g}", anchor="n", font=("Arial", 8))
    for v in nice_ticks(ylo, yhi):
        if v == 0 and origin:
            continue
        y = sy(v)
        canvas.create_line(ax_x - 3, y, ax_x + 3, y)
        canvas.create_text(ax_x - 6, y, text=f"{v:g}", anchor="e", font=("Arial", 8))

    coords = []
    for x, y in pts:
        coords += [sx(x), sy(y)]
    if len(pts) >= 2:
        canvas.create_line(*coords, fill="blue", width=2)
    if len(pts) <= 300:
        for i in range(0, len(coords), 2):
            canvas.create_oval(coords[i] - 2, coords[i + 1] - 2, coords[i] + 2, coords[i + 1] + 2,
                               fill="red", outline="red")