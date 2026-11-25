import shapes

TYPES = [
    ("dot", "Крапка", shapes.Dot),
    ("line", "Лінія", shapes.Line),
    ("rectangle", "Прямокутник", shapes.Rectangle),
    ("ellipse", "Еліпс", shapes.Ellipse),
    ("line_circles", "Лінія з кружечками", shapes.LineCircles),
    ("cube", "Каркас куба", shapes.Cube),
]

LABELS = {key: label for key, label, shape_class in TYPES}


def create(key):
    for type_key, label, shape_class in TYPES:
        if type_key == key:
            return shape_class()
    return None


def key_of(shape):
    for key, label, shape_class in TYPES:
        if type(shape) is shape_class:
            return key
    return None