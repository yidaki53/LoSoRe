"""Dynamic discovery of routine-trace fixture providers from target evidence."""

from __future__ import annotations

import json
import pathlib
from typing import Any


def _read_json(path: pathlib.Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(errors="replace"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _declared_for(root: pathlib.Path, target: str, routine: str) -> bool:
    target_root = root / "targets" / target
    contracts = _read_json(target_root / "config" / "routine_contracts.json")
    if contracts is None:
        return False
    functions = contracts.get("functions")
    if isinstance(functions, dict) and routine in functions:
        return True
    try:
        from engine import routine_contract

        return routine_contract.derived_declaration(target_root, routine) is not None
    except Exception:
        return False


def _composable_for(root: pathlib.Path, target: str, routine: str) -> bool:
    try:
        from engine import composed_trace

        return composed_trace.compose(root, target, routine) is not None
    except Exception:
        return False


def _toolchain_values(root: pathlib.Path, target: str) -> tuple[str, str]:
    target_root = root / "targets" / target
    compiler = "unknown"
    platform = "unknown"
    profile_path = target_root / "config" / "profile.json"
    if profile_path.is_file():
        data = _read_json(profile_path)
        toolchain = data.get("toolchain", {}) if data is not None else {}
        if isinstance(toolchain, dict):
            compiler = str(toolchain.get("compiler", compiler))
            platform = str(toolchain.get("platform", platform))
    path = target_root / "config" / "toolchain.yaml"
    if path.is_file():
        for line in path.read_text(errors="replace").splitlines():
            if line.startswith("compiler:"):
                compiler = line.split(":", 1)[1].strip().strip("\"'") or compiler
            elif line.startswith("platform:"):
                platform = line.split(":", 1)[1].strip().strip("\"'") or platform
    return compiler, platform


def _active_bundle_root(root: pathlib.Path, target: str) -> pathlib.Path | None:
    target_root = root / "targets" / target
    pointer = _read_json(target_root / "bundle.json")
    if pointer is None:
        return None
    active = pointer.get("active_bundle")
    if not isinstance(active, str) or not active:
        return None
    bundle = target_root / active
    return bundle if bundle.is_dir() else None


def _bundle_providers(root: pathlib.Path, target: str) -> list[dict[str, Any]]:
    bundle = _active_bundle_root(root, target)
    if bundle is None:
        return []
    data = _read_json(bundle / "oracle_candidates.json")
    if data is None:
        return []
    routines = data.get("routines")
    if not isinstance(routines, dict):
        return []
    return [{
        "id": "bundle-oracle-candidates",
        "adapter": data.get("adapter", "contract_oracle"),
        "routines": sorted(name for name, value in routines.items() if isinstance(value, dict)),
        "source": str(bundle.relative_to(root) / "oracle_candidates.json"),
    }]


def _contract_providers(root: pathlib.Path, target: str) -> list[dict[str, Any]]:
    data = _read_json(root / "targets" / target / "config" / "routine_contracts.json")
    if data is None:
        return []
    functions = data.get("functions")
    if not isinstance(functions, dict):
        return []
    return [{
        "id": "checked-contracts",
        "adapter": "contract_oracle",
        "routines": sorted(name for name, value in functions.items() if isinstance(value, dict)),
        "source": f"targets/{target}/config/routine_contracts.json",
    }]


def _panel_providers(root: pathlib.Path, target: str) -> list[dict[str, Any]]:
    compiler, platform = _toolchain_values(root, target)
    if "pascal" not in compiler.lower() and "borland" not in compiler.lower():
        return []
    if platform not in ("dos", "unknown"):
        return []
    routines: set[str] = set()
    try:
        from tools import liero_four_routine_pilot as pilot
        from tools import liero_source_trial as trial

        routines.update(getattr(trial, "PANEL", []))
        routines.update(getattr(trial, "DISCOVERY_PANEL", []))
        for value in getattr(pilot, "PANEL", {}).values():
            name = value[0] if isinstance(value, (list, tuple)) else value
            if isinstance(name, str):
                routines.add(name)
    except ImportError:
        return []
    if not routines:
        return []
    return [{
        "id": "frozen-source-panels",
        "adapter": "frozen_source_eval",
        "routines": sorted(routines),
        "source": "tools/liero_source_trial.py+tools/liero_four_routine_pilot.py",
    }]


def discover(root: pathlib.Path, target: str) -> list[dict[str, Any]]:
    root = pathlib.Path(root)
    providers: list[dict[str, Any]] = []
    for provider in (
        *_bundle_providers(root, target),
        *_contract_providers(root, target),
        *_panel_providers(root, target),
    ):
        if provider["routines"] and provider not in providers:
            providers.append(provider)
    return providers


def providers_for(root: pathlib.Path, target: str, routine: str) -> list[dict[str, Any]]:
    return [provider for provider in discover(root, target) if routine in provider["routines"]]


def supported(root: pathlib.Path, target: str, routine: str) -> bool:
    root = pathlib.Path(root)
    if providers_for(root, target, routine):
        return True
    if _declared_for(root, target, routine):
        return True
    return _composable_for(root, target, routine)


def adapter_for(root: pathlib.Path, target: str, routine: str) -> str | None:
    root = pathlib.Path(root)
    providers = providers_for(root, target, routine)
    for provider in providers:
        if provider.get("adapter") == "contract_oracle":
            return "contract_oracle"
    if providers:
        return providers[0].get("adapter")
    if _declared_for(root, target, routine) or _composable_for(root, target, routine):
        return "contract_oracle"
    return None


def composition_available(root: pathlib.Path, target: str, routine: str) -> bool:
    root = pathlib.Path(root)
    _, platform = _toolchain_values(root, target)
    if platform not in ("dos", "unknown"):
        return False
    return adapter_for(root, target, routine) == "contract_oracle"


def blocker(root: pathlib.Path, target: str, routine: str) -> str | None:
    root = pathlib.Path(root)
    providers = providers_for(root, target, routine)
    if not providers and adapter_for(root, target, routine) == "contract_oracle":
        providers = [{
            "id": "derived-contract-provider",
            "adapter": "contract_oracle",
            "routines": [routine],
            "source": "target-derived",
        }]
    if not providers:
        return "no routine-trace fixture for target routine"
    last_reason = "routine-trace fixture provider is unavailable"
    for provider in providers:
        if provider.get("adapter") != "contract_oracle":
            return None
        from engine import contract_oracle

        try:
            contract_oracle.fixture(root, target, routine)
        except Exception as exc:
            last_reason = f"{type(exc).__name__}: {exc}"
            continue
        return None
    return last_reason


def fixture(root: pathlib.Path, target: str, routine: str) -> dict[str, Any]:
    if adapter_for(root, target, routine) != "contract_oracle":
        return {}
    from engine import contract_oracle

    return contract_oracle.fixture(root, target, routine)
