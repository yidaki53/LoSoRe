"""Install marked-unverified candidates generated from target evidence."""

from __future__ import annotations

import hashlib
import json
import pathlib
from typing import Any

SCHEMA_VERSION = 1
EXTENSIONS = {
    "pascal": ".inc",
    "c": ".c",
    "cpp": ".cpp",
    "rust": ".rs",
    "go": ".go",
    "unknown": ".txt",
}


def _write_text(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text)
    temporary.replace(path)


def _write_json(path: pathlib.Path, value: Any) -> None:
    _write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _pascal_skeleton(record: dict[str, Any]) -> str:
    name = str(record.get("normalized_name") or "rt_unnamed")
    declaration = record.get("declaration")
    if isinstance(declaration, str) and declaration.strip():
        signature = declaration.strip()
    else:
        signature = f"procedure {name};"
    return f"{signature}\nbegin\nend;\n"


def _c_skeleton(record: dict[str, Any]) -> str:
    name = str(record.get("normalized_name") or "rt_unnamed")
    return f"void {name}(void) {{\n}}\n"


def candidate_source(record: dict[str, Any], language: str) -> str:
    if language == "pascal":
        return _pascal_skeleton(record)
    if language in ("c", "cpp"):
        return _c_skeleton(record)
    name = str(record.get("normalized_name") or "rt_unnamed")
    return f"{name}\n"


def install_candidates(
    target_root: pathlib.Path,
    inference: dict[str, Any],
) -> dict[str, Any]:
    target_root = pathlib.Path(target_root)
    language = str(inference.get("language") or "unknown").lower()
    extension = EXTENSIONS.get(language, ".txt")
    candidates_root = target_root / "candidates"
    index_path = candidates_root / "index.json"
    index: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "target": target_root.name,
        "canonical": False,
        "candidates": {},
    }
    installed: list[str] = []
    for record in inference.get("records", []):
        if not isinstance(record, dict) or not record.get("routine"):
            continue
        routine = str(record["routine"])
        source = candidate_source(record, language)
        source_sha256 = hashlib.sha256(source.encode()).hexdigest()
        candidate_dir = candidates_root / routine / source_sha256
        candidate_path = candidate_dir / f"candidate{extension}"
        sidecar_path = candidate_dir / "candidate.json"
        _write_text(candidate_path, source)
        _write_json(sidecar_path, {
            "schema_version": SCHEMA_VERSION,
            "routine": routine,
            "candidate_id": source_sha256,
            "status": "candidate_unverified",
            "canonical": False,
            "promotion_eligible": False,
            "language": language,
            "role": record.get("role"),
            "confidence": record.get("confidence", 0.0),
            "evidence": record.get("evidence", []),
            "name_origin": record.get("name_origin", "normalized-behavioral"),
            "oracle": {"status": "not_run", "verdict": None},
            "source_path": str(candidate_path),
            "source_sha256": source_sha256,
        })
        index["candidates"][routine] = {
            "status": "candidate_unverified",
            "canonical": False,
            "promotion_eligible": False,
            "candidate_id": source_sha256,
            "path": str(candidate_path),
            "sidecar": str(sidecar_path),
            "confidence": record.get("confidence", 0.0),
            "role": record.get("role"),
        }
        installed.append(routine)
    _write_json(index_path, index)
    return {
        "status": "installed",
        "canonical": False,
        "target": target_root.name,
        "installed": installed,
        "index": str(index_path),
    }
