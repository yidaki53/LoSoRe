from __future__ import annotations

import json
import pathlib

from engine import contract_oracle, oracle_gate, rl_engine


def write_profile(root: pathlib.Path, target: str, language: str, compiler: str) -> pathlib.Path:
    config = root / "targets" / target / "config"
    config.mkdir(parents=True, exist_ok=True)
    profile = {
        "toolchain": {
            "language": language,
            "compiler": compiler,
            "platform": "dos",
            "compiler_confidence": "high",
        }
    }
    path = config / "profile.json"
    path.write_text(json.dumps(profile, indent=2, sort_keys=True) + "\n")
    return path


def test_fixture_support_uses_dynamic_providers_without_target_name(tmp_path):
    write_profile(tmp_path, "newtarget", "pascal", "turbo-pascal-7")
    config = tmp_path / "targets" / "newtarget" / "config"
    (config / "routine_contracts.json").write_text(json.dumps({
        "schema_version": 1,
        "functions": {"FN": {"declaration": "procedure FN;"}},
    }, sort_keys=True) + "\n")
    assert oracle_gate.routine_trace_supported("newtarget", "FN", root=tmp_path) is True
    assert oracle_gate.routine_trace_blocker("newtarget", "FN", root=tmp_path) is not None
    assert oracle_gate.routine_trace_supported("newtarget", "OTHER", root=tmp_path) is False
    assert "no routine-trace fixture for target routine" in (
        oracle_gate.routine_trace_blocker("newtarget", "OTHER", root=tmp_path) or ""
    )


def test_contract_oracle_adapter_rejects_non_pascal_profile(tmp_path):
    write_profile(tmp_path, "app", "c", "gcc")
    config = tmp_path / "targets" / "app" / "config"
    (config / "routine_contracts.json").write_text(json.dumps({
        "schema_version": 1,
        "functions": {"FN": {"declaration": "procedure FN;"}},
    }, sort_keys=True) + "\n")
    try:
        contract_oracle.fixture(tmp_path, "app", "FN")
    except ValueError as exc:
        assert "pascal toolchain" in str(exc)
    else:
        raise AssertionError("contract oracle accepted a C toolchain")


def test_rl_state_and_candidates_are_toolchain_derived(tmp_path):
    write_profile(tmp_path, "app", "c", "gcc")
    data = {"experience_buffer": {"c|gcc": [
        {"reward": 1.0}, {"reward": -0.5}, {"reward": 0.0},
    ]}}
    assert rl_engine.rl_lang_key("app", tmp_path) == "c|gcc"
    assert rl_engine.coverage_for_target("app", data) == 0.0
    assert rl_engine.recent_success_rate(data, "c|gcc") == 1 / 3
    result = rl_engine.produce_code_from_semantic_pattern(
        "FN", "", "1000:0000 MOV AX,1\n1000:0002 RET\n", "model", 0.2, 0
    )
    assert result.oracle_result == "not_run"
    assert result.compile_success is False
    assert result.semantic_similarity == 0.0
