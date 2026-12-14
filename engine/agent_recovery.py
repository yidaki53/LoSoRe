"""Bounded driver for the sanctioned assistant-as-generator recovery path.

This is NOT a second orchestrator: ``engine/recovery_loop.py`` remains the
single recovery loop. This module bridges the three sanctioned steps for
ONE routine at a time, using only existing engine gates:

1. ``dossier``  - assemble the binary-derived evidence packet (via
   ``engine.target_packet``), the fixture-census classification (via
   ``engine.frontier_census``) and composition/fixture metadata into one
   JSON-serialisable dict for the generating agent to read. It carries
   paths and hashes, never verified source examples, candidate bodies or
   decompiler output (same source policy as the autonomous packet).
2. ``evaluate`` - ``engine.oracle_gate.evaluate_routine`` (training-first,
   terminal one-shot). An existing output directory is refused so an
   evaluated archive is never reused or overwritten.
3. ``promote``  - write the arm.json summary artifact and call
   ``engine.oracle_gate.promote`` with the computed decision as the gate.
   Promotion is refused unless the decision is verified and
   promotion-eligible; ``oracle_gate.promote`` then records the single gate
   decision into source promotion, RL replay and DL eligibility.

Method string follows the established promotions (recovery.json reviewer):
``assistant-as-generator oracle-gated (routine-trace-parity)``.
"""

from __future__ import annotations

import json
import pathlib
from typing import Any

from engine import (
    fixture_candidates,
    frontier_census,
    oracle_gate,
    target_packet,
)

METHOD = "assistant-as-generator oracle-gated (routine-trace-parity)"
ARM_METHOD = "assistant-as-generator"
ORACLE = oracle_gate.DEFAULT_ORACLE


def _rel(path: pathlib.Path, root: pathlib.Path) -> str:
    try:
        return str(pathlib.Path(path).resolve().relative_to(root.resolve()))
    except ValueError:
        return str(path)


def dossier(
    root: pathlib.Path, target: str, routine: str
) -> dict[str, Any]:
    """Evidence-only packet for one routine; safe to print as JSON."""
    root = pathlib.Path(root)
    evidence = target_packet.evidence_for_routine(root, target, routine)
    classification = frontier_census.classify(root, target, routine)
    composed = evidence.get("composed")
    callee_sources = []
    if composed:
        for callee in composed.get("callees", []):
            callee_sources.append(
                _rel(root / "targets" / target / "src" / f"{callee}.inc", root)
            )
    fixture_meta: dict[str, Any] = {
        "supported": classification.get("supported", False),
        "composable": classification.get("composable", False),
        "adapter": fixture_candidates.adapter_for(root, target, routine),
    }
    return {
        "routine": routine,
        "target": target,
        "method": METHOD,
        "classification": classification,
        "evidence": {
            "binary": evidence.get("binary"),
            "bytes_sha256": (evidence.get("bytes") or {}).get("sha256"),
            "bytes_hex": (evidence.get("bytes") or {}).get("hex"),
            "composed_asm": (evidence.get("bytes") or {}).get("composed_asm"),
            "assembly_sha256": evidence.get("assembly_sha256"),
            "decompiler_sha256": evidence.get("decompiler_sha256"),
            "evidence_gate": (
                evidence.get("static_evidence") or {}
            ).get("gate"),
            "declaration": (
                evidence.get("oracle_contract") or {}
            ).get("declaration"),
            "composed": composed and {
                key: composed[key]
                for key in ("declaration", "near", "cleanup", "return_index", "callees")
            },
            "matrix": evidence.get("matrix"),
        },
        "fixture": fixture_meta,
        "verified_callee_sources": callee_sources,
        "source_paths": {
            "asm": _rel(
                root / "targets" / target / "asm" / f"{routine}.s", root
            ),
            "decomp": _rel(
                root / "targets" / target / "decomp" / f"{routine}.c", root
            ),
            "candidate": _rel(
                root / "targets" / target / "src" / f"{routine}.inc", root
            ),
        },
        "source_policy": evidence.get("source_policy"),
    }


def _arm_artifact(
    routine: str, target: str, decision: dict[str, Any]
) -> dict[str, Any]:
    return {
        "routine": routine,
        "target": target,
        "method": ARM_METHOD,
        "oracle": ORACLE,
        "status": "valid-source",
        "training": {
            "compile": (decision.get("training", {}).get("compile") or {}).get(
                "status"
            ),
            "passed": oracle_gate.suite_passed(
                decision.get("training", {}), "training"
            ),
        },
        "terminal": {
            "compile": (decision.get("terminal", {}).get("compile") or {}).get(
                "status"
            ),
            "passed": oracle_gate.suite_passed(
                decision.get("terminal", {}), "terminal"
            ),
        },
    }


def evaluate(
    root: pathlib.Path,
    target: str,
    routine: str,
    source: pathlib.Path,
    output: pathlib.Path,
) -> dict[str, Any]:
    """Training-first, terminal one-shot; refuses an existing output dir."""
    root = pathlib.Path(root)
    output = pathlib.Path(output)
    if output.exists():
        raise FileExistsError(
            f"evaluated archive must never be reused or overwritten: {output}"
        )
    return oracle_gate.evaluate_routine(root, target, routine, source, output)


def promote(
    root: pathlib.Path,
    target: str,
    routine: str,
    source: pathlib.Path,
    eval_dir: pathlib.Path,
    decision: dict[str, Any],
) -> dict[str, Any]:
    """Gate-check then promote through oracle_gate; never forces a verdict."""
    root = pathlib.Path(root)
    if decision.get("status") != "verified" or not decision.get(
        "promotion_eligible"
    ):
        return {
            "status": "refused",
            "reason": decision.get("reason", "decision is not verified"),
            "routine": routine,
        }
    eval_dir = pathlib.Path(eval_dir)
    archive = eval_dir / "arm.json"
    archive.write_text(json.dumps(_arm_artifact(routine, target, decision), indent=2) + "\n")
    return oracle_gate.promote(
        root, target, routine, METHOD, pathlib.Path(source), eval_dir,
        str(archive), oracle=ORACLE, gate=decision, action=METHOD,
    )


def run(
    root: pathlib.Path,
    target: str,
    routine: str,
    source: pathlib.Path,
    output: pathlib.Path,
) -> dict[str, Any]:
    """Evaluate then promote-on-pass for one routine; returns the full record."""
    root = pathlib.Path(root)
    decision = evaluate(root, target, routine, source, output)
    record: dict[str, Any] = {
        "routine": routine,
        "target": target,
        "method": METHOD,
        "oracle": ORACLE,
        "status": decision.get("status"),
        "promotion_eligible": decision.get("promotion_eligible"),
        "reason": decision.get("reason"),
        "eval_dir": _rel(pathlib.Path(output), root),
    }
    if decision.get("status") == "verified" and decision.get("promotion_eligible"):
        record["promotion"] = promote(
            root, target, routine, source, pathlib.Path(output), decision
        )
    return record