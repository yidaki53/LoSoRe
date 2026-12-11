"""Raw-binary ingestion and content-addressed evidence bundle construction."""

from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import re
import shutil
from typing import Any

from engine import backend_registry, binary_profile, fixture_candidates
from tools import asmcfg

SCHEMA_VERSION = 1
ARTIFACT_DIRS = ("asm", "decomp", "bytes", "cfg", "debug", "logs")
ARTIFACT_FILES = (
    "functions.json",
    "callgraph.json",
    "xrefs.json",
    "strings.json",
    "imports.json",
    "exports.json",
    "relocations.json",
    "symbols.json",
    "coverage.json",
    "oracle_candidates.json",
    "extractors.json",
)


def _write_json(path: pathlib.Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def _read_json(path: pathlib.Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(errors="replace"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _prepare_bundle(bundle: pathlib.Path) -> None:
    bundle.mkdir(parents=True, exist_ok=True)
    for name in (*ARTIFACT_DIRS, *ARTIFACT_FILES, "profile.json", "manifest.json"):
        path = bundle / name
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists() or path.is_symlink():
            path.unlink()


def _copy_artifacts(bundle: pathlib.Path, target_root: pathlib.Path) -> None:
    for name in ("asm", "decomp"):
        source = target_root / name
        if not source.is_dir():
            continue
        shutil.copytree(source, bundle / name)


def _functions_metadata(
    bundle: pathlib.Path,
    target_root: pathlib.Path,
    binary: pathlib.Path,
    profile: dict[str, Any],
) -> dict[str, Any]:
    source = _read_json(bundle / "functions.json") or _read_json(target_root / "functions.json")
    data = {
        "program": binary.name,
        "executable_path": str(binary.resolve()),
        "language": profile["language"]["value"],
        "compiler": profile["compiler"]["value"],
        "functions": [],
        "num_functions": 0,
        "image_base": "0x0",
        "bundle": {
            "binary_sha256": profile["binary"]["sha256"],
            "format": profile["format"],
            "platform": profile["platform"],
            "isa": profile["isa"],
        },
    }
    if source is not None:
        data.update({key: value for key, value in source.items() if key not in ("bundle", "functions")})
        data["functions"] = source.get("functions", [])
        data["num_functions"] = len(data["functions"])
        data["executable_path"] = str(binary.resolve())
        data["bundle"] = {
            "binary_sha256": profile["binary"]["sha256"],
            "format": profile["format"],
            "platform": profile["platform"],
            "isa": profile["isa"],
        }
    _write_json(bundle / "functions.json", data)
    return data


def _scan_strings(binary: pathlib.Path) -> dict[str, Any]:
    blob = binary.read_bytes()
    entries = []
    for match in re.finditer(rb"[\x20-\x7e]{4,}", blob):
        value = match.group().decode("ascii")
        entries.append({
            "offset": f"0x{match.start():x}",
            "value": value[:512],
            "sha256": hashlib.sha256(match.group()).hexdigest(),
        })
    return {
        "status": "ready" if entries else "absent",
        "method": "ascii-run-scan",
        "entries": entries,
    }


def _derive_cfg_and_graphs(bundle: pathlib.Path, functions: dict[str, Any]) -> dict[str, Any]:
    entries = [item for item in functions.get("functions", []) if isinstance(item, dict)]
    names = {str(item.get("name")) for item in entries if item.get("name")}
    addresses = {
        str(item.get("entry")): str(item.get("name"))
        for item in entries
        if item.get("entry") and item.get("name")
    }
    cfg_dir = bundle / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    callgraph: dict[str, list[str]] = {name: [] for name in names}
    callers: dict[str, list[str]] = {name: [] for name in names}
    xrefs: dict[str, list[dict[str, str]]] = {name: [] for name in names}
    coverage: dict[str, Any] = {}
    for item in entries:
        name = str(item.get("name", ""))
        if not name:
            continue
        asm_path = bundle / "asm" / f"{name}.s"
        parsed = asmcfg.parse_ghidra_asm(asm_path.read_text(errors="replace")) if asm_path.is_file() else {
            "addrs": [], "segments": [], "insts": [], "raw": []
        }
        blocks = asmcfg.build_blocks(parsed["addrs"], parsed["insts"], parsed["segments"])
        stats = asmcfg.cfg_stats(blocks)
        _write_json(cfg_dir / f"{name}.json", {
            "routine": name,
            "entry": item.get("entry"),
            "stats": stats,
            "block_of": blocks["block_of"],
            "leaders": blocks["leaders"],
            "successors": [sorted(edge) for edge in blocks["succ"]],
            "predecessors": [sorted(edge) for edge in blocks["pred"]],
        })
        for address, instruction in zip(parsed["addrs"], parsed["insts"]):
            token = f"0x{address:x}"
            if token in addresses:
                xrefs.setdefault(name, []).append({"address": token, "instruction": instruction, "kind": "address"})
            for called in names:
                if re.search(rf"\b{re.escape(called)}\b", instruction, re.I):
                    if called not in callgraph[name]:
                        callgraph[name].append(called)
                    if name not in callers.setdefault(called, []):
                        callers[called].append(name)
        coverage[name] = {
            "asm": asm_path.is_file(),
            "decomp": (bundle / "decomp" / f"{name}.c").is_file(),
            "instructions": len(parsed["insts"]),
            "size_bytes": item.get("size"),
        }
    _write_json(bundle / "callgraph.json", {
        "status": "ready",
        "callees": callgraph,
        "callers": callers,
    })
    _write_json(bundle / "xrefs.json", {"status": "ready", "references": xrefs})
    _write_json(bundle / "coverage.json", {
        "status": "ready",
        "routines": coverage,
        "assembly_files": len(list((bundle / "asm").glob("*.s"))),
        "decompiler_files": len(list((bundle / "decomp").glob("*.c"))),
    })
    return {"routines": len(entries), "cfg_files": len(list(cfg_dir.glob("*.json")))}


def _derive_oracle_candidates(root: pathlib.Path, target: str, bundle: pathlib.Path) -> None:
    providers = fixture_candidates.discover(root, target)
    routines: dict[str, Any] = {}
    for provider in providers:
        for routine in provider["routines"]:
            entry = routines.setdefault(routine, {
                "status": "candidate_unverified",
                "canonical": False,
                "providers": [],
            })
            entry["providers"].append({
                "id": provider["id"],
                "adapter": provider["adapter"],
                "source": provider["source"],
            })
    _write_json(bundle / "oracle_candidates.json", {
        "status": "ready" if routines else "absent",
        "routines": routines,
    })


def _artifact_manifest(bundle: pathlib.Path) -> dict[str, Any]:
    artifacts: list[dict[str, Any]] = []
    for path in sorted(bundle.rglob("*")):
        if path.name.endswith(".tmp") or path.name == "manifest.json":
            continue
        relative = path.relative_to(bundle).as_posix()
        if path.is_dir():
            artifacts.append({"path": relative, "kind": "directory"})
        elif path.is_file():
            artifacts.append({
                "path": relative,
                "kind": "file",
                "size_bytes": path.stat().st_size,
                "sha256": _sha256_file(path),
            })
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.datetime.now(datetime.UTC).isoformat(),
        "artifacts": artifacts,
    }


def build_bundle(
    binary: pathlib.Path | str,
    target: str | None = None,
    workspace: pathlib.Path | str | None = None,
    processor: str | None = None,
    timeout: int = 1800,
    run_decompiler: bool = True,
) -> dict[str, Any]:
    workspace = pathlib.Path(workspace) if workspace is not None else pathlib.Path.cwd()
    binary_path = pathlib.Path(binary).resolve()
    if not binary_path.is_file():
        raise FileNotFoundError(f"binary not found: {binary_path}")
    slug = target or re.sub(r"[^A-Za-z0-9_-]+", "_", binary_path.stem).strip("_") or "target"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", slug):
        raise ValueError(f"invalid target slug: {slug}")
    profile = binary_profile.detect(binary_path)
    digest = profile["binary"]["sha256"]
    target_root = workspace / "targets" / slug
    bundle = target_root / "bundles" / digest
    target_root.mkdir(parents=True, exist_ok=True)
    _prepare_bundle(bundle)

    backend_plan = backend_registry.plan(profile, workspace)
    decompiler: dict[str, Any] = {"status": "skipped", "reason": "disabled"}
    if run_decompiler:
        if backend_plan["sufficient"]:
            from engine import ingest

            result = ingest.ingest(
                slug,
                processor=processor,
                timeout=timeout,
                binary_path=binary_path,
                root=workspace,
            )
            decompiler = {"status": "ready" if result == 0 else "failed", "return_code": result}
        else:
            decompiler = {
                "status": "blocked",
                "reason": "required decompiler dependencies are missing",
                "missing_required_dependencies": backend_plan["missing_required_dependencies"],
            }

    _copy_artifacts(bundle, target_root)
    functions = _functions_metadata(bundle, target_root, binary_path, profile)
    _write_json(bundle / "profile.json", profile)
    _write_json(bundle / "binary.json", profile["binary"])
    _write_json(bundle / "strings.json", _scan_strings(binary_path))
    _write_json(bundle / "relocations.json", profile["relocations"])
    derived = _derive_cfg_and_graphs(bundle, functions)
    exports = [
        {"name": item.get("name"), "entry": item.get("entry")}
        for item in functions.get("functions", [])
        if isinstance(item, dict) and item.get("name")
    ]
    _write_json(bundle / "exports.json", {"status": "ready", "entries": exports})
    _write_json(bundle / "imports.json", {"status": "absent", "entries": []})
    symbols = [
        {"name": item.get("name"), "entry": item.get("entry"), "origin": "decompiler-metadata"}
        for item in functions.get("functions", [])
        if isinstance(item, dict) and item.get("name")
    ]
    _write_json(bundle / "symbols.json", {"status": "derived", "entries": symbols})
    _write_json(bundle / "debug.json", {"status": "absent", "entries": []})
    (bundle / "bytes").mkdir(parents=True, exist_ok=True)
    (bundle / "bytes" / "binary.json").write_text(json.dumps({
        "path": str(binary_path),
        "sha256": digest,
        "size_bytes": profile["binary"]["size_bytes"],
        "copied": False,
    }, indent=2, sort_keys=True) + "\n")
    _derive_oracle_candidates(workspace, slug, bundle)

    extractors = [
        {"id": "binary-profile", "status": "ready", "artifacts": ["profile.json", "binary.json"]},
        {"id": "ghidra", **decompiler, "artifacts": ["asm", "decomp", "functions.json"]},
        {"id": "cfg", "status": "ready", "artifacts": ["cfg", "callgraph.json", "xrefs.json"]},
        {"id": "strings", "status": "ready", "artifacts": ["strings.json"]},
        {"id": "relocations", "status": profile["relocations"]["status"], "artifacts": ["relocations.json"]},
        {"id": "fixture-candidates", "status": "ready", "artifacts": ["oracle_candidates.json"]},
    ]
    _write_json(bundle / "extractors.json", {
        "schema_version": SCHEMA_VERSION,
        "backends": backend_plan,
        "extractors": extractors,
    })
    status = "blocked"
    if functions.get("functions"):
        status = "ready" if decompiler.get("status") == "ready" else "partial"
    manifest = _artifact_manifest(bundle)
    manifest.update({
        "target": slug,
        "binary_sha256": digest,
        "status": status,
        "profile": profile,
        "backend_plan": backend_plan,
        "decompiler": decompiler,
        "derived": derived,
    })
    _write_json(bundle / "manifest.json", manifest)

    config = target_root / "config"
    config.mkdir(parents=True, exist_ok=True)
    _write_json(config / "profile.json", profile)
    (config / "toolchain.yaml").write_text(binary_profile.toolchain_yaml(profile))
    if functions.get("functions"):
        _write_json(target_root / "functions.json", functions)
    _write_json(target_root / "bundle.json", {
        "schema_version": SCHEMA_VERSION,
        "target": slug,
        "active_bundle": f"bundles/{digest}",
        "binary_sha256": digest,
        "status": status,
        "manifest_sha256": _sha256_file(bundle / "manifest.json"),
    })
    return {
        "status": status,
        "target": slug,
        "bundle": str(bundle.relative_to(workspace)),
        "binary_sha256": digest,
        "functions": len(functions.get("functions", [])),
        "decompiler": decompiler,
        "missing_required_dependencies": backend_plan["missing_required_dependencies"],
    }
