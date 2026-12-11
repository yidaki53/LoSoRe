"""Analyzer selection for generated recovery bundles."""

from __future__ import annotations

import pathlib
import shutil
from typing import Any

SCHEMA_VERSION = 1
CAPABILITIES = (
    "functions",
    "assembly",
    "decompiler",
    "bytes",
    "cfg",
    "callgraph",
    "xrefs",
    "strings",
    "imports",
    "exports",
    "relocations",
    "symbols",
    "debug",
    "coverage",
    "oracle_candidates",
)


def probe_ghidra(workspace: pathlib.Path | None = None) -> dict[str, Any]:
    from engine import ingest

    workspace = pathlib.Path(workspace) if workspace is not None else pathlib.Path.cwd()
    ghidra = ingest.find_ghidra()
    analyze_headless = (
        str(pathlib.Path(ghidra) / "support" / "analyzeHeadless")
        if ghidra
        else shutil.which("analyzeHeadless")
    )
    java = shutil.which("java")
    ready = bool(analyze_headless and pathlib.Path(analyze_headless).is_file() and java)
    return {
        "id": "ghidra",
        "status": "ready" if ready else "missing",
        "required": True,
        "analyze_headless": analyze_headless,
        "java": java,
        "workspace": str(workspace.resolve()),
    }


def plan(profile: dict[str, Any], workspace: pathlib.Path | None = None) -> dict[str, Any]:
    workspace = pathlib.Path(workspace) if workspace is not None else pathlib.Path.cwd()
    ghidra = probe_ghidra(workspace)
    required_dependencies: list[str] = []
    selected: list[dict[str, Any]] = []
    fmt = profile.get("format")
    if fmt not in (None, "unknown"):
        if ghidra["status"] != "ready":
            required_dependencies.append("ghidra:analyzeHeadless+java")
        selected.append({
            "id": "ghidra",
            "status": ghidra["status"],
            "required": True,
            "reason": f"primary decompiler for {fmt}",
            "capabilities": list(CAPABILITIES),
            "probe": ghidra,
        })
    else:
        required_dependencies.append("binary-format-parser")
        selected.append({
            "id": "generic-format-parser",
            "status": "missing",
            "required": True,
            "reason": "binary format is unresolved",
            "capabilities": ["bytes", "strings"],
            "probe": {"id": "generic-format-parser", "status": "missing"},
        })
    if profile.get("isa") in (None, "unknown"):
        required_dependencies.append("isa-abi-analyzer")
    if profile.get("language", {}).get("value") == "unknown":
        required_dependencies.append("language-detector")
    unique = sorted(set(required_dependencies))
    missing = [name for name in unique if name.startswith("ghidra:") or name in {
        "binary-format-parser", "isa-abi-analyzer", "language-detector"
    }]
    return {
        "schema_version": SCHEMA_VERSION,
        "selected": selected,
        "capabilities": list(CAPABILITIES),
        "required_dependencies": unique,
        "missing_required_dependencies": missing,
        "sufficient": not missing,
    }


def sufficiency(bundle: pathlib.Path, backend_plan: dict[str, Any]) -> dict[str, Any]:
    bundle = pathlib.Path(bundle)
    absent = []
    for capability in CAPABILITIES:
        artifact = bundle / f"{capability}.json"
        directory = bundle / capability
        if artifact.is_file() or directory.is_dir():
            continue
        absent.append(capability)
    return {
        "status": "sufficient" if not absent else "partial",
        "absent": absent,
        "backend_status": backend_plan.get("sufficient", False),
    }
