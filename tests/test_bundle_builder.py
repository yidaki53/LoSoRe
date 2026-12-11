from __future__ import annotations

import json
import pathlib

from engine import backend_registry, binary_profile, bundle_builder


def synthetic_mz(path: pathlib.Path) -> pathlib.Path:
    blob = bytearray(b"MZ" + b"\x00" * 62)
    blob[0x0C:0x0E] = (1).to_bytes(2, "little")
    blob[0x18:0x1A] = (0x40).to_bytes(2, "little")
    blob += b"\x00\x00\x01\x00"
    blob += b"Turbo Pascal synthetic runtime evidence"
    path.write_bytes(blob)
    return path


def seed_target(root: pathlib.Path, target: str, routine: str = "FN_OLD") -> pathlib.Path:
    target_root = root / "targets" / target
    (target_root / "asm").mkdir(parents=True, exist_ok=True)
    (target_root / "decomp").mkdir(parents=True, exist_ok=True)
    (target_root / "asm" / f"{routine}.s").write_text(
        "1000:01a1  MOV AX,0x1\n1000:01a3  RET\n"
    )
    (target_root / "decomp" / f"{routine}.c").write_text(f"void {routine}(void) {{ }}\n")
    (target_root / "functions.json").write_text(json.dumps({
        "program": "SAMPLE.EXE",
        "executable_path": str(root / "sample.exe"),
        "language": "pascal",
        "compiler": "turbo-pascal-7",
        "image_base": "0x0",
        "num_functions": 1,
        "functions": [{
            "name": routine,
            "entry": "1000:01a1",
            "size": 2,
            "num_instructions": 2,
            "params": [],
            "calling_convention": "__cdecl16near",
            "decompiled": True,
        }],
    }, indent=2, sort_keys=True) + "\n")
    return target_root


def test_profile_detects_format_language_and_relocations(tmp_path):
    binary = synthetic_mz(tmp_path / "sample.exe")
    profile = binary_profile.detect(binary)
    assert profile["format"] == "mz"
    assert profile["platform"] == "dos"
    assert profile["isa"] == "x86"
    assert profile["language"]["value"] == "pascal"
    assert profile["compiler"]["value"] == "turbo-pascal"
    assert profile["relocations"]["entries"] == [{"offset": 0, "segment": 0x1}]
    assert profile["binary"]["sha256"] == binary_profile.sha256_path(binary)


def test_backend_plan_uses_ghidra_when_sufficient_and_reports_gaps(tmp_path, monkeypatch):
    profile = binary_profile.detect(synthetic_mz(tmp_path / "sample.exe"))
    monkeypatch.setattr(backend_registry, "probe_ghidra", lambda *_args: {
        "id": "ghidra", "status": "ready", "required": True,
    })
    sufficient = backend_registry.plan(profile, tmp_path)
    assert sufficient["sufficient"] is True
    assert sufficient["selected"][0]["id"] == "ghidra"

    unknown = dict(profile, format="unknown", isa="unknown")
    fallback = backend_registry.plan(unknown, tmp_path)
    assert fallback["sufficient"] is False
    assert "binary-format-parser" in fallback["missing_required_dependencies"]
    assert "isa-abi-analyzer" in fallback["missing_required_dependencies"]


def test_bundle_builder_writes_content_addressed_artifacts_without_copying_binary(tmp_path):
    binary = synthetic_mz(tmp_path / "sample.exe")
    seed_target(tmp_path, "alpha")
    result = bundle_builder.build_bundle(
        binary,
        target="alpha",
        workspace=tmp_path,
        run_decompiler=False,
    )
    assert result["status"] == "partial"
    assert result["functions"] == 1
    digest = binary_profile.sha256_path(binary)
    bundle = tmp_path / "targets" / "alpha" / "bundles" / digest
    assert (bundle / "manifest.json").is_file()
    assert (bundle / "profile.json").is_file()
    assert (bundle / "functions.json").is_file()
    assert (bundle / "asm" / "FN_OLD.s").is_file()
    assert (bundle / "cfg" / "FN_OLD.json").is_file()
    assert (bundle / "callgraph.json").is_file()
    assert (bundle / "strings.json").is_file()
    assert (bundle / "relocations.json").is_file()
    assert (bundle / "oracle_candidates.json").is_file()
    assert json.loads((bundle / "bytes" / "binary.json").read_text())["copied"] is False
    pointer = json.loads((tmp_path / "targets" / "alpha" / "bundle.json").read_text())
    assert pointer["active_bundle"] == f"bundles/{digest}"
    manifest = json.loads((bundle / "manifest.json").read_text())
    assert manifest["binary_sha256"] == digest
    assert manifest["derived"]["cfg_files"] == 1
