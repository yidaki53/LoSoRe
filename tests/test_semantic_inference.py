from __future__ import annotations

import json
import pathlib

from engine import candidate_install, semantic_inference


def seed_bundle(root: pathlib.Path, target: str, routine: str) -> pathlib.Path:
    target_root = root / "targets" / target
    (target_root / "config").mkdir(parents=True, exist_ok=True)
    (target_root / "config" / "routine_contracts.json").write_text(
        json.dumps({"schema_version": 1, "functions": {}}, sort_keys=True) + "\n"
    )
    digest = "abc123"
    bundle = target_root / "bundles" / digest
    (bundle / "asm").mkdir(parents=True, exist_ok=True)
    (bundle / "decomp").mkdir(parents=True, exist_ok=True)
    (bundle / "asm" / f"{routine}.s").write_text(
        "1000:01a1  MOV AX,0x1\n1000:01a3  CALL FN_HELPER\n1000:01a6  RET\n"
    )
    (bundle / "decomp" / f"{routine}.c").write_text("void body(void) { }\n")
    (bundle / "functions.json").write_text(json.dumps({
        "language": "pascal",
        "compiler": "turbo-pascal-7",
        "functions": [{
            "name": routine,
            "entry": "1000:01a1",
            "size": 5,
            "num_instructions": 3,
        }],
        "num_functions": 1,
    }, sort_keys=True) + "\n")
    (bundle / "callgraph.json").write_text(json.dumps({
        "callees": {routine: ["FN_HELPER"]},
        "callers": {},
    }, sort_keys=True) + "\n")
    (bundle / "strings.json").write_text(json.dumps({"entries": []}, sort_keys=True) + "\n")
    (bundle / "xrefs.json").write_text(json.dumps({"references": {}}, sort_keys=True) + "\n")
    (target_root / "bundle.json").write_text(json.dumps({
        "schema_version": 1,
        "target": target,
        "active_bundle": f"bundles/{digest}",
        "status": "partial",
    }, sort_keys=True) + "\n")
    return bundle


def test_inference_and_candidate_install_are_rename_invariant(tmp_path):
    seed_bundle(tmp_path, "first", "FN_OLD")
    seed_bundle(tmp_path, "second", "FN_RENAMED")
    first = semantic_inference.infer_for_target(tmp_path, "first")
    second = semantic_inference.infer_for_target(tmp_path, "second")
    assert first["records"][0]["normalized_name"] == second["records"][0]["normalized_name"]
    assert first["records"][0]["role"] == second["records"][0]["role"]
    assert first["canonical"] is False

    target_root = tmp_path / "targets" / "first"
    installed = candidate_install.install_candidates(target_root, first)
    assert installed["canonical"] is False
    assert installed["installed"] == ["FN_OLD"]
    index = json.loads((target_root / "candidates" / "index.json").read_text())
    entry = index["candidates"]["FN_OLD"]
    assert entry["canonical"] is False
    assert entry["promotion_eligible"] is False
    sidecar = json.loads(pathlib.Path(entry["sidecar"]).read_text())
    assert sidecar["status"] == "candidate_unverified"
    assert sidecar["oracle"]["status"] == "not_run"
    assert not (target_root / "src" / "FN_OLD.inc").exists()

    ranked = semantic_inference.rank_candidates(first)
    assert ranked[0]["canonical"] is False
    assert ranked[0]["promotion_eligible"] is False
