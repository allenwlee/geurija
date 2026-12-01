"""Load the trace and select the evidence that belongs at each zoom."""

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Step:
    label: str
    operation: str
    detail: str
    evidence: str
    state: str


@dataclass(frozen=True)
class LinkWrite:
    source: str
    key: str
    target: str
    keys: tuple[str, ...]
    table: str
    columns: tuple[str, str]
    labels: tuple[str, ...] = ()
    cause: str = ""


@dataclass(frozen=True)
class Trace:
    title: str
    subject: str
    context: str
    steps: tuple[Step, ...]
    focus: int = 0
    inside: tuple[Step, ...] = ()
    parent: str = ""
    parent_steps: tuple[Step, ...] = ()
    narration: dict = field(default_factory=dict)
    write: LinkWrite | None = None

    def scope(self, zoom):
        step = self.steps[self.focus]
        if zoom == 0:
            return step.operation, (step,)
        if zoom == 1:
            return "Adjacent steps", self.steps[max(0, self.focus - 1):self.focus + 2]
        if zoom == -1 and self.inside:
            return f"Inside {step.operation}", self.inside
        if zoom == 2 and self.parent_steps:
            return self.parent, self.parent_steps
        raise ValueError(f"Supply the {'inside steps' if zoom == -1 else 'enclosing unit and its members'} for zoom {zoom}.")


def _text(value, name):
    if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
        raise ValueError(f"{name} must contain one line of text")
    return value


def _fields(row, required, optional, where):
    if not isinstance(row, dict) or not required <= row.keys() or row.keys() - required - optional:
        raise ValueError(f"Check the required or unknown fields in {where}: {sorted(required)} required")


def _array(value, name, minimum=1, maximum=6):
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ValueError(f"{name} needs {minimum} to {maximum} entries")
    return value


def _steps(rows, name):
    result = []
    for index, row in enumerate(_array(rows, name)):
        _fields(row, set(Step.__annotations__), set(), name)
        step = Step(**{key: _text(value, key) for key, value in row.items()})
        if step.state not in {"observed", "pending"} or (step.state == "pending" and index != len(rows) - 1):
            raise ValueError(f"{name}: use observed, or pending only at the last handoff")
        result.append(step)
    return tuple(result)


def load_trace(path: Path) -> Trace:
    raw = json.loads(path.read_text(encoding="utf-8"))
    _fields(raw, {"title", "subject", "context", "steps"},
            {"focus", "inside", "parent", "narration", "write"}, "scene")
    title, subject, context = (_text(raw[key], key) for key in ("title", "subject", "context"))
    steps = _steps(raw["steps"], "steps")
    focus = raw.get("focus", 0)
    if type(focus) is not int or not 0 <= focus < len(steps):
        raise ValueError("focus must be a zero-based step index")
    inside = _steps(raw["inside"], "inside") if "inside" in raw else ()
    parent_label, members = "", ()
    if "parent" in raw:
        parent = raw["parent"]
        _fields(parent, {"label", "members"}, set(), "parent")
        parent_label = _text(parent["label"], "parent label")
        indices = _array(parent["members"], "parent members")
        if (any(type(i) is not int or not 0 <= i < len(steps) for i in indices)
                or indices != sorted(set(indices)) or focus not in indices):
            raise ValueError("parent members must be ordered step indices including the focus")
        members = tuple(steps[i] for i in indices)
    narration = raw.get("narration", {})
    if not isinstance(narration, dict) or narration.keys() - {"-1", "0", "1", "2"}:
        raise ValueError("narration maps zoom levels to three spoken beats")
    scripts = {int(zoom): tuple(_text(line, "spoken beat") for line in _array(lines, "spoken beats", 3, 3))
               for zoom, lines in narration.items()}
    write = None
    if "write" in raw:
        row = raw["write"]
        _fields(row, {"source", "key", "target", "keys", "table", "columns"}, {"labels", "cause"}, "write")
        if steps[focus].state != "observed":
            raise ValueError("A committed link write needs an observed focus")
        source, key, target, table = (_text(row[k], k) for k in ("source", "key", "target", "table"))
        keys = tuple(_text(v, "target key") for v in _array(row["keys"], "target keys", 1, 3))
        columns = tuple(_text(v, "column") for v in _array(row["columns"], "link columns", 2, 2))
        labels = tuple(_text(v, "key label") for v in _array(row["labels"], "key labels", len(keys), len(keys))) if "labels" in row else ()
        cause = _text(row["cause"], "cause") if "cause" in row else ""
        write = LinkWrite(source, key, target, keys, table, columns, labels, cause)
    return Trace(title, subject, context, steps, focus, inside, parent_label, members, scripts, write)
