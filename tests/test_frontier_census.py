"""Tests for the fixture-support census (engine/frontier_census.py).

Pins the category vocabulary and the agreement between the census and
``fixture_candidates.supported`` / ``oracle_gate.routine_trace_supported``.
Uses a synthetic tmp_path target only; never touches BYOD bytes.
"""

from __future__ import annotations

import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from engine import fixture_candidates, frontier_census, oracle_gate


def _target(tmp_path):
    root = tmp_path
    target_root = root / "targets" / "demo"
    (target_root / "asm").mkdir(parents=True)
    (target_root / "config").mkdir(parents=True)
    functions = [
        {"name": "LEAF", "entry": "1000:0000", "size": 4, "num_instructions": 2},
        {"name": "CALLER", "entry": "1000:0010", "size": 5, "num_instructions": 2},
        {"name": "LOOPED", "entry": "1000:0020", "size": 8, "num_instructions": 4},
        {"name": "DEVICED", "entry": "1000:0030", "size": 4, "num_instructions": 2},
        {"name": "NORETURN", "entry": "1000:0050", "size": 3, "num_instructions": 1},
        {"name": "MULTIRET", "entry": "1000:0060", "size": 8, "num_instructions": 4},
        {"name": "VERIFIED", "entry": "1000:0070", "size": 4, "num_instructions": 2},
    ]
    (target_root / "functions.json").write_text(json.dumps({
        "program": "DEMO.EXE", "num_functions": len(functions),
        "functions": functions,
    }))
    (target_root / "asm" / "LEAF.s").write_text(
        "1000:0000  MOV AX, BX\n1000:0002  RET\n")
    (target_root / "asm" / "CALLER.s").write_text(
        "1000:0010  CALL 0x1000:0000\n1000:0013  RET\n")
    (target_root / "asm" / "LOOPED.s").write_text(
        "1000:0020  MOV CX, 5\n"
        "1000:0023  DEC CX\n"
        "1000:0024  JNZ 0x1000:0023\n"
        "1000:0026  RET\n")
    (target_root / "asm" / "DEVICED.s").write_text(
        "1000:0030  INT 0x21\n1000:0032  RET\n")
    (target_root / "asm" / "NORETURN.s").write_text(
        "1000:0050  JMP 0x2000:0000\n")
    (target_root / "asm" / "MULTIRET.s").write_text(
        "1000:0060  MOV AX, BX\n"
        "1000:0062  RET\n"
        "1000:0063  MOV CX, DX\n"
        "1000:0065  RET\n")
    (target_root / "asm" / "VERIFIED.s").write_text(
        "1000:0070  MOV AX, CX\n1000:0072  RET\n")
    # A contracts file (empty) lets _declared_for fall through to
    # derived_declaration for routines it does not name.
    (target_root / "config" / "routine_contracts.json").write_text(json.dumps({
        "schema_version": 1, "functions": {},
    }))
    # Ledger with VERIFIED on it; everything else unverified.
    knowledge = root / "knowledge"
    knowledge.mkdir(parents=True)
    (knowledge / "knowledge.json").write_text(json.dumps({
        "targets": {"demo": {
            "verified": {"routine-trace-parity": ["VERIFIED"]},
            "num_functions": len(functions),
        }},
    }))
    return root


def test_classify_categories_match_rejection_order(tmp_path):
    root = _target(tmp_path)
    by_name = {
        row["routine"]: row
        for row in (
            frontier_census.classify(root, "demo", name)
            for name in ("LEAF", "CALLER", "LOOPED", "DEVICED",
                         "NORETURN", "MULTIRET", "VERIFIED")
        )
    }
    assert by_name["LEAF"]["category"] == "fixture-supported"
    assert by_name["LEAF"]["supported"] is True
    assert by_name["CALLER"]["category"] == "call"
    assert by_name["CALLER"]["callees"] == [{"routine": "LEAF", "verified": False}]
    assert by_name["LOOPED"]["category"] == "unbounded-or-external-branch"
    assert "loop" in by_name["LOOPED"]["detail"]["causes"]
    assert by_name["LOOPED"]["detail"]["transfer_class"] == "none"
    assert by_name["DEVICED"]["category"] == "device"
    assert by_name["NORETURN"]["category"] == "no-return"
    assert by_name["MULTIRET"]["category"] == "multi-return"
    assert by_name["VERIFIED"]["verified"] is True
    assert by_name["VERIFIED"]["category"] == "fixture-supported"


def test_classify_supported_agrees_with_routine_trace_supported(tmp_path):
    root = _target(tmp_path)
    for name in ("LEAF", "CALLER", "LOOPED", "DEVICED",
                 "NORETURN", "MULTIRET", "VERIFIED"):
        row = frontier_census.classify(root, "demo", name)
        assert row["supported"] == fixture_candidates.supported(
            root, "demo", name
        )
        assert row["supported"] == oracle_gate.routine_trace_supported(
            "demo", name, root=root
        )


def test_census_summary_counts_and_hot_lists(tmp_path):
    root = _target(tmp_path)
    result = frontier_census.census(root, "demo")
    assert result["total"] == 7
    assert result["verified"] == 1
    assert result["fixture_supported"] == 2  # LEAF + VERIFIED
    assert result["fixture_supported_verified"] == 1
    assert result["fixture_supported_unverified"] == 1
    assert result["unsupported"] == 5  # CALLER, LOOPED, DEVICED, NORETURN, MULTIRET
    # Categories present.
    assert result["categories"]["call"] == 1
    assert result["categories"]["unbounded-or-external-branch"] == 1
    assert result["categories"]["device"] == 1
    assert result["categories"]["no-return"] == 1
    assert result["categories"]["multi-return"] == 1
    # Hot callee: CALLER -> LEAF (unverified).
    assert result["hot_unverified_callees"].get("LEAF") == 1
    # No composable routines in this synthetic target.
    assert result["composable_unverified"] == []


def test_census_unsupported_count_is_exact(tmp_path):
    root = _target(tmp_path)
    result = frontier_census.census(root, "demo")
    rows = result["rows"]
    unsupported = [
        r for r in rows if not r["supported"] and not r["verified"]
    ]
    assert result["unsupported"] == len(unsupported)
    assert {r["routine"] for r in unsupported} == {
        "CALLER", "LOOPED", "DEVICED", "NORETURN", "MULTIRET",
    }


def test_branch_causes_detect_loop_and_unresolvable(tmp_path):
    root = _target(tmp_path)
    # Append an unresolvable indirect branch routine.
    target_root = root / "targets" / "demo"
    (target_root / "asm" / "INDIRECT.s").write_text(
        "1000:0080  JMP [BX]\n")
    functions_path = target_root / "functions.json"
    functions = json.loads(functions_path.read_text())
    functions["functions"].append(
        {"name": "INDIRECT", "entry": "1000:0080", "size": 2,
         "num_instructions": 1})
    functions["num_functions"] += 1
    functions_path.write_text(json.dumps(functions))

    row = frontier_census.classify(root, "demo", "INDIRECT")
    assert row["category"] == "unbounded-or-external-branch"
    causes = row["detail"]["causes"]
    assert "unresolvable-target" in causes or "loop" in causes


def test_render_progress_bar_shape_and_counts(tmp_path):
    root = _target(tmp_path)
    result = frontier_census.census(root, "demo")
    text = frontier_census.render_progress(result, width=20)
    lines = text.splitlines()
    assert lines[0] == "demo recovery progress: 1/7 routines verified (14.3%)"
    bar = lines[1]
    assert bar.startswith("[")
    inner = bar[1 : bar.index("]")]
    assert len(inner) == 20
    assert set(inner) <= {"#", "+", "-"}
    # 1 verified, 1 recoverable, 5 blocked: every segment must appear.
    assert "#" in inner and "+" in inner and "-" in inner
    assert bar.endswith("] 14.3%")
    # Legend carries the exact counts.
    assert "verified" in text and "1/7" in text


def test_render_progress_breakdown_order_and_exclusions(tmp_path):
    root = _target(tmp_path)
    result = frontier_census.census(root, "demo")
    text = frontier_census.render_progress(result)
    assert "remaining blockers" in text
    blocker_section = text.split("remaining blockers", 1)[1]
    # The fixture-supported category is not a blocker.
    assert "fixture-supported" not in blocker_section
    for category in (
        "call",
        "device",
        "multi-return",
        "no-return",
        "unbounded-or-external-branch",
    ):
        assert category in blocker_section
    # All demo blockers tie at count 1: order must fall back to name asc.
    listed = [
        line.strip().split()[0]
        for line in blocker_section.splitlines()
        if line.startswith("    ")
    ]
    assert listed == sorted(listed)


def test_render_progress_edges_and_summary_input(tmp_path):
    # Empty inventory degrades to a message, not a crash or a zero bar.
    empty = frontier_census.render_progress({"target": "empty", "total": 0})
    assert empty == "empty recovery progress: no routines in inventory"
    # Width is clamped to a minimum of 10 cells.
    narrow = frontier_census.render_progress(
        {
            "target": "t",
            "total": 4,
            "verified": 1,
            "fixture_supported_unverified": 1,
            "unsupported": 2,
        },
        width=1,
    )
    bar_line = narrow.splitlines()[1]
    assert len(bar_line[1 : bar_line.index("]")]) == 10
    # Works on --summary output (no "rows" key): summary fields only.
    root = _target(tmp_path)
    result = frontier_census.census(root, "demo")
    summary = {key: value for key, value in result.items() if key != "rows"}
    assert "1/7" in frontier_census.render_progress(summary)


def test_allocate_segments_sums_to_width():
    # Largest-remainder allocation: exact sum, proportional order.
    assert frontier_census._allocate_segments([1, 1, 5], 20) == [3, 3, 14]
    assert sum(frontier_census._allocate_segments([2, 3, 5], 40)) == 40
    assert frontier_census._allocate_segments([0, 0, 0], 40) == [0, 0, 0]
    assert frontier_census._allocate_segments([1], 7) == [7]