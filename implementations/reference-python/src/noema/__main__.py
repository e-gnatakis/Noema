"""Command-line entry point for the NOEMA reference kernel."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from . import NoemaError, run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run an experimental NOEMA source file"
    )
    parser.add_argument("source", type=Path, help="Path to a .noema source file")
    args = parser.parse_args(argv)

    try:
        source = args.source.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"noema: cannot read {args.source}: {exc}", file=sys.stderr)
        return 2

    try:
        result = run(source)
    except NoemaError as exc:
        print(f"{args.source}: {exc}", file=sys.stderr)
        return 1

    for line in result.output:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
