"""Fixture-support census over a target's routine inventory.

Classifies every inventory routine as verified, fixture-supported, or
unsupported, with the exact blocker category taken from the
``engine.routine_contract.derived_declaration`` rejection order so the
census agrees with ``engine.oracle_gate.routine_trace_supported`` by
construction. Analysis only: this module never promotes source, never
orchestrates recovery (``engine/recovery_loop.py`` remains the single
recovery loop) and never writes the knowledge store.

Category vocabulary (stable; ``tools/run_frontier_census.py`` prints them):

- ``verified``: on the oracle-backed ledger.
- ``fixture-supported``: a routine-trace fixture exists (checked contract,
  bundle, panel, derived declaration or verified-callee composition).
- ``no-asm-file`` / ``no-instructions``: nothing to derive from.
- ``unbounded-or-external-branch``: ``bounded_branch_paths`` yields no
  bounded path. Detail carries the structural ``causes`` (``loop`` =
  backward branch, ``unresolvable-target``, ``jmpf-internal``,
  ``no-reachable-return``) plus a ``transfer_class`` for the external
  transfers (``none``, ``unverified-callee``, ``partial-verified-callee``,
  ``external-exit``) used for callee-first planning.
- ``call`` / ``device`` / ``unsafe-absolute-memory`` (+ ``+``-joined
  combinations): instruction-level blockers.
- ``rep-limit``: a REP count above ``DERIVED_REP_LIMIT``.
- ``no-return`` / ``multi-return`` / ``cleanup-invalid``: return shape.
"""

from __future__ import annotations

import json
import pathlib
import re
from collections import Counter
from typing import Any

from engine import fixture_candidates, matrix, routine_contract
from tools import asmcfg

_SCHEMA_VERSION = 1

_ENTRY_RE = re.compile(r"(?:0x)?([0-9a-f]{1,4}):(?:0x)?([0-9a-f]{1,4})", re.I)


def _linear(entry: str | None) -> int | None:
    match = _ENTRY_RE.fullmatch(entry or "")
    if match is None:
        return None
    return (int(match.group(1), 16) << 4) + int(match.group(2), 16)


def verified_set(root: pathlib.Path, target: str) -> set[str]:
    """Names on the oracle-backed ledger for ``target``."""
    store = pathlib.Path(root) / "knowledge" / "knowledge.json"
    if not store.is_file():
        return set()
    data = json.loads(store.read_text(errors="replace"))
    names: set[str] = set()
    verified_raw = (
        data.get("targets", {}).get(target, {}).get("verified", {})
    )
    if isinstance(verified_raw, dict):
        for group in verified_raw.values():
            if isinstance(group, list):
                names.update(group)
    elif isinstance(verified_raw, list):
        names.update(verified_raw)
    return names


class _Cache:
    """Per-census caches so classification stays O(routines) in parsing."""

    def __init__(self, root: pathlib.Path, target: str) -> None:
        self.root = pathlib.Path(root)
        self.target = target
        self.verified = verified_set(self.root, target)
        self.inventory = matrix.load_inventory(target, self.root)
        self.index: dict[int, list[str]] = {}
        for item in self.inventory.get("functions", []):
            address = _linear(item.get("entry"))
            if address is not None:
                self.index.setdefault(address, []).append(item["name"])
        self._parsed: dict[str, dict | None] = {}
        self._callees: dict[str, list[str]] | None = None
        self._composable: dict[str, bool] = {}

    def parsed(self, routine: str) -> dict | None:
        if routine not in self._parsed:
            path = self.root / "targets" / self.target / "asm" / f"{routine}.s"
            self._parsed[routine] = (
                asmcfg.parse_ghidra_asm(path.read_text(errors="replace"))
                if path.is_file() else None
            )
        return self._parsed[routine]

    def callees(self, routine: str) -> list[str]:
        if self._callees is None:
            self._callees = matrix.callee_map(
                self.target, self.inventory, self.root
            )
        return self._callees.get(routine, [])

    def composable(self, routine: str) -> bool:
        if routine not in self._composable:
            try:
                from engine import composed_trace

                self._composable[routine] = (
                    composed_trace.compose(self.root, self.target, routine)
                    is not None
                )
            except Exception:
                self._composable[routine] = False
        return self._composable[routine]


def _external_transfers(parsed: dict) -> list[tuple[str, int]]:
    """(instruction, linear target) for calls/branches leaving the routine."""
    addresses = parsed["addrs"]
    own = set(addresses)
    transfers: list[tuple[str, int]] = []
    for index, instruction in enumerate(parsed["insts"]):
        if not (asmcfg.is_call(instruction) or asmcfg.is_branch(instruction)):
            continue
        address = addresses[index]
        if address not in own:
            continue
        target_address = asmcfg.resolve_branch_target(
            instruction, parsed["segments"][index]
        )
        if target_address is not None and target_address not in own:
            transfers.append((instruction.strip(), target_address))
    return transfers


def _branch_failure_causes(parsed: dict) -> list[str]:
    """Why ``bounded_branch_paths`` rejects the routine (structural causes).

    Mirrors the rejection rules of ``asmcfg.bounded_branch_paths``:
    backward branches (loops), unresolvable transfer targets, JMPF with an
    internal target, and CFGs with no path reaching a RET/external edge.
    """
    insts = parsed["insts"]
    addrs = parsed["addrs"]
    index = {address: offset for offset, address in enumerate(addrs)}
    causes: list[str] = []
    for offset, instruction in enumerate(insts):
        if not asmcfg.is_branch(instruction):
            continue
        target = asmcfg.resolve_branch_target(
            instruction, parsed["segments"][offset]
        )
        if target is None:
            causes.append("unresolvable-target")
            continue
        if re.match(r"^JMPF\b", instruction, re.I):
            if target in index:
                causes.append("jmpf-internal")
            continue
        if target not in index:
            continue  # external edge: terminal under allow_external=True
        if index[target] <= offset:
            causes.append("loop")
    if not causes:
        # External edges are terminal, so a failure with no structural cause
        # means no walk reaches a RET or external edge.
        causes.append("no-reachable-return")
    # Stable order, deduplicated.
    seen: list[str] = []
    for cause in causes:
        if cause not in seen:
            seen.append(cause)
    return seen


def _branch_detail(cache: _Cache, parsed: dict) -> dict[str, Any]:
    causes = _branch_failure_causes(parsed)
    transfers = _external_transfers(parsed)
    target_rows: list[dict[str, Any]] = []
    all_inventory = True
    any_verified = False
    for instruction, address in transfers:
        names = cache.index.get(address, [])
        resolved = names[0] if names else None
        if resolved is None:
            all_inventory = False
        if resolved is not None and resolved in cache.verified:
            any_verified = True
        target_rows.append({
            "instruction": instruction,
            "target": f"{address:#06x}",
            "routine": resolved,
            "verified": bool(resolved and resolved in cache.verified),
        })
    if not transfers:
        transfer_class = "none"
    elif not all_inventory:
        transfer_class = "external-exit"
    elif not any_verified:
        transfer_class = "unverified-callee"
    else:
        transfer_class = "partial-verified-callee"
    return {
        "causes": causes,
        "transfer_class": transfer_class,
        "targets": target_rows,
    }


def classify(
    root: pathlib.Path,
    target: str,
    routine: str,
    cache: _Cache | None = None,
) -> dict[str, Any]:
    """Classify one routine; agrees with ``routine_trace_supported``."""
    cache = cache or _Cache(pathlib.Path(root), target)
    row: dict[str, Any] = {
        "routine": routine,
        "verified": routine in cache.verified,
    }
    supported = fixture_candidates.supported(cache.root, target, routine)
    composable = cache.composable(routine)
    row["supported"] = supported
    row["composable"] = composable
    if supported:
        row["category"] = "fixture-supported"
        return row

    parsed = cache.parsed(routine)
    if parsed is None:
        row["category"] = "no-asm-file"
        return row
    instructions = parsed["insts"]
    if not instructions:
        row["category"] = "no-instructions"
        return row
    if not asmcfg.bounded_branch_paths(parsed, allow_external=True):
        row["category"] = "unbounded-or-external-branch"
        row["detail"] = _branch_detail(cache, parsed)
        return row
    has_call = any(asmcfg.is_call(item) for item in instructions)
    has_device = any(
        routine_contract._DERIVED_DEVICE.match(item) for item in instructions
    )
    has_unsafe_absolute = routine_contract.unsafe_absolute_memory(
        instructions,
        allow_data_segment=routine_contract.absolute_memory_mode(instructions),
    )
    if has_call or has_device or has_unsafe_absolute:
        parts = []
        if has_call:
            parts.append("call")
        if has_device:
            parts.append("device")
        if has_unsafe_absolute:
            parts.append("unsafe-absolute-memory")
        row["category"] = "+".join(parts)
        if has_call:
            row["callees"] = [
                {"routine": name, "verified": name in cache.verified}
                for name in cache.callees(routine)
            ]
        return row
    for instruction in instructions:
        match = routine_contract._DERIVED_REP_COUNT.fullmatch(instruction.strip())
        if (
            match is not None
            and int(match.group(1), 16) > routine_contract.DERIVED_REP_LIMIT
        ):
            row["category"] = "rep-limit"
            return row
    returns = [
        match
        for match in (
            routine_contract._DERIVED_RETURN.fullmatch(item)
            for item in instructions
        )
        if match is not None
    ]
    if len(returns) != 1:
        row["category"] = "multi-return" if len(returns) > 1 else "no-return"
        return row
    cleanup_text = returns[0].group(2)
    cleanup = int(cleanup_text, 16) if cleanup_text else 0
    if cleanup % 2 or cleanup > 16:
        row["category"] = "cleanup-invalid"
        return row
    # The derived declaration would succeed but no fixture provider claims
    # the routine. fixture_candidates.supported falls through to
    # _declared_for, so this should not happen; recorded explicitly so a
    # drift between the two code paths never goes unnoticed.
    row["category"] = "declaration-ok-but-unsupported"
    return row


def census(root: pathlib.Path, target: str) -> dict[str, Any]:
    """Full inventory census with category counts and hot-target rankings."""
    root = pathlib.Path(root)
    cache = _Cache(root, target)
    inventory = cache.inventory
    rows = [
        classify(root, target, item["name"], cache=cache)
        for item in inventory.get("functions", [])
    ]

    categories: Counter[str] = Counter()
    causes: Counter[str] = Counter()
    transfer_classes: Counter[str] = Counter()
    hot_targets: Counter[str] = Counter()
    hot_callees: Counter[str] = Counter()
    for row in rows:
        categories[row["category"]] += 1
        detail = row.get("detail")
        if isinstance(detail, dict):
            for cause in detail.get("causes", []):
                causes[cause] += 1
            transfer_classes[detail.get("transfer_class", "?")] += 1
            for target_row in detail.get("targets", []):
                if target_row.get("routine") and not target_row.get("verified"):
                    hot_targets[target_row["routine"]] += 1
        for callee in row.get("callees", []):
            if not callee["verified"]:
                hot_callees[callee["routine"]] += 1

    supported_verified = sum(
        1 for row in rows if row["verified"] and row["supported"]
    )
    supported_unverified = sum(
        1 for row in rows if not row["verified"] and row["supported"]
    )
    return {
        "schema_version": _SCHEMA_VERSION,
        "target": target,
        "total": len(rows),
        "verified": len(cache.verified),
        "fixture_supported": supported_verified + supported_unverified,
        "fixture_supported_verified": supported_verified,
        "fixture_supported_unverified": supported_unverified,
        "unsupported": sum(
            1 for row in rows if not row["supported"] and not row["verified"]
        ),
        "categories": dict(categories),
        "branch_causes": dict(causes),
        "branch_transfer_classes": dict(transfer_classes),
        "hot_unverified_branch_targets": dict(hot_targets.most_common(20)),
        "hot_unverified_callees": dict(hot_callees.most_common(20)),
        "composable_unverified": sorted(
            row["routine"] for row in rows
            if row["composable"] and not row["verified"]
        ),
        "rows": rows,
    }


def _percent(part: int, total: int) -> float:
    """Percentage of ``part`` within ``total``, one decimal place."""
    return round(100.0 * part / total, 1) if total > 0 else 0.0


def _allocate_segments(counts: list[int], width: int) -> list[int]:
    """Split ``width`` cells proportionally across ``counts``.

    Largest-remainder allocation; the returned cells always sum to exactly
    ``width`` (or all-zero when the counts are empty).
    """
    total = sum(counts)
    if total <= 0:
        return [0] * len(counts)
    exact = [width * count / total for count in counts]
    cells = [int(value) for value in exact]
    remainder = width - sum(cells)
    order = sorted(
        range(len(counts)),
        key=lambda i: (-(exact[i] - cells[i]), -counts[i], i),
    )
    for index in order[:remainder]:
        cells[index] += 1
    return cells


def render_progress(census: dict[str, Any], width: int = 40) -> str:
    """Render a human-readable progress bar from a census result.

    Presentation only: consumes the ``census()`` summary fields (never
    ``rows``), so it works on ``--summary`` output too. The bar has three
    segments: ``#`` verified (oracle-backed), ``+`` fixture-supported but
    unverified (recoverable now) and ``-`` unsupported (blocked). Exact
    counts with percentages follow, then the blocker-category breakdown
    of what is left. Pure function; deterministic for the same input.
    """
    target = str(census.get("target", "?"))
    total = int(census.get("total", 0))
    if total <= 0:
        return f"{target} recovery progress: no routines in inventory"
    width = max(10, min(int(width), 200))
    verified = int(census.get("verified", 0))
    recoverable = int(census.get("fixture_supported_unverified", 0))
    blocked = int(census.get("unsupported", 0))
    verified_pct = _percent(verified, total)
    cells = _allocate_segments([verified, recoverable, blocked], width)
    bar = "".join(char * count for char, count in zip(("#", "+", "-"), cells))

    def legend(label: str, count: int, note: str) -> str:
        return (
            f"  {label:<18}{count:>6}  {_percent(count, total):>5.1f}%"
            f"   {note}"
        )

    lines = [
        f"{target} recovery progress: {verified}/{total} routines verified"
        f" ({verified_pct}%)",
        f"[{bar}] {verified_pct}%",
        "",
        legend("verified", verified, "oracle-backed (recovered)"),
        legend(
            "fixture-supported",
            recoverable,
            "working fixture (recoverable now)",
        ),
        legend("unsupported", blocked, "blocked (breakdown below)"),
    ]
    blockers = {
        name: int(count)
        for name, count in census.get("categories", {}).items()
        if name != "fixture-supported"
    }
    if blockers:
        lines.append("")
        lines.append(
            "  remaining blockers (unsupported routines, by category):"
        )
        for name, count in sorted(
            blockers.items(), key=lambda kv: (-kv[1], kv[0])
        ):
            lines.append(f"    {name:<34}{count:>6}")
    return "\n".join(lines)