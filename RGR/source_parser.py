import ast
import os

from model import (
    AGGREGATION, ASSOCIATION, COMPOSITION, DEPENDENCY,
    AttributeInfo, ClassInfo, MethodInfo, ModuleInfo, ProjectModel, Usage,
)

SKIP_DIRS = {"__pycache__", "venv", "env", "node_modules", "build", "dist", "site-packages"}
ABSTRACT_BASES = {"ABC", "ABCMeta"}
SIMPLE_TYPES = {"list", "dict", "set", "tuple", "str", "int", "float", "bool", "bytes"}
IGNORED_ATTRIBUTES = {"__slots__", "__all__"}


def annotation_text(node):
    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    if isinstance(node, ast.Subscript):
        return dotted(node.value)
    if isinstance(node, ast.Call):
        return dotted(node.func)
    return ""


def names_in(node):
    result = []
    if node is None:
        return result
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            result.append(child.id)
        elif isinstance(child, ast.Attribute):
            result.append(child.attr)
        elif isinstance(child, ast.Constant) and isinstance(child.value, str):
            try:
                expression = ast.parse(child.value, mode="eval")
            except SyntaxError:
                continue
            result.extend(names_in(expression))
    return result


def call_target(node):
    function = node.func
    if isinstance(function, ast.Name):
        return function.id, False, ""
    if isinstance(function, ast.Attribute):
        if function.attr[:1].isupper():
            return function.attr, False, ""
        owner = dotted(function.value).split(".")[-1]
        if owner[:1].isupper():
            return owner, True, function.attr
    return "", False, ""


def call_name(node):
    return call_target(node)[0]


def camel_case(name):
    parts = name.strip("_").split("_")
    return "".join(part[:1].upper() + part[1:] for part in parts if part)


def type_from_call(name):
    if name[:1].isupper() or name in SIMPLE_TYPES:
        return name
    return ""


def infer_type(value):
    if isinstance(value, ast.Constant):
        return "" if value.value is None else type(value.value).__name__
    if isinstance(value, ast.Call):
        return type_from_call(call_name(value))
    if isinstance(value, (ast.List, ast.ListComp)):
        return "list"
    if isinstance(value, ast.BinOp):
        if isinstance(value.left, ast.List) or isinstance(value.right, ast.List):
            return "list"
        return ""
    if isinstance(value, (ast.Dict, ast.DictComp)):
        return "dict"
    if isinstance(value, ast.Tuple):
        return "tuple"
    if isinstance(value, (ast.Set, ast.SetComp)):
        return "set"
    if isinstance(value, ast.JoinedStr):
        return "str"
    return ""


def first_line(text):
    if not text:
        return ""
    return text.strip().splitlines()[0]


class ClassBuilder:
    def __init__(self, module, node):
        self.node = node
        self.info = ClassInfo(
            node.name, module.name, module.path, node.lineno,
            doc=first_line(ast.get_docstring(node)),
        )
        self.dataclass = any(dotted(item).split(".")[-1] == "dataclass" for item in node.decorator_list)

    def build(self):
        for base in self.node.bases:
            text = dotted(base)
            if text:
                self.info.bases.append(text)
                if text.split(".")[-1] in ABSTRACT_BASES:
                    self.info.abstract = True
        for keyword in self.node.keywords:
            if keyword.arg == "metaclass" and dotted(keyword.value).split(".")[-1] in ABSTRACT_BASES:
                self.info.abstract = True
        for statement in self.node.body:
            self.add_member(statement)
        if any(method.abstract for method in self.info.methods):
            self.info.abstract = True
        return self.info

    def use(self, name, kind):
        if name:
            self.info.usages.append(Usage(name, kind))

    def add_member(self, statement):
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
            self.add_method(statement)
        elif isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
            self.add_class_attribute(statement.target.id, statement.value, statement.annotation)
        elif isinstance(statement, ast.Assign):
            for target in statement.targets:
                if isinstance(target, ast.Name):
                    self.add_class_attribute(target.id, statement.value, None)

    def add_class_attribute(self, name, value, annotation):
        if name in IGNORED_ATTRIBUTES:
            return
        type_name = annotation_text(annotation)
        if not type_name and value is not None:
            type_name = infer_type(value)
        for item in names_in(annotation):
            self.use(item, ASSOCIATION)
        if isinstance(value, ast.Call):
            self.use(call_name(value), ASSOCIATION)
        self.store_attribute(name, type_name, not (self.dataclass and annotation is not None))

    def store_attribute(self, name, type_name, static, prop=False):
        existing = self.info.attribute(name)
        if existing is None:
            self.info.attributes.append(AttributeInfo(name, type_name, static, prop))
            if not static and not prop:
                self.use(camel_case(name), ASSOCIATION)
        elif not existing.type_name and type_name:
            existing.type_name = type_name

    def format_parameter(self, argument):
        text = argument.arg
        annotation = annotation_text(argument.annotation)
        return f"{text}: {annotation}" if annotation else text

    def parameters(self, arguments, skip_first):
        items = list(arguments.posonlyargs) + list(arguments.args)
        if skip_first and items:
            items = items[1:]
        result = [self.format_parameter(item) for item in items]
        for item in items:
            self.use(camel_case(item.arg), DEPENDENCY)
        if arguments.vararg:
            result.append("*" + arguments.vararg.arg)
        result.extend(self.format_parameter(item) for item in arguments.kwonlyargs)
        if arguments.kwarg:
            result.append("**" + arguments.kwarg.arg)
        return result

    def add_method(self, function):
        decorators = [dotted(item) for item in function.decorator_list]
        names = {item.split(".")[-1] for item in decorators}
        if names & {"setter", "deleter"}:
            return
        returns = annotation_text(function.returns)
        if names & {"property", "cached_property"}:
            self.store_attribute(function.name, returns, False, True)
            for item in names_in(function.returns):
                self.use(item, DEPENDENCY)
            return
        static = "staticmethod" in names
        class_method = "classmethod" in names
        abstract = "abstractmethod" in names
        if self.info.method(function.name) is None:
            self.info.methods.append(MethodInfo(
                function.name, self.parameters(function.args, not static),
                returns, static, class_method, abstract,
            ))
        self.scan_signature(function)
        self.scan_body(function, static, class_method)

    def scan_signature(self, function):
        arguments = function.args
        every = list(arguments.posonlyargs) + list(arguments.args) + list(arguments.kwonlyargs)
        for argument in every:
            for item in names_in(argument.annotation):
                self.use(item, DEPENDENCY)
        for item in names_in(function.returns):
            self.use(item, DEPENDENCY)

    def scan_body(self, function, static, class_method):
        arguments = function.args
        positional = list(arguments.posonlyargs) + list(arguments.args)
        owner = positional[0].arg if positional and not static else None
        annotated = {item.arg: item.annotation for item in positional + list(arguments.kwonlyargs) if item.annotation}
        for node in ast.walk(function):
            if isinstance(node, ast.Call):
                self.use(call_name(node), DEPENDENCY)
                self.scan_container_call(node, owner)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    self.add_owned_attribute(target, owner, node.value, None, annotated, class_method)
            elif isinstance(node, ast.AnnAssign):
                self.add_owned_attribute(node.target, owner, node.value, node.annotation, annotated, class_method)

    def scan_container_call(self, node, owner):
        function = node.func
        if owner is None or not isinstance(function, ast.Attribute):
            return
        if function.attr not in {"append", "add", "insert", "extend", "setdefault"}:
            return
        holder = function.value
        if not (isinstance(holder, ast.Attribute) and isinstance(holder.value, ast.Name) and holder.value.id == owner):
            return
        for argument in node.args:
            if isinstance(argument, ast.Call):
                self.use(call_name(argument), COMPOSITION)

    def add_owned_attribute(self, target, owner, value, annotation, annotated, class_method):
        if owner is None:
            return
        if not (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == owner):
            return
        type_name = annotation_text(annotation)
        for item in names_in(annotation):
            self.use(item, ASSOCIATION)
        if isinstance(value, ast.Call):
            created, factory, method = call_target(value)
            kind = ASSOCIATION if factory and method.startswith("get") else COMPOSITION
            self.use(created, kind)
            if not type_name:
                type_name = type_from_call(created)
        elif isinstance(value, ast.Name) and value.id in annotated:
            parameter = annotated[value.id]
            if not type_name:
                type_name = annotation_text(parameter)
            for item in names_in(parameter):
                self.use(item, AGGREGATION)
        elif not type_name and value is not None:
            type_name = infer_type(value)
        self.store_attribute(target.attr, type_name, class_method)


class ModuleVisitor(ast.NodeVisitor):
    def __init__(self, model, module):
        self.model = model
        self.module = module

    def visit_Import(self, node):
        for alias in node.names:
            self.module.raw_imports.append((alias.name, 0, []))

    def visit_ImportFrom(self, node):
        names = [alias.name for alias in node.names]
        self.module.raw_imports.append((node.module or "", node.level or 0, names))

    def visit_ClassDef(self, node):
        self.model.add_class(ClassBuilder(self.module, node).build())
        self.generic_visit(node)


class ProjectParser:
    def __init__(self, root):
        self.root = os.path.abspath(root)

    def files(self):
        for folder, directories, names in os.walk(self.root):
            directories[:] = sorted(
                item for item in directories if item not in SKIP_DIRS and not item.startswith(".")
            )
            for name in sorted(names):
                if name.endswith(".py"):
                    yield os.path.join(folder, name)

    def module_name(self, path):
        relative = os.path.relpath(path, self.root)[:-3]
        parts = relative.split(os.sep)
        is_package = parts[-1] == "__init__"
        if is_package:
            parts = parts[:-1]
        return ".".join(parts) or os.path.basename(self.root), is_package

    def parse(self):
        model = ProjectModel(self.root)
        for path in self.files():
            name, is_package = self.module_name(path)
            try:
                with open(path, "rb") as file:
                    tree = ast.parse(file.read(), filename=path)
            except (SyntaxError, ValueError, OSError, RecursionError):
                model.errors.append(path)
                continue
            module = ModuleInfo(name, path, is_package)
            model.add_module(module)
            ModuleVisitor(model, module).visit(tree)
        model.build()
        return model