"""Read the small, linear scene format used for stills and clips."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Step:
    label: str
    operation: str
    detail: str
    evidence: str
    state: str


@dataclass(frozen=True)
class Trace:
    title: str
    subject: str
    context: str
    steps: tuple[Step, ...]


def _fields(row, names, where):
    if not isinstance(row, dict):
        raise ValueError(f"{where} must be an object")
    extra = row.keys() - names
    if extra:
        raise ValueError(f"Unknown fields in {where}: {', '.join(sorted(extra))}")
    for field in names - {"steps"}:
        value = row.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
            raise ValueError(f"{where}.{field} must contain one line of text")


def load_trace(path: Path) -> Trace:
    raw = json.loads(path.read_text(encoding="utf-8"))
    _fields(raw, {"title", "subject", "context", "steps"}, "scene")
    rows = raw.get("steps")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 6:
        raise ValueError("A scene needs 1 to 6 steps. Split a longer journey into scenes.")
    steps = []
    for number, row in enumerate(rows, start=1):
        _fields(row, set(Step.__annotations__), f"step {number}")
        step = Step(**row)
        if step.state not in {"observed", "pending"}:
            raise ValueError(f"step {number}.state must be observed or pending")
        if step.state == "pending" and number != len(rows):
            raise ValueError(f"step {number} is pending. End this trace at that handoff.")
        steps.append(step)
    return Trace(raw["title"], raw["subject"], raw["context"], tuple(steps))
