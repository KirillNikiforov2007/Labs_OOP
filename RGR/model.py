from dataclasses import dataclass, field

PUBLIC = "+"
PROTECTED = "#"
PRIVATE = "-"

INHERITANCE = "inheritance"
COMPOSITION = "composition"
AGGREGATION = "aggregation"
ASSOCIATION = "association"
DEPENDENCY = "dependency"
IMPORT = "import"

RELATION_PRIORITY = {DEPENDENCY: 1, ASSOCIATION: 2, AGGREGATION: 3, COMPOSITION: 4}

RELATION_TITLES = {
    INHERITANCE: "успадкування",
    COMPOSITION: "композиція",
    AGGREGATION: "агрегація",
    ASSOCIATION: "асоціація",
    DEPENDENCY: "залежність",
    IMPORT: "імпорт",
}


def visibility_of(name):
    if name.startswith("__") and not name.endswith("__"):
        return PRIVATE
    if name.startswith("_") and not name.startswith("__"):
        return PROTECTED
    return PUBLIC


def is_dunder(name):
    return len(name) > 4 and name.startswith("__") and name.endswith("__")


@dataclass
class AttributeInfo:
    name: str
    type_name: str = ""
    static: bool = False
    prop: bool = False

    @property
    def visibility(self):
        return visibility_of(self.name)

    def label(self):
        text = f"{self.visibility} {self.name}"
        if self.type_name:
            text += f": {self.type_name}"
        return text


@dataclass
class MethodInfo:
    name: str
    params: list = field(default_factory=list)
    returns: str = ""
    static: bool = False
    class_method: bool = False
    abstract: bool = False

    @property
    def visibility(self):
        return visibility_of(self.name)

    def label(self):
        text = f"{self.visibility} {self.name}({', '.join(self.params)})"
        if self.returns:
            text += f": {self.returns}"
        return text


@dataclass
class Usage:
    name: str
    kind: str


@dataclass
class ClassInfo:
    name: str
    module: str
    path: str
    lineno: int
    bases: list = field(default_factory=list)
    external_bases: list = field(default_factory=list)
    attributes: list = field(default_factory=list)
    methods: list = field(default_factory=list)
    usages: list = field(default_factory=list)
    abstract: bool = False
    doc: str = ""

    @property
    def key(self):
        return f"{self.module}.{self.name}"

    def attribute(self, name):
        for item in self.attributes:
            if item.name == name:
                return item
        return None

    def method(self, name):
        for item in self.methods:
            if item.name == name:
                return item
        return None


@dataclass
class ModuleInfo:
    name: str
    path: str
    is_package: bool = False
    raw_imports: list = field(default_factory=list)
    imports: set = field(default_factory=set)
    classes: list = field(default_factory=list)


@dataclass
class Relation:
    source: str
    target: str
    kind: str


class ProjectModel:
    def __init__(self, root):
        self.root = root
        self.modules = {}
        self.classes = {}
        self.by_name = {}
        self.relations = []
        self.errors = []

    def add_module(self, module):
        self.modules[module.name] = module

    def add_class(self, info):
        if info.key in self.classes:
            return
        self.classes[info.key] = info
        self.modules[info.module].classes.append(info.key)
        self.by_name.setdefault(info.name, []).append(info)

    def build(self):
        self.build_imports()
        self.build_relations()

    def package_of(self, module):
        if module.is_package:
            return module.name
        return module.name.rpartition(".")[0]

    def absolute_name(self, module, target, level):
        if level == 0:
            return target
        parts = self.package_of(module).split(".") if self.package_of(module) else []
        if level > 1:
            parts = parts[: len(parts) - (level - 1)]
        base = ".".join(parts)
        if target:
            base = f"{base}.{target}" if base else target
        return base

    def find_module(self, name, module):
        if name in self.modules:
            return name
        package = self.package_of(module)
        if package and f"{package}.{name}" in self.modules:
            return f"{package}.{name}"
        matches = [key for key in self.modules if key.endswith("." + name)]
        if len(matches) == 1:
            return matches[0]
        return None

    def build_imports(self):
        for module in self.modules.values():
            for target, level, names in module.raw_imports:
                base = self.absolute_name(module, target, level)
                if base is None:
                    continue
                candidates = []
                if base:
                    candidates.append(base)
                for name in names:
                    candidates.append(f"{base}.{name}" if base else name)
                if level == 0 and "." in base:
                    parts = base.split(".")
                    for size in range(len(parts) - 1, 0, -1):
                        candidates.append(".".join(parts[:size]))
                for candidate in candidates:
                    found = self.find_module(candidate, module)
                    if found and found != module.name:
                        module.imports.add(found)

    def resolve(self, name, from_module):
        parts = name.split(".")
        candidates = self.by_name.get(parts[-1], [])
        if not candidates:
            return None
        if len(parts) > 1:
            prefix = parts[-2]
            candidates = [item for item in candidates if item.module.split(".")[-1] == prefix]
            if not candidates:
                return None
        if len(candidates) == 1:
            return candidates[0]
        for item in candidates:
            if item.module == from_module:
                return item
        module = self.modules.get(from_module)
        if module is not None:
            for item in candidates:
                if item.module in module.imports:
                    return item
        package = from_module.rpartition(".")[0]
        for item in candidates:
            if item.module.rpartition(".")[0] == package:
                return item
        return candidates[0]

    def ancestors(self, key, base_map):
        result = set()
        stack = list(base_map.get(key, []))
        while stack:
            current = stack.pop()
            if current in result:
                continue
            result.add(current)
            stack.extend(base_map.get(current, []))
        return result

    def build_relations(self):
        self.relations = []
        base_map = {}
        for info in self.classes.values():
            info.external_bases = []
            base_map[info.key] = []
            for base in info.bases:
                target = self.resolve(base, info.module)
                if target is None:
                    info.external_bases.append(base)
                elif target.key != info.key:
                    base_map[info.key].append(target.key)
                    self.relations.append(Relation(info.key, target.key, INHERITANCE))
        for info in self.classes.values():
            blocked = self.ancestors(info.key, base_map)
            links = {}
            for usage in info.usages:
                target = self.resolve(usage.name, info.module)
                if target is None or target.key == info.key or target.key in blocked:
                    continue
                current = links.get(target.key)
                if current is None or RELATION_PRIORITY[usage.kind] > RELATION_PRIORITY[current]:
                    links[target.key] = usage.kind
            for key, kind in links.items():
                self.relations.append(Relation(info.key, key, kind))

    def outgoing(self, key):
        return [item for item in self.relations if item.source == key]

    def incoming(self, key):
        return [item for item in self.relations if item.target == key]

    def imported_by(self, name):
        return sorted(item.name for item in self.modules.values() if name in item.imports)