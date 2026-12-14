"""Tests for the assistant-as-generator driver (engine/agent_recovery.py).

Pins the safety gates: dossier carries no verified source / candidate bodies,
evaluate refuses a reused archive, promote refuses a non-verified decision,
and run promotes only on a verified+eligible decision. Synthetic tmp_path
target only; never touches BYOD bytes.
"""

from __future__ import annotations

import json
import pathlib
import struct
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from engine import agent_recovery


def _make_mz(image_size=64):
    header_size = 32
    file_size = header_size + image_size
    pages, last_page_bytes = divmod(file_size, 512)
    if last_page_bytes:
        pages += 1
    data = bytearray(file_size)
    struct.pack_into(
        "<14H", data, 0, 0x5A4D, last_page_bytes, pages, 1,
        header_size // 16, 2, 0xFFFF, 0, 0x20, 0, 0x10, 0, 0x1C, 0,
    )
    struct.pack_into("<HH", data, 0x1C, 4, 0)
    data[header_size + 0x08:header_size + 0x0A] = bytes.fromhex("eb07")
    data[header_size + 0x16:header_size + 0x1B] = bytes.fromhex("33c08bd8c3")
    return bytes(data)


def _target(tmp_path):
    root = tmp_path
    target_root = root / "targets" / "demo"
    (target_root / "asm").mkdir(parents=True)
    (target_root / "config").mkdir(parents=True)
    (target_root / "decomp").mkdir(parents=True)
    functions = [
        {"name": "entry", "entry": "1000:0010", "size": 6,
         "num_instructions": 2},
        {"name": "LEAF", "entry": "1000:0016", "size": 5,
         "num_instructions": 3},
    ]
    (target_root / "functions.json").write_text(json.dumps({
        "program": "DEMO.EXE", "num_functions": 2, "functions": functions,
    }))
    (target_root / "asm" / "entry.s").write_text(
        "; entry entry=1000:0010 size=6\n"
        "1000:0010  MOV AX, AX\n"
        "1000:0012  NOP\n")
    (target_root / "asm" / "LEAF.s").write_text(
        "; LEAF entry=1000:0016 size=5\n"
        "1000:0016  XOR AX,AX\n"
        "1000:0018  MOV BX,AX\n"
        "1000:001a  RET\n")
    (target_root / "decomp" / "LEAF.c").write_text(
        "void LEAF(void) { return; }\n")
    (target_root / "config" / "routine_contracts.json").write_text(json.dumps({
        "schema_version": 1,
        "functions": {
            "LEAF": {
                "declaration": "procedure LEAF;",
                "prompt": "Infer the routine from binary evidence.",
                "oracle": "routine-trace-parity",
            }
        },
    }))
    (target_root / "recovery.json").write_text(json.dumps({
        "functions": {"LEAF": {"status": "unreviewed"}}}))
    (root / "knowledge").mkdir(parents=True)
    (root / "knowledge" / "knowledge.json").write_text(json.dumps({
        "targets": {"demo": {
            "verified": {"routine-trace-parity": []}, "num_functions": 1,
        }},
    }))
    binary = root / "extracted" / "demo" / "DEMO.EXE"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(_make_mz())
    return root


def test_method_string_matches_established_promotions():
    assert agent_recovery.METHOD == (
        "assistant-as-generator oracle-gated (routine-trace-parity)"
    )
    assert agent_recovery.ORACLE == "routine-trace-parity"


def test_dossier_is_binary_derived_and_carries_no_source(tmp_path):
    root = _target(tmp_path)
    dossier = agent_recovery.dossier(root, "demo", "LEAF")
    assert dossier["routine"] == "LEAF"
    assert dossier["target"] == "demo"
    assert dossier["method"] == agent_recovery.METHOD
    # Evidence is binary-derived: bytes hex + hashes, no Pascal source.
    assert dossier["evidence"]["bytes_hex"] == "33c08bd8c3"
    assert dossier["evidence"]["declaration"] == "procedure LEAF;"
    assert dossier["fixture"]["supported"] is True
    assert dossier["classification"]["category"] == "fixture-supported"
    # Source policy forbids verified examples / candidate bodies / decomp.
    policy = dossier["source_policy"]
    assert policy["source_examples_in_prompt"] is False
    assert policy["candidate_source_in_prompt"] is False
    assert policy["decompiler_output_in_prompt"] is False
    assert policy["online_agent_seed"] is None
    # No Pascal body content anywhere in the dossier (declaration metadata
    # and byte hex are allowed; a procedure body is not).
    blob = json.dumps(dossier)
    assert "procedure LEAF;" in blob
    assert "begin" not in blob
    # verified_callee_sources are path strings (LEAF has no callees).
    assert dossier["verified_callee_sources"] == []
    # Source paths are repo-relative strings, not content.
    assert dossier["source_paths"]["asm"].endswith("LEAF.s")
    assert dossier["source_paths"]["candidate"].endswith("LEAF.inc")


def test_evaluate_refuses_reused_archive(tmp_path):
    root = _target(tmp_path)
    output = tmp_path / "eval-existing"
    output.mkdir()
    source = root / "targets" / "demo" / "src" / "LEAF.inc"
    source.parent.mkdir(parents=True)
    source.write_text("procedure LEAF;\nbegin\nend;\n")
    try:
        agent_recovery.evaluate(root, "demo", "LEAF", source, output)
    except FileExistsError as exc:
        assert "never be reused" in str(exc)
    else:
        raise AssertionError("evaluate must refuse an existing output dir")


def test_promote_refuses_non_verified_decision(tmp_path):
    root = _target(tmp_path)
    source = root / "targets" / "demo" / "src" / "LEAF.inc"
    source.parent.mkdir(parents=True)
    source.write_text("procedure LEAF;\nbegin\nend;\n")
    eval_dir = tmp_path / "eval-dir"
    eval_dir.mkdir()
    decision = {
        "status": "failed",
        "promotion_eligible": False,
        "reason": "training parity did not pass",
    }
    result = agent_recovery.promote(
        root, "demo", "LEAF", source, eval_dir, decision
    )
    assert result["status"] == "refused"
    assert result["routine"] == "LEAF"
    # Refusal happens before any artifact is written.
    assert not (eval_dir / "arm.json").exists()
    ledger = json.loads((root / "knowledge" / "knowledge.json").read_text())
    assert ledger["targets"]["demo"]["verified"]["routine-trace-parity"] == []


def test_run_promotes_only_on_verified_decision(tmp_path, monkeypatch):
    root = _target(tmp_path)
    source = root / "targets" / "demo" / "src" / "LEAF.inc"
    source.parent.mkdir(parents=True)
    source.write_text("procedure LEAF;\nbegin\nend;\n")
    output = tmp_path / "eval-out"

    calls = {"promote": 0}

    def fake_evaluate(root_, target_, routine_, source_, output_):
        return {
            "status": "verified",
            "promotion_eligible": True,
            "reason": "training and terminal parity passed",
            "training": {}, "terminal": {},
        }

    def fake_promote(root_, target_, routine_, source_, eval_dir_, decision_):
        calls["promote"] += 1
        return {"status": "promoted", "routine": routine_}

    monkeypatch.setattr(agent_recovery, "evaluate", fake_evaluate)
    monkeypatch.setattr(agent_recovery, "promote", fake_promote)
    record = agent_recovery.run(root, "demo", "LEAF", source, output)
    assert record["status"] == "verified"
    assert record["promotion"]["status"] == "promoted"
    assert calls["promote"] == 1


def test_run_does_not_promote_on_failed_decision(tmp_path, monkeypatch):
    root = _target(tmp_path)
    source = root / "targets" / "demo" / "src" / "LEAF.inc"
    source.parent.mkdir(parents=True)
    source.write_text("procedure LEAF;\nbegin\nend;\n")
    output = tmp_path / "eval-out2"

    calls = {"promote": 0}

    def fake_evaluate(root_, target_, routine_, source_, output_):
        return {
            "status": "failed",
            "promotion_eligible": False,
            "reason": "terminal parity did not pass",
            "training": {}, "terminal": {},
        }

    def fake_promote(*args, **kwargs):
        calls["promote"] += 1
        return {"status": "promoted"}

    monkeypatch.setattr(agent_recovery, "evaluate", fake_evaluate)
    monkeypatch.setattr(agent_recovery, "promote", fake_promote)
    record = agent_recovery.run(root, "demo", "LEAF", source, output)
    assert record["status"] == "failed"
    assert "promotion" not in record
    assert calls["promote"] == 0


def test_arm_artifact_shape():
    decision = {
        "training": {"compile": {"status": "passed"}},
        "terminal": {"compile": {"status": "passed"}},
    }
    # suite_passed needs a suites map; emulate the passed shape directly.
    artifact = agent_recovery._arm_artifact("LEAF", "demo", decision)
    assert artifact["routine"] == "LEAF"
    assert artifact["target"] == "demo"
    assert artifact["method"] == "assistant-as-generator"
    assert artifact["oracle"] == "routine-trace-parity"
    assert artifact["status"] == "valid-source"
    assert "training" in artifact and "terminal" in artifact