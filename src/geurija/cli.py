"""Command-line entry point."""

import argparse
import sys
from pathlib import Path

from .scene import load_trace

PACKAGE = Path(__file__).parent


def main(argv=None):
    parser = argparse.ArgumentParser(prog="geurija", description="Draw one object's journey through software.")
    commands = parser.add_subparsers(dest="command", required=True)
    example = commands.add_parser("example", help="print an editable fictional scene as JSON")
    example.add_argument("name", nargs="?", default="library-return", choices=("library-return", "lantern"))
    commands.add_parser("skill-path", help="print the bundled agent skill directory")
    render = commands.add_parser("render", help="render a PNG still or an MP4 from a scene")
    render.add_argument("scene", type=Path)
    render.add_argument("output", type=Path)
    render.add_argument("--detail", type=int, choices=(0, 1), help="0: five seconds (default); 1: thirty seconds with speech")
    render.add_argument("--zoom", type=int, choices=(-1, 0, 1, 2),
                        help="-1: inside; 0: method (default); +1: neighbors; +2: enclosing unit")
    render.add_argument("--seconds", type=int, help="render the original whole-trace overview at a custom duration")
    args = parser.parse_args(argv)
    if args.command == "example":
        sys.stdout.write((PACKAGE / "examples" / f"{args.name}.json").read_text(encoding="utf-8"))
        return 0
    if args.command == "skill-path":
        print(PACKAGE / "skills/geurija")
        return 0
    if args.seconds is not None and (args.detail is not None or args.zoom is not None):
        parser.error("--seconds selects the whole-trace overview; choose --detail and --zoom for a method view")
    if args.seconds is not None and args.seconds < 1:
        parser.error("--seconds must be positive")
    if args.output.suffix.lower() not in {".png", ".mp4"}:
        parser.error("choose an output ending in .png or .mp4")
    try:
        trace = load_trace(args.scene)
        from .render import render_trace

        render_trace(trace, args.output, args.seconds, detail=args.detail or 0, zoom=args.zoom or 0)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"geurija: {exc}\n")
    print(args.output)
    return 0
