"""Evidence-derived routine semantics for target-agnostic recovery."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))

import routine_contract  # noqa: E402

SCHEMA_VERSION = 1
_IDENTIFIER = re.compile(r"[^A-Za-z0-9_]+")


def _read_json(path: pathlib.Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(errors="replace"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _write_json(path: pathlib.Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def _normalized_name(entry: str | None, fallback: str) -> str:
    raw = entry or fallback
    cleaned = _IDENTIFIER.sub("_", raw).strip("_").lower()
    return f"rt_{cleaned}" if cleaned else "rt_unnamed"


def _operations(instructions: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for instruction in instructions:
        mnemonic = instruction.split(maxsplit=1)[0].upper() if instruction.strip() else ""
        if mnemonic:
            counts[mnemonic] = counts.get(mnemonic, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def _role(operations: dict[str, int], calls: list[str], strings: list[str]) -> str:
    if any(name.startswith("INT") or name in ("IN", "OUT") for name in operations):
        return "external_service"
    if calls:
        return "coordinator"
    if strings:
        return "data_or_text"
    if any(name.startswith("MOV") for name in operations):
        return "transfer"
    if any(name.startswith("J") or name in ("CALL", "RET", "RETF") for name in operations):
        return "control"
    return "unknown"


def infer_bundle(
    bundle: pathlib.Path,
    target: str,
    workspace: pathlib.Path | None = None,
) -> dict[str, Any]:
    bundle = pathlib.Path(bundle)
    workspace = pathlib.Path(workspace) if workspace is not None else bundle.parents[2]
    target_root = workspace / "targets" / target
    functions = _read_json(bundle / "functions.json") or {}
    callgraph_data = _read_json(bundle / "callgraph.json") or {}
    strings_data = _read_json(bundle / "strings.json") or {}
    xrefs_data = _read_json(bundle / "xrefs.json") or {}
    callees = callgraph_data.get("callees", {})
    xrefs = xrefs_data.get("references", {})
    language = (functions.get("language") or "unknown").lower()
    records: list[dict[str, Any]] = []
    for item in functions.get("functions", []):
        if not isinstance(item, dict) or not item.get("name"):
            continue
        routine = str(item["name"])
        entry = item.get("entry") if isinstance(item.get("entry"), str) else None
        asm_path = bundle / "asm" / f"{routine}.s"
        asm_text = asm_path.read_text(errors="replace") if asm_path.is_file() else ""
        instructions = [
            line.strip().split(maxsplit=1)[1].upper()
            if len(line.strip().split(maxsplit=1)) == 2 else line.strip().upper()
            for line in asm_text.splitlines()
            if line.strip() and not line.startswith(";")
        ]
        operations = _operations(instructions)
        calls = [name for name in callees.get(routine, []) if isinstance(name, str)]
        routine_xrefs = [ref for ref in xrefs.get(routine, []) if isinstance(ref, dict)]
        string_refs = sorted({
            str(ref.get("instruction"))
            for ref in routine_xrefs
            if isinstance(ref.get("instruction"), str)
        })[:16]
        declaration = routine_contract.oracle_declaration(target_root, routine)
        evidence = [path for path in (
            f"functions.json#{routine}",
            f"asm/{routine}.s" if asm_path.is_file() else None,
            f"decomp/{routine}.c" if (bundle / "decomp" / f"{routine}.c").is_file() else None,
            "callgraph.json",
            "strings.json",
        ) if path]
        confidence = 0.2
        confidence += 0.3 if instructions else 0.0
        confidence += 0.2 if (bundle / "decomp" / f"{routine}.c").is_file() else 0.0
        confidence += 0.1 if calls or routine_xrefs else 0.0
        confidence += 0.2 if declaration else 0.0
        records.append({
            "routine": routine,
            "entry": entry,
            "normalized_name": _normalized_name(entry, routine),
            "name_origin": "normalized-behavioral",
            "declaration": declaration,
            "role": _role(operations, calls, string_refs),
            "behavior": {
                "operations": operations,
                "calls": calls,
                "instruction_count": len(instructions),
                "size_bytes": item.get("size"),
                "string_xrefs": string_refs,
            },
            "confidence": round(min(confidence, 1.0), 3),
            "evidence": evidence,
        })
    result = {
        "schema_version": SCHEMA_VERSION,
        "target": target,
        "bundle": str(bundle),
        "language": language,
        "claim_status": "hypothesis",
        "canonical": False,
        "records": records,
    }
    _write_json(bundle / "semantic_inference.json", result)
    _write_json(target_root / "semantic_inference.json", result)
    return result


def rank_candidates(result: dict[str, Any]) -> list[dict[str, Any]]:
    ranked = []
    for record in result.get("records", []):
        if not isinstance(record, dict):
            continue
        ranked.append({
            "routine": record.get("routine"),
            "normalized_name": record.get("normalized_name"),
            "role": record.get("role"),
            "confidence": float(record.get("confidence", 0.0)),
            "canonical": False,
            "promotion_eligible": False,
        })
    return sorted(ranked, key=lambda item: (-item["confidence"], str(item["routine"])))


def infer_for_target(
    root: pathlib.Path,
    target: str,
    routine: str | None = None,
) -> dict[str, Any]:
    root = pathlib.Path(root)
    pointer_path = root / "targets" / target / "bundle.json"
    pointer = _read_json(pointer_path)
    if pointer is None:
        raise FileNotFoundError(f"no active bundle for target: {target}")
    active = pointer.get("active_bundle")
    if not isinstance(active, str) or not active:
        raise ValueError(f"active bundle missing from {pointer_path}")
    bundle = root / "targets" / target / active
    result = infer_bundle(bundle, target, workspace=root)
    if routine is not None:
        records = [
            item for item in result.get("records", [])
            if isinstance(item, dict) and item.get("routine") == routine
        ]
        if not records:
            raise ValueError(f"routine missing from semantic inference: {routine}")
        result["records"] = records
    return result
