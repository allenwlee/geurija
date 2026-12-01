"""Command-line entry point."""

import argparse
import sys
from pathlib import Path

from .scene import load_trace

PACKAGE = Path(__file__).parent


def main(argv=None):
    parser = argparse.ArgumentParser(prog="geurija", description="Draw one object's journey through software.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("example", help="print an editable fictional scene as JSON")
    commands.add_parser("skill-path", help="print the bundled agent skill directory")
    render = commands.add_parser("render", help="render a PNG still or an MP4 from a scene")
    render.add_argument("scene", type=Path)
    render.add_argument("output", type=Path)
    render.add_argument("--seconds", type=int, default=10, help="movie duration in whole seconds (default 10)")
    args = parser.parse_args(argv)
    if args.command == "example":
        sys.stdout.write((PACKAGE / "examples/library-return.json").read_text(encoding="utf-8"))
        return 0
    if args.command == "skill-path":
        print(PACKAGE / "skills/geurija")
        return 0
    if args.seconds < 1:
        parser.error("--seconds must be positive")
    if args.output.suffix.lower() not in {".png", ".mp4"}:
        parser.error("choose an output ending in .png or .mp4")
    try:
        trace = load_trace(args.scene)
        from .render import render_trace

        render_trace(trace, args.output, args.seconds)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"geurija: {exc}\n")
    print(args.output)
    return 0
