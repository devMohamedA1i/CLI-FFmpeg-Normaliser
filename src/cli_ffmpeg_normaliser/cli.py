"""CLI for cli-ffmpeg-normaliser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_normalize_command, normalize_file, scan_file


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-ffmpeg-normaliser",
        description="Batch normalise audio loudness to EBU R128 levels.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="measure integrated loudness")
    scan.add_argument("input", type=Path)
    scan.add_argument("--json", action="store_true")
    norm = sub.add_parser("normalize", help="two-pass loudness normalisation")
    norm.add_argument("input", type=Path)
    norm.add_argument("output", type=Path)
    norm.add_argument("--target-lufs", type=float, default=-14.0)
    norm.add_argument("--true-peak", type=float, default=-1.0)
    norm.add_argument("--dynamic", action="store_true", help="single-pass dynamic loudnorm")
    norm.add_argument("--dry-run", action="store_true")
    norm.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "scan":
            measurement = scan_file(args.input)
            if args.json:
                print(json.dumps(measurement.to_dict(), indent=2))
            else:
                print(
                    f"I={measurement.input_i} TP={measurement.input_tp} LRA={measurement.input_lra}"
                )
            return 0
        if args.dry_run:
            command = build_normalize_command(
                args.input, args.output, args.target_lufs, args.true_peak, dynamic=args.dynamic
            )
            print(json.dumps({"command": command}) if args.json else " ".join(command))
            return 0
        result = normalize_file(
            args.input, args.output, args.target_lufs, args.true_peak, args.dynamic
        )
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"wrote {args.output}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
