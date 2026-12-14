#!/usr/bin/env python3
"""CLI for the bounded assistant-as-generator recovery driver.

Bridges the sanctioned per-routine path using only existing engine gates:

  dossier   assemble the evidence-only packet + census classification for a
            routine (paths/hashes only; no verified source, candidate bodies
            or decompiler output enter the packet).
  evaluate  oracle_gate.evaluate_routine: training-first, terminal one-shot.
            Refuses an existing output directory (evaluated archives are
            never reused or overwritten).
  run       evaluate, then promote through oracle_gate.promote only when the
            decision is verified and promotion-eligible. Promotion records
            the single gate decision into source, RL replay and DL eligibility.

Usage:
    python3 tools/run_agent_recovery.py dossier --target liero --routine FUN_24dd_4654
    python3 tools/run_agent_recovery.py evaluate --target liero --routine FUN_X \
        --source targets/liero/src/FUN_X.inc --output targets/liero/runs/eval-FUN_X-<suffix>
    python3 tools/run_agent_recovery.py run --target liero --routine FUN_X \
        --source targets/liero/src/FUN_X.inc --output targets/liero/runs/eval-FUN_X-<suffix>
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import agent_recovery


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("dossier", "evaluate", "run"):
        p = sub.add_parser(name)
        p.add_argument("--target", default="liero")
        p.add_argument("--routine", required=True)
        p.add_argument("--root", type=pathlib.Path, default=ROOT)
        if name in ("evaluate", "run"):
            p.add_argument(
                "--source", required=True, type=pathlib.Path,
                help="candidate .inc (repo-relative or absolute)",
            )
            p.add_argument(
                "--output", required=True, type=pathlib.Path,
                help="fresh eval directory (must not exist)",
            )
    args = parser.parse_args()

    root = args.root
    source = getattr(args, "source", None)
    output = getattr(args, "output", None)
    if source is not None and not source.is_absolute():
        source = root / source
    if output is not None and not output.is_absolute():
        output = root / output

    if args.command == "dossier":
        result = agent_recovery.dossier(root, args.target, args.routine)
    elif args.command == "evaluate":
        result = agent_recovery.evaluate(
            root, args.target, args.routine, source, output
        )
    else:
        result = agent_recovery.run(
            root, args.target, args.routine, source, output
        )
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()