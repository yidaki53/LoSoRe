"""CLI wrapper for raw-binary evidence bundle construction."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import bundle_builder  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--target", default=None)
    parser.add_argument("--workspace", type=pathlib.Path, default=ROOT)
    parser.add_argument("--processor", default=None)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--no-decompile", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = bundle_builder.build_bundle(
            binary=pathlib.Path(args.binary),
            target=args.target,
            workspace=args.workspace,
            processor=args.processor,
            timeout=args.timeout,
            run_decompiler=not args.no_decompile,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, indent=2))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] in ("ready", "partial") else 1


if __name__ == "__main__":
    sys.exit(main())
