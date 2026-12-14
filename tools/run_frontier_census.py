#!/usr/bin/env python3
"""CLI for the fixture-support census over a target's routine inventory.

Classifies every routine as verified / fixture-supported / unsupported with
the exact derived_declaration blocker category, plus hot unverified branch
targets and callees for callee-first planning. Analysis only; never promotes.

Usage:
    python3 tools/run_frontier_census.py --target liero [--summary] [--output FILE]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import frontier_census


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="liero")
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    parser.add_argument(
        "--summary",
        action="store_true",
        help="omit per-routine rows from the output",
    )
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=None,
        help="also write the census JSON to this file",
    )
    args = parser.parse_args()

    result = frontier_census.census(args.root, args.target)
    if args.summary:
        result = {key: value for key, value in result.items() if key != "rows"}
    text = json.dumps(result, indent=2, sort_keys=True)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()