import json
from pathlib import Path

from engine import knowledge, oracle_gate, target_packet

REPO = Path(__file__).resolve().parents[1]


def test_promote_refuses_missing_gate(tmp_path):
    result = oracle_gate.promote(
        tmp_path,
        "demo",
        "FUN_1000_0000",
        "generic-capability-ir",
        tmp_path / "candidate.inc",
        tmp_path / "eval",
        str(tmp_path / "arm.json"),
        oracle="routine-trace-parity",
    )

    assert result["status"] == "refused"
    assert "explicit oracle gate decision" in result["reason"]
    assert not (tmp_path / "targets" / "demo" / "src" / "FUN_1000_0000.inc").exists()


def test_routine_trace_blocker_reports_fixture_failure(monkeypatch, tmp_path):
    def fail(*_args, **_kwargs):
        raise ValueError("unsupported control flow")

    config = tmp_path / "targets" / "demo" / "config"
    config.mkdir(parents=True)
    (config / "routine_contracts.json").write_text(json.dumps({
        "schema_version": 1,
        "functions": {"FUN_1000_0000": {"declaration": "procedure FUN_1000_0000;"}},
    }))
    monkeypatch.setattr(oracle_gate.contract_oracle, "fixture", fail)

    assert oracle_gate.routine_trace_blocker(
        "demo", "FUN_1000_0000", tmp_path
    ) == "ValueError: unsupported control flow"


def test_composed_evidence_is_gated_after_rewrite(monkeypatch):
    original = target_packet._evidence_gate
    calls = []

    def capture(record, assembly, facts):
        result = original(record, assembly, facts)
        calls.append((record, assembly, facts, result))
        return result

    monkeypatch.setattr(target_packet, "_evidence_gate", capture)
    evidence = target_packet.evidence_for_routine(
        REPO, "liero", "FUN_24dd_4654"
    )

    assert calls
    composed = calls[-1]
    assert composed[2]["method"] == "composed_instruction_prefix"
    assert "residue" in composed[2]
    assert evidence["static_evidence"]["gate"] == composed[3]
    assert evidence["static_evidence"]["raw_byte_facts"]["method"] == (
        "composed_instruction_prefix"
    )


def test_dl_status_never_changes_weights():
    data = knowledge.load(REPO / "knowledge" / "knowledge.json")
    status = oracle_gate.dl_status(REPO, "liero", data=data)
    readiness = status["readiness"]

    assert status["oracle_gated"] is True
    assert status["status"] == (
        "eligible" if not readiness["pascal_corpus_blockers"] else "blocked"
    )
    assert readiness["source_review_revalidated"] is False
    assert readiness["behavioral_improvement_established"] is False
    assert readiness["changes_weights"] is False


def test_non_promoting_oracle_never_unblocks_dl():
    decision = {
        "status": "verified",
        "promotion_eligible": True,
        "oracle": "dat-parity",
    }

    assert oracle_gate.decide("dat-parity", decision)["status"] == "scoped"
    assert oracle_gate.decide("dat-parity", decision)["promotion_eligible"] is False
    assert oracle_gate.decide("constructor-parity", decision)["status"] == "scoped"


def test_installable_source_drops_generated_forward():
    source = (
        "{$IFNDEF LEMU_GENERATED_FORWARDS}\n"
        "procedure FUN_1000_0000; forward;\n"
        "{$ENDIF}\n"
        "{$IFNDEF LEMU_RUNTIME_HELPERS}\n"
        "function LEmuMemB(segmentWord, offsetWord: Word): Byte; forward;\n"
        "{$ENDIF}\n"
        "procedure FUN_1000_0000;\n"
        "begin\n"
        "end;\n"
        "{$IFNDEF LEMU_RUNTIME_HELPERS}\n"
        "function LEmuMemB(segmentWord, offsetWord: Word): Byte;\n"
        "begin\n"
        "end;\n"
        "{$ENDIF}\n"
    )

    assert oracle_gate.installable_source(source) == (
        "procedure FUN_1000_0000;\nbegin\nend;\n"
        "{$IFNDEF LEMU_RUNTIME_HELPERS}\n"
        "function LEmuMemB(segmentWord, offsetWord: Word): Byte;\nbegin\nend;\n"
        "{$ENDIF}\n"
    )


def test_promote_records_complete_recovery_evidence(tmp_path):
    routine = "FUN_1000_0000"
    target = tmp_path / "targets" / "demo"
    (target / "config").mkdir(parents=True)
    (target / "asm").mkdir()
    (target / "asm" / f"{routine}.s").write_text("; assembly\n")
    (target / "config" / "toolchain.yaml").write_text(
        "language: pascal\ncompiler: turbo-pascal-7\nplatform: x86_64\n"
    )
    (target / "recovery.json").write_text(json.dumps({
        "schema_version": 1,
        "target": "demo",
        "functions": {routine: {"status": "unreviewed", "evidence": {}}},
    }))
    store = tmp_path / "knowledge.json"
    store.write_text("{}")
    candidate = tmp_path / "candidate.inc"
    candidate.write_text(f"procedure {routine};\nbegin\nend;\n")
    eval_dir = tmp_path / "eval"
    eval_dir.mkdir()
    archive = tmp_path / "arm.json"
    archive.write_text("{}")
    gate = {"status": "verified", "promotion_eligible": True}

    result = oracle_gate.promote(
        tmp_path, "demo", routine, "generic-ir-v1", candidate, eval_dir,
        str(archive), gate=gate, store=store,
    )

    assert result["status"] == "promoted"
    record = json.loads((target / "recovery.json").read_text())["functions"][routine]
    assert set(record["evidence"]) == {
        "signature_and_abi", "control_flow", "call_targets",
        "state_and_memory_effects", "data_references",
    }
    assert all(record["evidence"].values())
    verification = record["verification"]
    assert verification["has_external_effects"] is False
    assert verification["original_binary_status"] == "not_required"


def test_promote_refuses_forward_declaration_mismatch(tmp_path):
    routine = "FUN_1000_0000"
    target = tmp_path / "targets" / "demo"
    (target / "config").mkdir(parents=True)
    (target / "src").mkdir()
    (target / "asm").mkdir()
    (target / "asm" / f"{routine}.s").write_text("; assembly\n")
    (target / "config" / "toolchain.yaml").write_text(
        "language: pascal\ncompiler: turbo-pascal-7\nplatform: x86_64\n"
    )
    (target / "src" / "_forward.inc").write_text(
        f"procedure {routine}(param_1: Longint); forward;\n"
    )
    (target / "recovery.json").write_text(json.dumps({
        "schema_version": 1,
        "target": "demo",
        "functions": {routine: {"status": "unreviewed", "evidence": {}}},
    }))
    store = tmp_path / "knowledge.json"
    store.write_text("{}")
    candidate = tmp_path / "candidate.inc"
    candidate.write_text(
        f"procedure {routine}(param_1: Word);\nbegin\nend;\n"
    )
    eval_dir = tmp_path / "eval"
    eval_dir.mkdir()
    archive = tmp_path / "arm.json"
    archive.write_text("{}")
    gate = {"status": "verified", "promotion_eligible": True}

    result = oracle_gate.promote(
        tmp_path, "demo", routine, "generic-ir-v1", candidate, eval_dir,
        str(archive), gate=gate, store=store,
    )

    assert result["status"] == "promotion-signature-conflict"
    assert not (target / "src" / f"{routine}.inc").exists()
