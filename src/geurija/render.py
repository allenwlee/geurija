"""Draw the same trace for print and motion using Manim's Cairo renderer."""

from pathlib import Path
from tempfile import TemporaryDirectory

from manim import (
    Circle, DashedLine, LEFT, Line, RIGHT, RoundedRectangle, Scene,
    Square, Text, UpdateFromAlphaFunc, linear, smooth, tempconfig,
)
import numpy as np

from .scene import Trace

BACKGROUND = "#101820"
PANEL = "#182831"
EDGE = "#365260"
TEXT = "#F1F5F3"
MUTED = "#B2C2CB"
CYAN = "#74DDE3"
AMBER = "#FFCD86"


def caption(content, x, y, size, width, color=TEXT, weight="NORMAL"):
    text = Text(content, font="sans-serif", font_size=size, weight=weight,
                color=color, disable_ligatures=True)
    if text.width > width:
        text.scale_to_fit_width(width)
    text.move_to([x, y, 0], aligned_edge=LEFT)
    return text


class TraceScene(Scene):
    def __init__(self, trace, seconds):
        self.trace = trace
        self.seconds = seconds
        super().__init__()

    def construct(self):
        trace = self.trace
        self.add(
            caption(trace.context, -6.55, 3.52, 18, 12.8, CYAN),
            caption(trace.title, -6.55, 2.96, 40, 12.8, weight="BOLD"),
            caption(trace.subject, -6.55, 2.42, 22, 12.8, MUTED),
        )
        count = len(trace.steps)
        height = min(1.25, 5.45 / count)
        first_y = 1.95 - height / 2
        stops = []
        for i, step in enumerate(trace.steps):
            y = first_y - i * height
            point = np.array([-6.22, y, 0])
            pending = step.state == "pending"
            color = AMBER if pending else CYAN
            if i:
                previous = point + [0, height, 0]
                wire = DashedLine(previous, point, dash_length=0.08) if pending else Line(previous, point)
                self.add(wire.set_stroke(EDGE, width=2))
            self.add(Circle(radius=0.075, color=color, fill_color=BACKGROUND, fill_opacity=1).move_to(point))
            panel = RoundedRectangle(width=12.22, height=height * 0.89, corner_radius=0.10,
                                     stroke_color=EDGE, stroke_width=1, fill_color=PANEL, fill_opacity=1)
            panel.move_to([0.42, y, 0])
            right_x = 2.10
            self.add(
                panel,
                caption(step.label, -5.42, y + height * 0.16, 25, 7.1, weight="BOLD"),
                caption(step.detail, -5.42, y - height * 0.17, 18, 7.08, MUTED),
                caption(step.operation, right_x, y + height * 0.16, 17, 4.12, color),
                caption(step.evidence, right_x, y - height * 0.17, 16, 4.12, MUTED),
            )
            if not pending:
                stops.append(point)
        last_pending = trace.steps[-1].state == "pending"
        footer = "Pending   /   " + trace.steps[-1].label if last_pending else "Last observed   /   " + trace.steps[-1].label
        self.add(
            Line(LEFT * 6.55, RIGHT * 6.55).shift([0, -3.36, 0]).set_stroke(EDGE, width=1),
            caption(footer, -6.55, -3.66, 19, 12.8, AMBER if last_pending else CYAN),
        )
        if not stops:
            self.wait(self.seconds)
            return
        token = Square(side_length=0.20, stroke_color=BACKGROUND, stroke_width=2,
                       fill_color=CYAN, fill_opacity=1).rotate(np.pi / 4)
        token.move_to(stops[0])
        self.add(token)
        if len(stops) == 1:
            self.wait(self.seconds)
            return

        def follow(token, alpha):
            # Leave reading time at both ends and pause at each observed handoff.
            progress = np.clip((alpha - 0.1) / 0.72, 0, 1) * (len(stops) - 1)
            index = min(int(progress), len(stops) - 2)
            fraction = smooth(float(np.clip((progress - index - 0.25) / 0.75, 0, 1)))
            token.move_to((1 - fraction) * stops[index] + fraction * stops[index + 1])

        self.play(UpdateFromAlphaFunc(token, follow), run_time=self.seconds, rate_func=linear)


def render_trace(trace: Trace, output: Path, seconds: int):
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    still = output.suffix.lower() == ".png"
    # A private directory per invocation keeps simultaneous exports independent.
    # Putting it beside the destination also makes the final rename atomic.
    with TemporaryDirectory(prefix=".geurija-", dir=output.parent) as temporary:
        with tempconfig({
            "media_dir": temporary, "format": "png" if still else "mp4",
            "renderer": "cairo", "background_color": BACKGROUND,
            "frame_width": 128 / 9, "frame_height": 8,
            "pixel_width": 1280, "pixel_height": 720, "frame_rate": 30,
            "disable_caching": True, "progress_bar": "none", "preview": False,
        }):
            scene = TraceScene(trace, seconds)
            scene.render()
            writer = scene.renderer.file_writer
            artifact = writer.image_file_path if still else writer.movie_file_path
            artifact.replace(output)
