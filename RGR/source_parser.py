import ast
import os

from model import ClassInfo, ProjectModel

SKIP_DIRS = {"__pycache__", "venv", ".venv", ".git", "build", "dist"}


def visibility(name):
    if name.startswith("__") and not name.endswith("__"):
        return "-"
    if name.startswith("_") and not name.startswith("__"):
        return "#"
    return "+"


def name_of(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Subscript):
        return name_of(node.value)
    return ""


def names_in(node):
    result = set()
    for item in ast.walk(node):
        if isinstance(item, ast.Name):
            result.add(item.id)
        elif isinstance(item, ast.Attribute):
            result.add(item.attr)
    return result


class ClassReader:
    def __init__(self, node, module):
        self.node = node
        self.info = ClassInfo(node.name, module)
        self.attribute_names = set()

    def read(self):
        for base in self.node.bases:
            name = name_of(base)
            self.info.bases.append(name)
            if name == "ABC":
                self.info.abstract = True
        for item in self.node.body:
            if isinstance(item, ast.FunctionDef):
                self.read_method(item)
            elif isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        self.add_attribute(target.id)
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                self.add_attribute(item.target.id, ast.unparse(item.annotation))
                self.info.mentions |= names_in(item.annotation)
        return self.info

    def add_attribute(self, name, type_name=""):
        if name in self.attribute_names:
            return
        self.attribute_names.add(name)
        label = f"{visibility(name)} {name}"
        if type_name:
            label += f": {type_name}"
        self.info.attributes.append(label)

    def read_method(self, function):
        parameters = [item.arg for item in function.args.args if item.arg not in ("self", "cls")]
        self.info.methods.append(f"{visibility(function.name)} {function.name}({', '.join(parameters)})")
        if any(name_of(item) == "abstractmethod" for item in function.decorator_list):
            self.info.abstract = True
        for item in function.args.args:
            if item.annotation is not None:
                self.info.mentions |= names_in(item.annotation)
        for node in ast.walk(function):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    self.read_self_attribute(target, node.value)
            elif isinstance(node, ast.Call):
                self.read_call(node)

    def read_call(self, node):
        name = name_of(node.func)
        if name[:1].isupper():
            self.info.creates.add(name)
        elif isinstance(node.func, ast.Attribute):
            owner = name_of(node.func.value)
            if owner[:1].isupper():
                self.info.mentions.add(owner)

    def read_self_attribute(self, target, value):
        if not (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == "self"):
            return
        type_name = ""
        if isinstance(value, ast.Call):
            created = name_of(value.func)
            if created[:1].isupper():
                type_name = created
        self.add_attribute(target.attr, type_name)


class ProjectParser:
    def __init__(self, root):
        self.root = os.path.abspath(root)

    def python_files(self):
        for folder, directories, names in os.walk(self.root):
            directories[:] = sorted(item for item in directories if item not in SKIP_DIRS)
            for name in sorted(names):
                if name.endswith(".py"):
                    yield os.path.join(folder, name)

    def parse(self):
        model = ProjectModel()
        for path in self.python_files():
            module = os.path.splitext(os.path.relpath(path, self.root))[0].replace(os.sep, ".")
            try:
                with open(path, "rb") as file:
                    tree = ast.parse(file.read())
            except (SyntaxError, ValueError, OSError):
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    model.add_class(ClassReader(node, module).read())
        model.build_relations()
        return model