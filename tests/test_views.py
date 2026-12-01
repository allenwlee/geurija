import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from geurija.scene import load_trace


EXAMPLE = Path(__file__).resolve().parents[1] / "src/geurija/examples/lantern.json"


class MethodViewTests(unittest.TestCase):
    def test_scope_uses_the_actual_parent_and_trace_order(self):
        trace = load_trace(EXAMPLE)
        self.assertEqual(trace.scope(0)[1], (trace.steps[2],))
        self.assertEqual(trace.scope(1)[1], trace.steps[1:4])
        self.assertEqual(trace.scope(2), ("Release publication", trace.steps[:3]))
        self.assertEqual(trace.scope(-1)[1], trace.inside)
        self.assertEqual(replace(trace, focus=0).scope(1)[1], trace.steps[:2])
        self.assertEqual(replace(trace, focus=3).scope(1)[1], trace.steps[2:])

    def test_a_plain_trace_cannot_invent_internals_or_a_parent(self):
        trace = replace(load_trace(EXAMPLE), inside=(), parent_steps=())
        for zoom in (-1, 2):
            with self.subTest(zoom=zoom), self.assertRaises(ValueError):
                trace.scope(zoom)

    def test_pending_focus_cannot_show_a_committed_write(self):
        raw = json.loads(EXAMPLE.read_text())
        raw["focus"] = 3
        raw["steps"][-1]["state"] = "pending"
        raw.pop("parent")
        with tempfile.TemporaryDirectory() as root:
            scene = Path(root) / "scene.json"
            scene.write_text(json.dumps(raw))
            with self.assertRaisesRegex(ValueError, "observed focus"):
                load_trace(scene)
