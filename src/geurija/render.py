"""Draw the same trace for print and motion using Manim's Cairo renderer."""

from pathlib import Path
from tempfile import TemporaryDirectory

from manim import (
    Circle, DashedLine, LEFT, Line, RIGHT, RoundedRectangle, Scene,
    Square, Text, UpdateFromAlphaFunc, VGroup, FadeIn, TransformFromCopy,
    AnimationGroup, linear, smooth, tempconfig,
)
import numpy as np

from .scene import Trace
from .voice import make_voice, mux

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


def box(x, y, width, height, edge=EDGE):
    return RoundedRectangle(width=width, height=height, corner_radius=0.09,
                            stroke_color=edge, stroke_width=1.5, fill_color=PANEL,
                            fill_opacity=1).move_to([x, y, 0])


class MethodScene(Scene):
    def __init__(self, trace, zoom, frames):
        self.trace, self.zoom, self.frames = trace, zoom, frames
        super().__init__()

    def construct(self):
        trace = self.trace
        focus = trace.steps[trace.focus]
        unit, members = trace.scope(self.zoom)
        self.add(
            caption(trace.context, -6.4, 3.55, 16, 12.8, CYAN),
            caption(focus.label, -6.4, 3.02, 38, 12.8, weight="BOLD"),
            caption(f"{trace.subject}    /    {unit}", -6.4, 2.42, 20, 12.8, MUTED),
        )
        if self.zoom:
            width = 12.8 / len(members)
            for i, step in enumerate(members):
                x = -6.4 + i * width
                edge = AMBER if step.state == "pending" else CYAN if step is focus else EDGE
                self.add(box(x + width / 2, 1.69, width - 0.12, 0.8, edge),
                         caption(step.label, x + 0.12, 1.83, 18, width - 0.38),
                         caption(step.operation, x + 0.12, 1.53, 14, width - 0.38, MUTED))
        if trace.write:
            self.link_write(trace.write, focus)
        else:
            self.trace_step(focus)

    def beat(self, index, animations=()):
        frames = self.frames[index]
        if animations:
            move = min(frames, 25 if index == 1 else 15)
            self.play(AnimationGroup(*animations), run_time=move / 30)
            frames -= move
        if frames:
            self.wait(frames / 30, frozen_frame=True)

    def link_write(self, write, focus):
        if write.cause and self.zoom == 0:
            self.add(caption(write.cause, -6.4, 1.74, 22, 12.8, MUTED))
        self.add(box(-4.75, 0.32, 3.30, 1.66), box(3.87, 0.32, 5.06, 1.66),
                 caption(write.source, -6.11, 0.83, 21, 2.8, MUTED),
                 caption(write.target, 1.68, 0.83, 21, 4.25, MUTED),
                 box(0, -1.81, 12.8, 2.34),
                 caption(write.table, -6.09, -1.06, 23, 4.16, weight="BOLD"),
                 caption(write.columns[0], -1.80, -1.06, 20, 3.55, MUTED),
                 caption(write.columns[1], 2.43, -1.06, 20, 3.55, MUTED))
        source = caption(write.key, -6.11, 0.18, 32, 2.8, CYAN, "BOLD")
        self.add(source)
        targets = []
        arrivals = []
        for i, key in enumerate(write.keys):
            y = 0.35 - i * 0.36
            target = caption(key, 1.68, y, 22, 4.25, AMBER, "BOLD")
            targets.append(target)
            if write.labels:
                finding = caption(write.labels[i], -2.76, y, 19, 3.8, AMBER)
                self.add(finding)
                arrivals.append(TransformFromCopy(finding, target))
            else:
                arrivals.append(FadeIn(target))
        self.beat(0, arrivals)
        copies = []
        for i, target in enumerate(targets):
            y = -1.65 - 0.46 * i
            copies.extend([TransformFromCopy(source, caption(write.key, -1.80, y, 24, 3.55, CYAN, "BOLD")),
                           TransformFromCopy(target, caption(write.keys[i], 2.43, y, 24, 3.55, AMBER, "BOLD"))])
        self.beat(1, copies)
        self.beat(2, [FadeIn(caption(focus.detail, -6.4, -3.44, 24, 12.8, TEXT, "BOLD"))])

    def trace_step(self, focus):
        # Keep the call in place while its effect and supporting record appear.
        self.add(box(0, -0.85, 12.8, 3.56),
                 caption(focus.operation, -5.98, 0.42, 27, 11.9, CYAN, "BOLD"))
        self.beat(0)
        self.beat(1, [FadeIn(caption(focus.detail, -5.98, -0.48, 27, 11.9))])
        evidence = VGroup(
            caption("Pending" if focus.state == "pending" else "Evidence",
                    -5.98, -1.45, 19, 11.9, AMBER if focus.state == "pending" else MUTED),
            caption(focus.evidence, -5.98, -2.05, 25, 11.9),
        )
        self.beat(2, [FadeIn(evidence)])


def render_trace(trace: Trace, output: Path, seconds: int | None = None, *, detail=0, zoom=0):
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    still = output.suffix.lower() == ".png"
    # A private directory per invocation keeps simultaneous exports independent.
    # Putting it beside the destination also makes the final rename atomic.
    with TemporaryDirectory(prefix=".geurija-", dir=output.parent) as temporary:
        root = Path(temporary)
        frames = [40, 55, 55]
        soundtrack = None
        if seconds is None:
            trace.scope(zoom)
            if detail and not still:
                if zoom not in trace.narration:
                    raise ValueError(f"Add three narration beats for zoom {zoom} to render detail 1")
                soundtrack, frames = make_voice(trace.narration[zoom], root)
        with tempconfig({
            "media_dir": temporary, "format": "png" if still else "mp4",
            "renderer": "cairo", "background_color": BACKGROUND,
            "frame_width": 128 / 9, "frame_height": 8,
            "pixel_width": 1280, "pixel_height": 720, "frame_rate": 30,
            "disable_caching": True, "progress_bar": "none", "preview": False,
        }):
            scene = TraceScene(trace, seconds) if seconds is not None else MethodScene(trace, zoom, frames)
            scene.render()
            writer = scene.renderer.file_writer
            artifact = writer.image_file_path if still else writer.movie_file_path
        if soundtrack:
            narrated = root / "narrated.mp4"
            mux(artifact, soundtrack, narrated)
            artifact = narrated
        artifact.replace(output)
