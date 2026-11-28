from dataclasses import dataclass, field

INHERITANCE = "inheritance"
COMPOSITION = "composition"
ASSOCIATION = "association"


@dataclass
class ClassInfo:
    name: str
    module: str
    bases: list = field(default_factory=list)
    attributes: list = field(default_factory=list)
    methods: list = field(default_factory=list)
    abstract: bool = False
    creates: set = field(default_factory=set)
    mentions: set = field(default_factory=set)


@dataclass
class Relation:
    source: str
    target: str
    kind: str


class ProjectModel:
    def __init__(self):
        self.classes = {}
        self.relations = []

    def add_class(self, info):
        self.classes[info.name] = info

    def add_relation(self, source, target, kind):
        if target in self.classes and source != target:
            self.relations.append(Relation(source, target, kind))

    def related(self, source, target):
        return any(item.source == source and item.target == target for item in self.relations)

    def build_relations(self):
        for info in self.classes.values():
            for base in info.bases:
                self.add_relation(info.name, base, INHERITANCE)
            for name in sorted(info.creates):
                self.add_relation(info.name, name, COMPOSITION)
            for name in sorted(info.mentions):
                if not self.related(info.name, name):
                    self.add_relation(info.name, name, ASSOCIATION)