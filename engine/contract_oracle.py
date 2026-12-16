"""Decomp/contract-derived original-trace oracle for safe Liero routines."""

from __future__ import annotations

import hashlib
import json
import pathlib
import random
import re
import shutil
import struct
import subprocess
from typing import Any

from engine import asm_emulator, routine_contract, target_packet
from tools import asmcfg
from tools import liero_four_routine_pilot as pilot
from tools.liero_file_probe import assemble_probe, run_dosbox

ARENA = 4096
HOST_SEGMENT = 0x191
ABSOLUTE_HOST_SEGMENT = 0x2000

CASE_BYTES = 8 + ARENA
RECORD_BYTES = 32 + ARENA
FIXTURE_BP = 0x6789


def _fixture_host_segment(fixture_data: dict[str, Any]) -> int:
    if fixture_data.get("absolute_memory_words"):
        return ABSOLUTE_HOST_SEGMENT
    return HOST_SEGMENT

_UNSAFE = re.compile(r"\b(CALLF?|INT|INTO|IN|OUT|LOOP\w*|IRET)\b", re.I)
_ABSOLUTE = re.compile(
    r"(?:(?:DS|ES)\s*:\s*)?\[\s*(?:0X)?[0-9A-F]{1,4}\s*\]", re.I
)
# _RET must not let the optional stack-cleanup immediate bleed across a
# newline: a bare RETF/RET at end-of-line would otherwise capture the next
# line's hex address prefix (e.g. "24dd") as the immediate. Horizontal
# whitespace only, so the immediate stays on the RET's own line.
_RET = re.compile(r"\b(RETF|RET)(?:[ \t]+(?:0x)?([0-9a-f]+))?\b", re.I)
_DECL = re.compile(
    r"^(procedure|function)\s+(\w+)"
    r"(?:\s*\((.*)\))?"
    r"\s*(?::\s*([\w^]+))?\s*;$",
    re.I,
)
_SIZES = {
    "byte": 2,
    "char": 2,
    "integer": 2,
    "word": 2,
    "boolean": 2,
    "longint": 4,
    "pointer": 2,
    "pbyte": 2,
}
_POINTERS = {"pointer", "pbyte"}


def _adapter_available(root: pathlib.Path, target: str) -> None:
    config = root / "targets" / target / "config"
    values: dict[str, str] = {}
    profile_path = config / "profile.json"
    if profile_path.is_file():
        profile = json.loads(profile_path.read_text(errors="replace"))
        toolchain = profile.get("toolchain", {}) if isinstance(profile, dict) else {}
        values = {
            "language": str(toolchain.get("language", "unknown")),
            "compiler": str(toolchain.get("compiler", "unknown")),
        }
    else:
        for key in ("language", "compiler"):
            path = config / "toolchain.yaml"
            if path.is_file():
                for line in path.read_text(errors="replace").splitlines():
                    if line.startswith(key + ":"):
                        values[key] = line.split(":", 1)[1].strip() or "unknown"
    language = values.get("language", "unknown").lower()
    compiler = values.get("compiler", "unknown").lower()
    if language not in ("unknown", "pascal", "turbo-pascal", "object-pascal"):
        raise ValueError("contract oracle adapter requires a pascal toolchain")
    if compiler not in (
        "unknown", "pascal", "turbo-pascal", "turbo-pascal-7", "borland",
        "borland-rtl", "fpc", "free-pascal",
    ) and "pascal" not in compiler and "borland" not in compiler:
        raise ValueError("contract oracle adapter does not support this compiler")


def _contract(root: pathlib.Path, target: str, routine: str) -> dict[str, Any]:
    _adapter_available(root, target)
    path = root / "targets" / target / "config" / "routine_contracts.json"
    data = json.loads(path.read_text())
    contract = data.get("functions", {}).get(routine)
    if not isinstance(contract, dict):
        raise ValueError(f"no checked contract for routine: {routine}")
    return contract


def _declaration(root: pathlib.Path, target: str, routine: str) -> str:
    contract = _contract(root, target, routine)
    declaration = contract.get("declaration")
    if not isinstance(declaration, str):
        raise ValueError(f"contract declaration missing for routine: {routine}")
    if not _DECL.fullmatch(declaration.strip()):
        raise ValueError(f"unsupported contract declaration: {declaration}")
    path = root / "targets" / target / "decomp" / f"{routine}.c"
    decomp = path.read_text(errors="replace")
    if routine not in decomp:
        raise ValueError(f"decompilation does not contain routine: {routine}")
    return declaration.strip()


def _fixture_declaration(
    root: pathlib.Path, target: str, routine: str
) -> tuple[dict[str, Any] | None, str, str]:
    try:
        contract = _contract(root, target, routine)
        return contract, _declaration(root, target, routine), "reviewed"
    except (OSError, ValueError):
        if routine_contract.load_contract(root / "targets" / target, routine) is not None:
            raise
    declaration = routine_contract.derived_declaration(
        root / "targets" / target, routine
    )
    if declaration is None or _DECL.fullmatch(declaration.strip()) is None:
        raise ValueError(f"no checked oracle declaration for routine: {routine}")
    return None, declaration.strip(), "derived"


def _parse_declaration(declaration: str) -> dict[str, Any]:
    match = _DECL.fullmatch(declaration.strip())
    if match is None:
        raise ValueError(f"unsupported contract declaration: {declaration}")
    kind, name, params_text, return_text = match.groups()
    params = []
    if params_text and params_text.strip():
        for group in params_text.split(";"):
            names_text, type_text = (part.strip() for part in group.split(":", 1))
            type_name = type_text.lower().strip()
            if type_name not in _SIZES:
                raise ValueError(f"unsupported contract parameter type: {type_text}")
            for param_name in (part.strip() for part in names_text.split(",")):
                if not re.fullmatch(r"\w+", param_name):
                    raise ValueError(f"unsupported contract parameter name: {param_name}")
                params.append({"name": param_name, "type": type_name})
    return_type = None
    if kind.lower() == "function":
        return_type = (return_text or "").lower().strip() or "word"
        if return_type not in _SIZES:
            raise ValueError(f"unsupported contract return type: {return_text}")
    return {
        "kind": kind.lower(),
        "name": name,
        "params": params,
        "return_type": return_type,
    }


def _derived_absolute_memory_words(instructions: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    pattern = re.compile(r"^MOV\s+BP\s*,\s*(?:WORD PTR\s+)?(?:DS\s*:\s*)?\[\s*0X([0-9A-F]+)\s*\]$", re.I)
    for instruction in instructions:
        match = pattern.fullmatch(instruction.strip())
        if match is not None:
            result[hex(int(match.group(1), 16))] = "0x8000"
    return result


def _derived_high_absolute_memory_words(instructions: list[str]) -> list[int]:
    pattern = re.compile(r"\[\s*(?:0X)?([0-9A-F]{1,4})\s*\]", re.I)
    addresses: set[int] = set()
    for instruction in instructions:
        for text in pattern.findall(instruction):
            address = int(text, 16)
            if ARENA < address <= 0xFFFF and not 0xEFF0 <= address <= 0xEFF3:
                addresses.add(address)
    return sorted(addresses)


def _derived_memory_register_masks(
    instructions: list[str],
    register_sources: dict[str, int] | None = None,
) -> dict[str, tuple[str, str]]:
    """Derive arena-range register constraints from memory-access instructions.

    Soundness rule for the contract oracle: the oracle owns a single arena at
    ``[0x8000, 0x9000)``; any register the routine uses to *address* memory must
    be constrained into that range so the original (real bytes) and the candidate
    (modelled memory) observe identical memory.  This is a property of the
    oracle's memory-ownership model, independent of the candidate's source
    language, so it is derived here rather than hand-patched per routine.

    A bare ``[reg]`` operand is constrained only when the register is a
    read-only source.  Constraining a write destination (or a read-modify-write
    register) would relocate writes into the observed arena and alter the
    contract, so those are left free — their out-of-arena effects are simply
    unobserved by the compared trace.
    """
    if register_sources is None:
        register_sources = {"AX": 0, "BX": 1, "CX": 2, "DX": 3, "SI": 1, "DI": 2}
    result: dict[str, tuple[str, str]] = {}

    # Classify memory-register operands.  For any instruction the first operand
    # of a data-transfer/store mnemonic is the write destination; later operands
    # are read sources.  ``write_dest`` collects registers ever used as a memory
    # destination (bare or displaced); ``bare_read``/``bare_write`` track only
    # bare ``[reg]`` operands.  A register is constrained into the arena only
    # when it is a read-only source — constraining a write destination would
    # relocate writes into the observed arena and alter the contract.
    bare_mem = re.compile(r"\[\s*(SI|DI|BX)\s*(?:[+-][^\]]*)?\]")
    bare_read: set[str] = set()
    bare_write: set[str] = set()
    write_dest: set[str] = set()
    for text in instructions:
        match = re.match(r"^([A-Z]+)\s+(.*)$", text.strip(), re.IGNORECASE)
        if match is None:
            continue
        for position, operand in enumerate(match.group(2).split(",")):
            for reg in bare_mem.findall(operand.upper()):
                if position == 0:
                    write_dest.add(reg)
                    bare_write.add(reg)
                else:
                    bare_read.add(reg)

    for instruction in instructions:
        for expression in re.findall(r"\[([^\]]+)\]", instruction.upper()):
            displacement = 0
            for sign, token in re.findall(
                r"([+-]?)\s*(0X[0-9A-F]+|\d+)", expression
            ):
                value = int(token, 16) if token.startswith("0X") else int(token)
                displacement += -value if sign == "-" else value
            if "BP" in expression:
                for register in ("SI", "DI"):
                    if register in expression and register not in write_dest:
                        index = register_sources[register]
                        base = (0x8000 - (FIXTURE_BP + displacement)) & 0xFFFF
                        result.setdefault(str(index), ("0x07ff", hex(base)))
            elif "BX" in expression and "BX" not in write_dest:
                base = (0x8000 - displacement) & 0xFFFF
                result.setdefault(str(register_sources["BX"]), ("0x0fff", hex(base)))

    # Bare read-only memory sources: point the register at the owned arena.
    for reg in sorted(bare_read - bare_write):
        result.setdefault(str(register_sources[reg]), ("0x0fff", "0x8000"))
    return result


def _derived_write_destination_registers(instructions: list[str]) -> set[str]:
    """Registers that string stores use as implicit write destinations.

    ``STOSB/STOSW/STOSD`` and ``MOVSB/MOVSW/MOVSD`` address memory through
    ``ES:DI`` (and read through ``DS:SI`` for MOVS*), but their operands name
    a segment:offset pair instead of a ``[reg]`` operand, so the bare-operand
    classification in ``_derived_memory_register_masks`` never sees them.
    """
    regs: set[str] = set()
    for text in instructions:
        parts = text.strip().split(None, 1)
        if not parts:
            continue
        mnemonic = parts[0].split(".")[0].upper()  # strip .REP/.REPE suffixes
        if mnemonic.startswith(("STOS", "MOVSB", "MOVSW", "MOVSD")):
            regs.add("DI")
    return regs


def _derived_far_pointer_source_words(
    instructions: Any, near: bool
) -> list[tuple[int, int]]:
    """``(offset_word, segment_word)`` pairs that ``LDS SI`` loads the DS:SI read
    source from.

    Two trigger families, both read-side analogs of ``string_destination_mode``
    (which constrains only the ES write segment).  In each family SI/DS are
    assembled from frame words via ``LDS SI,[frame+disp]``; those words must point
    into the owned arena so the candidate's modelled memory matches the original's
    real memory on the read.

    1. ``LODSB/LODSW/LOSD`` read ``DS:SI`` into ``AL/AX`` and ``MOV reg,[SI]``
       reads ``DS:SI`` into a general register - compared registers the trace
       observes.  ``MOVS*``/``STOS*`` alone do not trigger this family: their
       source content flows to the (unobserved, out-of-arena) destination, so the
       compared registers depend only on pointer arithmetic that both sides
       compute identically - constraining them would needlessly narrow the corpus.
       (A ``MOVSB`` whose source was separately read into a register is covered by
       that register read, not by the string op itself.)

    2. ``REP MOVS*`` copies ``DS:SI`` into a frame buffer addressed by
       ``LEA DI,[BP±disp]``.  When the routine afterwards reads that buffer back
       through BP-relative addressing (``CMP/TEST`` of ``[BP...]`` or ``MOV
       reg,[BP...]``), the copied source content reaches observed state, so the
       same soundness argument applies and the source words must be constrained.
       A ``REP MOVS*`` whose destination is never read back does not trigger.
       "Read back" is over-approximated as any BP-relative read at/after the
       first ``REP MOVS*``; over-triggering only narrows the corpus and never
       breaks parity (both sides then read the same owned arena bytes).

    Frame layouts: the BX frame is caller-built with a four-byte far return
    address at ``[BX+0..3]``, so ``[BX+disp]`` is word ``(disp - 4) // 2``.  The
    BP frame is built by ``ENTER``/``CALL``: ``[BP+2]`` is the return address and
    a far call additionally pushes CS at ``[BP+4]``, so argument word 0 sits at
    ``[BP+6]`` for a far routine (``word = (disp - 6) // 2``) and at ``[BP+4]``
    for a near routine (``word = (disp - 4) // 2``).
    """
    if isinstance(instructions, str):
        lines = instructions.splitlines()
    else:
        lines = [str(item) for item in instructions]
    stripped = [line.strip() for line in lines]
    pairs: list[tuple[int, int]] = []

    # Family 1: BX-frame read source consumed by LODS* / MOV reg,[SI].
    lds_si_bx = re.compile(
        r"^LDS\s+SI\s*,\s*(?:SS\s*:\s*)?\[\s*BX\s*\+\s*(0X[0-9A-F]+|\d+)\s*\]",
        re.IGNORECASE,
    )
    lods = re.compile(r"^LODS[ABWD]\b", re.IGNORECASE)
    # A read of DS:SI into a compared register reaches the trace: LODS* loads
    # AL/AX and MOV reg,[SI] loads a general register. MOVS*/STOS* alone are not
    # a trigger (their source flows to the unobserved destination); a MOVSB whose
    # source was ALSO read into a register is covered by that register read.
    mov_reg_from_si = re.compile(
        r"^MOV\s+\w+\s*,\s*(?:(?:BYTE|WORD|DWORD)\s+PTR\s+)?\[\s*SI\s*\]",
        re.IGNORECASE,
    )
    if any(lods.match(s) or mov_reg_from_si.match(s) for s in stripped):
        for s in stripped:
            match = lds_si_bx.match(s)
            if match is None:
                continue
            token = match.group(1)
            disp = int(token, 16) if token.upper().startswith("0X") else int(token)
            offset_word = (disp - 4) // 2
            if offset_word < 0:
                continue
            pairs.append((offset_word, offset_word + 1))

    # Family 2: BP-frame REP MOVS* source whose frame-buffer destination is read
    # back through BP-relative addressing.
    lds_si_bp = re.compile(
        r"^LDS\s+SI\s*,\s*(?:SS\s*:\s*)?\[\s*BP\s*\+\s*(-?0X[0-9A-F]+|-?\d+)\s*\]",
        re.IGNORECASE,
    )
    lea_di_bp = re.compile(
        r"^LEA\s+DI\s*,\s*(?:SS\s*:\s*)?\[\s*BP\b",
        re.IGNORECASE,
    )
    movs_rep = re.compile(r"^MOVS[ABWD]\.REP\b", re.IGNORECASE)
    # A BP-relative memory READ (memory in source position): CMP/TEST always read
    # their memory operand; MOV/arith read it when it is the second operand.
    # Destination-position writes (MOV/arith [BP...], reg) are excluded.
    bp_read = re.compile(
        r"^(?:"
        r"(?:CMP|TEST)\s+(?:BYTE|WORD)\s+PTR\s+\[\s*BP\b"
        r"|MOV\s+\w+\s*,\s*(?:BYTE|WORD)\s+PTR\s+\[\s*BP\b"
        r"|(?:ADD|SUB|OR|AND|XOR)\s+\w+\s*,\s*(?:BYTE|WORD)\s+PTR\s+\[\s*BP\b"
        r")",
        re.IGNORECASE,
    )
    has_lds_bp = any(lds_si_bp.match(s) for s in stripped)
    has_lea_di = any(lea_di_bp.match(s) for s in stripped)
    has_movs_rep = any(movs_rep.match(s) for s in stripped)
    observed = False
    movs_seen = False
    for s in stripped:
        if movs_rep.match(s):
            movs_seen = True
        if movs_seen and bp_read.match(s):
            observed = True
            break
    if has_lds_bp and has_lea_di and has_movs_rep and observed:
        bp_base = 4 if near else 6
        for s in stripped:
            match = lds_si_bp.match(s)
            if match is None:
                continue
            token = match.group(1)
            disp = int(token, 0)
            offset_word = (disp - bp_base) // 2
            if offset_word < 0:
                continue
            pairs.append((offset_word, offset_word + 1))

    # Deduplicate, preserving first-seen order (a routine may match both families).
    seen: set[tuple[int, int]] = set()
    unique: list[tuple[int, int]] = []
    for pair in pairs:
        if pair not in seen:
            seen.add(pair)
            unique.append(pair)
    return unique


def _derived_code_memory_windows(
    instructions: list[str], raw_hex: str
) -> list[dict[str, int]]:
    raw = bytes.fromhex(raw_hex)
    segment_names = ("ES", "CS", "SS", "DS")
    register_names = ("AX", "CX", "DX", "BX", "SP", "BP", "SI", "DI")
    cs_registers: set[str] = set()
    code_segments: set[str] = set()
    for offset in range(len(raw) - 1):
        opcode, modrm = raw[offset], raw[offset + 1]
        if modrm & 0xC0 != 0xC0:
            continue
        segment = segment_names[(modrm >> 3) & 3]
        register = register_names[modrm & 7]
        if opcode == 0x8C and segment == "CS":
            cs_registers.add(register)
        elif opcode == 0x8E and register in cs_registers:
            code_segments.add(segment)
    if "DS" not in code_segments and "ES" not in code_segments:
        return []
    source_offset: int | None = None
    immediate: int | None = None
    count: int | None = None
    for instruction in instructions:
        text = instruction.strip()
        load = re.fullmatch(
            r"MOV\s+AX\s*,\s*(?:WORD PTR\s+)?(?:0X)?([0-9A-F]+)", text, re.I
        )
        if load is not None:
            immediate = int(load.group(1), 16)
            continue
        if re.fullmatch(r"XCHG\s+AX\s*,\s*SI", text, re.I) and immediate is not None:
            source_offset = immediate
            continue
        rep_count = re.fullmatch(
            r"MOV\s+CX\s*,\s*(?:0X)?([0-9A-F]+)", text, re.I
        )
        if rep_count is not None:
            count = int(rep_count.group(1), 16)
            continue
        string_op = re.fullmatch(r"MOVS(B|W)\.REP\s+ES:DI\s*,\s*SI", text, re.I)
        if (
            string_op is not None
            and source_offset is not None
            and count is not None
            and "DS" in code_segments
        ):
            byte_count = count * (2 if string_op.group(1).upper() == "W" else 1)
            return [{
                "code_offset": source_offset,
                "arena_offset": 0x0F00,
                "byte_count": byte_count,
            }]
    return []


def fixture(root: pathlib.Path, target: str, routine: str) -> dict[str, Any]:
    from engine import capability_proposer

    root = pathlib.Path(root)
    _adapter_available(root, target)
    evidence = target_packet.evidence_for_routine(root, target, routine)
    composed = evidence.get("composed")
    if composed is not None:
        contract = None
        declaration = composed["declaration"]
        declaration_source = "derived-composed"
        insts = list(evidence["static_evidence"]["assembly"]["instructions"])
        asm = composed["assembly_text"]
        near = composed["near"]
        cleanup = composed["cleanup"]
        raw_asm = composed["raw_asm"]
        code_memory_windows = _derived_code_memory_windows(
            insts, evidence["bytes"]["hex"]
        )
    parsed_asm: dict[str, Any] | None = None
    if composed is None:
        contract, declaration, declaration_source = _fixture_declaration(
            root, target, routine
        )
        asm_path = root / "targets" / target / "asm" / f"{routine}.s"
        asm = asm_path.read_text(errors="replace")
        parsed_asm = asmcfg.parse_ghidra_asm(asm)
        insts = parsed_asm["insts"]
        raw_asm = None
        if (
            _UNSAFE.search(asm)
            or not asmcfg.bounded_branch_paths(parsed_asm, allow_external=True)
            or (
                declaration_source in {"derived", "derived-composed"}
                and routine_contract.unsafe_absolute_memory(
                    insts, allow_data_segment=routine_contract.absolute_memory_mode(insts)
                )
            )
        ):
            raise ValueError(f"routine is not a safe contract-oracle leaf: {routine}")
        returns = _RET.findall(asm)
        if len(returns) != 1 or len(re.findall(r"\bRET(?:F)?\b", asm, re.I)) != 1:
            raise ValueError(f"contract oracle requires one return: {routine}")
        near = returns[0][0].upper() == "RET"
        cleanup = int(returns[0][1], 16) if returns[0][1] else 0
        code_memory_windows = _derived_code_memory_windows(
            insts, evidence["bytes"]["hex"]
        )
    declaration_info = _parse_declaration(declaration)
    absolute_memory = declaration_source in {"derived", "derived-composed"} and (
        routine_contract.absolute_memory_mode(insts)
    )
    if absolute_memory and any(
        item["type"] in _POINTERS for item in declaration_info["params"]
    ):
        raise ValueError(f"absolute memory fixture cannot use pointer arguments: {routine}")
    raw = bytes.fromhex(evidence["bytes"]["hex"])
    if not raw:
        raise ValueError(f"contract oracle routine has no bytes: {routine}")
    args_bytes = sum(_SIZES[item["type"]] for item in declaration_info["params"])
    if declaration_source in {"derived", "derived-composed"}:
        evidence_assembly = (evidence.get("static_evidence") or {}).get("assembly") or {}
        asm_addresses = evidence_assembly.get("addresses") or (
            parsed_asm["addrs"] if parsed_asm is not None else []
        )
        asm_segments = evidence_assembly.get("segments") or (
            parsed_asm["segments"] if parsed_asm is not None else []
        )
        capability_rules = [
            rule
            for _, rule in capability_proposer.propose_for_evidence(
                root, evidence, include_hardware=False
            )
        ]
        emu_evidence = {
            "bytes": evidence["bytes"],
            "capability_rules": capability_rules,
            "static_evidence": {
                "assembly": {
                    "instructions": insts,
                    "addresses": asm_addresses,
                    "segments": asm_segments,
                },
                "raw_byte_facts": (
                    evidence.get("static_evidence", {}).get("raw_byte_facts", {})
                ),
            },
            "oracle_contract": {"declaration": declaration},
        }
        if not asm_emulator.supported(emu_evidence):
            raise ValueError(f"derived oracle declaration is not emulatable: {routine}")
    contract_fields = contract or {}
    register_masks = dict(contract_fields.get("register_masks", {}))
    register_bases = dict(contract_fields.get("register_bases", {}))
    memory_words = dict(contract_fields.get("memory_words", {}))
    absolute_memory_words = list(contract_fields.get("absolute_memory_words", []))
    if absolute_memory and declaration_source in {"derived", "derived-composed"}:
        for offset, value in _derived_absolute_memory_words(insts).items():
            memory_words.setdefault(offset, value)
        absolute_memory_words = _derived_high_absolute_memory_words(insts)
    nonzero_low_bytes = declaration_source in {"derived", "derived-composed"} and any(
        inst.upper().startswith("DIV") for inst in insts
    )
    undefined_arithmetic_flags = declaration_source in {"derived", "derived-composed"} and any(
        inst.upper().startswith(("AAM", "AAD")) for inst in insts
    )
    has_branches = any(asmcfg.is_branch(inst) for inst in insts)
    if absolute_memory and declaration_source in {"derived", "derived-composed"}:
        register_masks.setdefault("1", "0x0fff")
        register_masks.setdefault("2", "0x0fff")
    elif declaration_source in {"derived", "derived-composed"} and (
        routine_contract.string_destination_mode(insts)
    ):
        register_masks.setdefault("2", "0x0eff" if code_memory_windows else "0x0fff")
        register_bases.setdefault("2", "0x8000")
    elif declaration_source in {"derived", "derived-composed"}:
        for index_text, (mask, base) in _derived_memory_register_masks(insts).items():
            register_masks.setdefault(index_text, mask)
            register_bases.setdefault(index_text, base)
    else:
        # Reviewed/contract declarations get the same memory-register soundness
        # derivation, respecting register_inputs remapping (e.g. a routine that
        # reads through SI where SI is fed by a different input word).  Contract
        # masks/bases already present win via setdefault.
        register_sources = {"AX": 0, "BX": 1, "CX": 2, "DX": 3, "SI": 1, "DI": 2}
        register_inputs = contract_fields.get("register_inputs", {})
        register_sources.update(register_inputs)
        for index_text, (mask, base) in _derived_memory_register_masks(
            insts, register_sources
        ).items():
            register_masks.setdefault(index_text, mask)
            register_bases.setdefault(index_text, base)
        # Write-destination soundness: string stores write through ES:DI with
        # an implicit operand the bare-``[reg]`` classification cannot see.
        # Leaving the feeding word free lets the original routine's writes land
        # in the harness image, corrupting the recorded original trace for every
        # later case.  When the contract explicitly declares the input word
        # feeding a write-destination register, constrain that word into the
        # owned arena: the writes stay observed by the arena comparison and can
        # no longer corrupt the harness.  Default (undclared) register sources
        # are deliberately not constrained here: routines that load the address
        # register from the stack (LES/LDS) do not take it from that word.
        for reg in sorted(_derived_write_destination_registers(insts)):
            if reg in register_inputs:
                register_masks.setdefault(str(register_inputs[reg]), "0x0fff")
                register_bases.setdefault(str(register_inputs[reg]), "0x8000")
    if nonzero_low_bytes:
        for index in range(4):
            register_masks.setdefault(str(index), "0x00ff")
    # Read-source soundness: when a derived routine assembles the DS:SI read
    # source from Word-parameter frame words via LDS SI,[BX+disp] / LDS SI,[BP+disp]
    # and reads it (LODS*/MOV reg,[SI], or a REP MOVS* into a frame buffer that is
    # read back), those words must point into the owned arena (the read-side
    # analog of the string_destination_mode write-segment constraint).  Pointer-
    # type params are already constrained by _pointer_offset_words, so this only
    # applies when no parameter is a pointer.
    far_pointer_source_words: list[tuple[int, int]] = []
    if declaration_source in {"derived", "derived-composed"} and not any(
        item["type"] in _POINTERS for item in declaration_info["params"]
    ):
        far_pointer_source_words = _derived_far_pointer_source_words(insts, near)
    return {
        "target": target,
        "routine": routine,
        "declaration": declaration,
        "declaration_source": declaration_source,
        "kind": declaration_info["kind"],
        "name": declaration_info["name"],
        "params": declaration_info["params"],
        "return_type": declaration_info["return_type"],
        "args_bytes": args_bytes,
        "bytes": raw.hex(),
        "bytes_sha256": hashlib.sha256(raw).hexdigest(),
        "raw_asm": raw_asm,
        "code_memory_windows": code_memory_windows,
        "absolute_memory": absolute_memory,
        "absolute_memory_words": absolute_memory_words,
        "near": near,
        "cleanup": cleanup,
        "flag_mask": contract_fields.get(
            "flag_mask",
            0
            if declaration_source in {"derived", "derived-composed"}
            and (absolute_memory or undefined_arithmetic_flags or has_branches)
            else 0x441,
        ),
        "register_inputs": contract_fields.get("register_inputs", {}),
        "argument_masks": contract_fields.get("argument_masks", {}),
        "register_masks": register_masks,
        "register_bases": register_bases,
        "memory_words": memory_words,
        "nonzero_low_bytes": nonzero_low_bytes,
        "far_pointer_source_words": far_pointer_source_words,
    }


def supported(root: pathlib.Path, target: str, routine: str) -> bool:
    try:
        fixture(root, target, routine)
    except Exception:
        return False
    return True


def _pointer_offset_words(fixture_data: dict[str, Any]) -> list[int]:
    """Cumulative argument-word index of each pointer parameter's offset word.

    Mirrors the layout used by ``_symbolic_argument_words`` / ``program``: a
    pointer occupies two words (segment position then offset); the offset the
    candidate dereferences is ``word_index + 1``.
    """
    indices: list[int] = []
    word_index = 0
    for arg in fixture_data["params"]:
        type_name = arg["type"]
        if type_name in _POINTERS:
            indices.append(word_index + 1)
            word_index += 2
        elif type_name == "longint":
            word_index += 2
        else:
            word_index += 1
    return indices


def cases(fixture_data: dict[str, Any], suite: str) -> list[bytes]:
    if suite not in {"training", "terminal"}:
        raise ValueError(f"unknown suite: {suite}")
    rng = random.Random(20261123 + (suite == "terminal"))
    result: list[bytes] = []
    for _ in range(56):
        words = [rng.randrange(65536) for _ in range(4)]
        for index_text, mask in fixture_data.get("register_masks", {}).items():
            index = int(index_text)
            if 0 <= index < len(words):
                limit = int(mask, 0) if isinstance(mask, str) else int(mask)
                words[index] &= limit
        for index_text, base in fixture_data.get("register_bases", {}).items():
            index = int(index_text)
            if 0 <= index < len(words):
                offset = int(base, 0) if isinstance(base, str) else int(base)
                words[index] = (words[index] + offset) & 0xFFFF
        if fixture_data.get("nonzero_low_bytes"):
            words = [word | 1 if word & 0xFF == 0 else word for word in words]
        pointer_offset_words = _pointer_offset_words(fixture_data)
        pointer_values = [0x8200 + rng.randrange(128) for _ in pointer_offset_words]
        flags = rng.randrange(65536)
        arena = bytearray(flags.to_bytes(2, "little")) + bytearray(rng.randbytes(ARENA - 2))
        for offset_text, value_text in fixture_data.get("memory_words", {}).items():
            offset = int(offset_text, 0) if isinstance(offset_text, str) else int(offset_text)
            value = int(value_text, 0) if isinstance(value_text, str) else int(value_text)
            if offset < 0 or offset + 1 >= ARENA:
                raise ValueError("contract memory word outside owned arena")
            arena[offset] = value & 0xff
            arena[offset + 1] = (value >> 8) & 0xff
        # Constrain the exact argument words the candidate dereferences as far
        # pointers.  Words >= 4 live in the arena image; word 4 doubles as the
        # entry-flags word, which is acceptable because pointer fixtures carry
        # flag_mask 0 (flags are not part of the compared observation).
        for value, offset_word in zip(pointer_values, pointer_offset_words):
            if offset_word < 4:
                words[offset_word] = value
            else:
                arena_at = (offset_word - 4) * 2
                arena[arena_at] = value & 0xFF
                arena[arena_at + 1] = (value >> 8) & 0xFF
        # Read-source soundness: point the LDS-loaded DS:SI read source into the
        # owned arena (offset word -> arena offset, segment word -> host segment)
        # so LODS* observes modelled memory on both sides.  The segment word may
        # coincide with the entry-flags word (arena[0..1]); that is sound because
        # both harnesses load the same case bytes, so the entry flags are identical
        # on both sides, and the DS segment now points into the owned arena.
        host_segment = _fixture_host_segment(fixture_data)
        for offset_word, segment_word in fixture_data.get(
            "far_pointer_source_words", []
        ):
            for word_index, word_value in (
                (offset_word, 0x8200 + rng.randrange(128)),
                (segment_word, host_segment),
            ):
                if word_index < 4:
                    words[word_index] = word_value
                else:
                    arena_at = (word_index - 4) * 2
                    arena[arena_at] = word_value & 0xFF
                    arena[arena_at + 1] = (word_value >> 8) & 0xFF
        result.append(struct.pack("<4H", *words) + bytes(arena))
    return result


def corpus_hash(fixture_data: dict[str, Any], suite: str) -> str:
    return hashlib.sha256(b"".join(cases(fixture_data, suite))).hexdigest()


def _word_at(data: bytes, index: int) -> int:
    if index < 4:
        return struct.unpack_from("<H", data, index * 2)[0]
    offset = 8 + (index - 4) * 2
    if offset + 2 > len(data):
        raise ValueError("contract case has too few argument words")
    return struct.unpack_from("<H", data, offset)[0]


def _argument_values(fixture_data: dict[str, Any], data: bytes) -> list[tuple[int, str]]:
    values = []
    index = 0
    for arg in fixture_data["params"]:
        type_name = arg["type"]
        if type_name == "longint":
            low = _word_at(data, index)
            high = _word_at(data, index + 1)
            index += 2
            values.append((low | (high << 16), type_name))
            continue
        value = _word_at(data, index)
        mask = fixture_data.get("argument_masks", {}).get(str(index))
        if mask is not None:
            value &= int(mask, 0) if isinstance(mask, str) else int(mask)
        index += 1
        if type_name in _POINTERS:
            if not 0x8000 <= value <= 0x9000 - 32:
                raise ValueError("contract pointer argument outside owned arena")
        values.append((value, type_name))
    return values


def _push_args(values: list[tuple[int, str]]) -> str:
    lines = []
    for value, type_name in reversed(values):
        if type_name in _POINTERS:
            lines.append("push %cs")
            lines.append(f"pushw ${value}")
        elif type_name == "longint":
            lines.append(f"pushw ${(value >> 16) & 0xffff}")
            lines.append(f"pushw ${value & 0xffff}")
        else:
            lines.append(f"pushw ${value & 0xffff}")
    return "\n    ".join(lines)


def _call_arg(value: int | str, type_name: str) -> str:
    if type_name in _POINTERS:
        return f"@arena[{value} - $8000]"
    if type_name == "longint":
        return f"LongInt({value})"
    if type_name == "byte":
        return f"Byte(LongInt({value}) and $ff)"
    if type_name == "char":
        return f"Chr(LongInt({value}) and $ff)"
    if type_name == "integer":
        return f"Integer(Word(LongInt({value}) and $ffff))"
    return f"Word(LongInt({value}) and $ffff)"


def harness(fixture_data: dict[str, Any]) -> str:
    sample = cases(fixture_data, "training")[0]
    raw = ", ".join(
        "0x" + fixture_data["bytes"][index:index + 2]
        for index in range(0, len(fixture_data["bytes"]), 2)
    )
    raw_block = fixture_data.get("raw_asm") or f"    .byte {raw}"
    return_bytes = 2 if fixture_data["near"] else 4
    call_prefix = "" if fixture_data["near"] else "push %cs"
    caller_cleanup = 0 if fixture_data["cleanup"] else fixture_data["args_bytes"]
    register_sources = {"AX": 0, "BX": 1, "CX": 2, "DX": 3, "SI": 1, "DI": 2}
    register_sources.update(fixture_data.get("register_inputs", {}))
    register_lines = "\n".join(
        f"    mov input+{register_sources[name] * 2}, %{name.lower()}"
        for name in ("BX", "CX", "DX", "SI", "DI")
    )
    ax_source = register_sources["AX"]
    absolute = bool(fixture_data.get("absolute_memory"))
    host_segment = _fixture_host_segment(fixture_data)
    segment_reset = (
        "    push %cs\n"
        "    pop %ds\n"
        "    push %cs\n"
        "    pop %es\n"
    )
    data_segment_setup = (
        "    mov $0x1000, %bx\n"
        "    mov $0x4a, %ah\n"
        "    int $0x21\n"
        "    jc failed\n"
        "    mov $0x1000, %bx\n"
        "    mov $0x48, %ah\n"
        "    int $0x21\n"
        "    jc failed\n"
        f"    mov $0x{host_segment:x}, data_segment\n"
    ) if absolute else ""
    absolute_memory_setup = "".join(
        "    mov data_segment, %ax\n"
        "    mov %ax, %es\n"
        f"    mov input+{2 * (index % 8)}, %ax\n"
        f"    mov %ax, %es:{address:#x}\n"
        for index, address in enumerate(
            fixture_data.get("absolute_memory_words", []) if absolute else []
        )
    )
    code_memory_setup = "".join(
        "    push %ds\n"
        "    push %es\n"
        "    push %cs\n"
        "    pop %ds\n"
        "    push %cs\n"
        "    pop %es\n"
        "    cld\n"
        f"    mov $input+8+{window['arena_offset']}, %si\n"
        f"    mov ${window['code_offset']}, %di\n"
        f"    mov ${window['byte_count']}, %cx\n"
        "    rep movsb\n"
        "    pop %es\n"
        "    pop %ds\n"
        for window in fixture_data.get("code_memory_windows", [])
    )
    arena_copy_in = (
        "    push %cs\n"
        "    pop %ds\n"
        "    mov data_segment, %ax\n"
        "    mov %ax, %es\n"
        "    mov $input+8, %si\n"
        "    xor %di, %di\n"
        f"    mov ${ARENA}, %cx\n"
        "    rep movsb\n"
        "    mov $input, %si\n"
        "    mov $0x8000, %di\n"
        f"    mov ${ARENA}, %cx\n"
        "    rep movsb\n"
    ) if absolute else ""
    data_segment_set = (
        "    mov data_segment, %ax\n"
        "    mov %ax, %ds\n"
        "    mov %ax, %es\n"
        "    pop %ax\n"
    ) if absolute else ""
    data_segment_restore = "    push %cs\n    pop %ds\n" if absolute else ""
    input_ax_store = "    push %ax\n" if absolute else ""
    data_segment_label = "data_segment: .word 0\n" if absolute else ""
    arena_copy_out = (
        "    cld\n"
        "    mov data_segment, %ax\n"
        "    mov %ax, %ds\n"
        "    push %cs\n"
        "    pop %es\n"
        "    xor %si, %si\n"
        "    mov $snapshot+32, %di\n"
        f"    mov ${ARENA}, %cx\n"
        "    rep movsb\n"
        "    push %cs\n"
        "    pop %ds\n"
    ) if absolute else (
        "    push %cs\n"
        "    pop %ds\n"
        "    push %cs\n"
        "    pop %es\n"
        "    cld\n"
        "    mov $0x8000, %si\n"
        "    mov $snapshot+32, %di\n"
        f"    mov ${ARENA}, %cx\n"
        "    rep movsb\n"
    )
    return f""".code16
.global _start
_start:
    push %cs
    pop %ds
    push %cs
    pop %es
    cli
    push %cs
    pop %ss
    mov $0xeff0, %sp
    sti
    cld
    mov $input_name, %dx
    mov $0x3d00, %ax
    int $0x21
    jc failed
    mov %ax, input_handle
    mov $output_name, %dx
    xor %cx, %cx
    mov $0x3c00, %ax
    int $0x21
    jc failed
    mov %ax, output_handle
{data_segment_setup}next_case:
{segment_reset}    cld
    mov $0xeff0, %sp
    mov input_handle, %bx
    mov $input, %dx
    mov ${CASE_BYTES}, %cx
    mov $0x3f00, %ax
    int $0x21
    jc failed
    or %ax, %ax
    jz finished
    cmp ${CASE_BYTES}, %ax
    jne failed
{arena_copy_in}    mov $input+8, %si
    mov $0x8000, %di
    mov ${ARENA}, %cx
    rep movsb
    movw $0x1357, %ss:0xeff0
    movw $0x2468, %ss:0xeff2
{code_memory_setup}{absolute_memory_setup}{_assembly_stack_setup(fixture_data)}
    mov %sp, %ax
    sub ${return_bytes}, %ax
    mov %ax, snapshot+14
    mov $0x{FIXTURE_BP:x}, %bp
{register_lines}
    mov input+8, %ax
    or $0x202, %ax
    push %ax
    popf
    mov input+{ax_source * 2}, %ax
{input_ax_store}{data_segment_set}    {call_prefix}
    call original
    pushf
    popw snapshot+24
    add ${caller_cleanup}, %sp
{data_segment_restore}    mov %ax, snapshot
    mov %bx, snapshot+2
    mov %cx, snapshot+4
    mov %dx, snapshot+6
    mov %si, snapshot+8
    mov %di, snapshot+10
    mov %bp, snapshot+12
    mov %sp, snapshot+16
    mov %ds, snapshot+18
    mov %es, snapshot+20
    mov %ss, snapshot+22
    mov %ss:0xeff0, %ax
    mov %ax, snapshot+26
    mov %ss:0xeff2, %ax
    mov %ax, snapshot+28
    mov %cs, %ax
    mov %ax, snapshot+30
{arena_copy_out}    mov output_handle, %bx
    mov $snapshot, %dx
    mov ${RECORD_BYTES}, %cx
    mov $0x4000, %ax
    int $0x21
    jc failed
    cmp ${RECORD_BYTES}, %ax
    jne failed
    jmp next_case
finished:
    mov output_handle, %bx
    mov $0x3e00, %ax
    int $0x21
    jc failed
    mov $0x4c00, %ax
    int $0x21
failed:
    mov $0x4c01, %ax
    int $0x21
input_name: .asciz "CASES.BIN"
output_name: .asciz "TRACE.BIN"
input_handle: .word 0
output_handle: .word 0
{data_segment_label}original:
{raw_block}
input: .space {CASE_BYTES}
snapshot: .space {RECORD_BYTES}
"""


def _stack_words(values: list[tuple[int, str]]) -> list[int]:
    pushed: list[int] = []
    for value, type_name in reversed(values):
        if type_name in _POINTERS:
            pushed.extend((HOST_SEGMENT, value & 0xffff))
        elif type_name == "longint":
            pushed.extend(((value >> 16) & 0xffff, value & 0xffff))
        else:
            pushed.append(value & 0xffff)
    return list(reversed(pushed))


def _symbolic_word(index: int, mask: int | None = None) -> str:
    if index < 4:
        expression = f"LongInt(input[{index}])"
    else:
        offset = (index - 4) * 2
        expression = (
            f"(LongInt(Word(arena[{offset}])) or "
            f"(LongInt(Word(arena[{offset + 1}])) shl 8))"
        )
    if mask is not None:
        expression = f"({expression} and ${mask:x})"
    return f"Word({expression} and $ffff)"


def _symbolic_argument_words(fixture_data: dict[str, Any]) -> list[str]:
    expressions: list[str] = []
    index = 0
    for arg in fixture_data["params"]:
        type_name = arg["type"]
        mask = fixture_data.get("argument_masks", {}).get(str(index))
        mask_value = int(mask, 0) if mask is not None else None
        if type_name in _POINTERS or type_name == "longint":
            expressions.append(_symbolic_word(index, mask_value))
            expressions.append(_symbolic_word(index + 1))
            index += 2
        else:
            expressions.append(_symbolic_word(index, mask_value))
            index += 1
    return expressions


def _assembly_stack_setup(fixture_data: dict[str, Any]) -> str:
    words: list[tuple[int | None, int | None, bool]] = []
    index = 0
    for arg in fixture_data["params"]:
        type_name = arg["type"]
        mask_text = fixture_data.get("argument_masks", {}).get(str(index))
        mask = int(mask_text, 0) if mask_text is not None else None
        if type_name in _POINTERS:
            # Far-pointer ABI (see FUN_1ec2_0000 asm): the offset word sits at
            # the lower stack address ([BP+8]/[BP+0xc]) and the segment at the
            # higher ([BP+0xa]/[BP+0xe]).  The offset is sourced from the same
            # argument word the candidate dereferences (index + 1); the segment
            # word is overwritten with the host segment constant below.
            words.extend(((index + 1, mask, False), (None, None, True)))
            index += 2
        elif type_name == "longint":
            words.extend(((index, mask, False), (index + 1, None, False)))
            index += 2
        else:
            words.append((index, mask, False))
            index += 1
    memory_words = words
    stack_base = 0xeff0 - len(memory_words) * 2
    lines = [f"    mov ${stack_base:#x}, %sp"]
    for word_index, (source, mask, segment) in enumerate(memory_words):
        address = stack_base + word_index * 2
        if segment:
            lines.append(f"    movw ${_fixture_host_segment(fixture_data)}, %ss:0x{address:x}")
            continue
        assert source is not None
        if source < 4:
            source_offset = source * 2
        else:
            source_offset = 8 + (source - 4) * 2
        lines.append(f"    mov input+{source_offset}, %ax")
        if mask is not None:
            lines.append(f"    and ${mask:#x}, %ax")
        lines.append(f"    mov %ax, %ss:0x{address:x}")
    return "\n".join(lines)


def _symbolic_stack_words(fixture_data: dict[str, Any]) -> list[str]:
    expressions = _symbolic_argument_words(fixture_data)
    pushed: list[str] = []
    param_index = 0
    for arg in reversed(fixture_data["params"]):
        type_name = arg["type"]
        if type_name in _POINTERS:
            pushed.extend((str(_fixture_host_segment(fixture_data)), expressions[param_index + 1]))
            param_index += 2
        elif type_name == "longint":
            pushed.extend((expressions[param_index], expressions[param_index + 1]))
            param_index += 2
        else:
            pushed.append(expressions[param_index])
            param_index += 1
    return list(reversed(pushed))


def program(fixture_data: dict[str, Any]) -> str:
    host_segment = _fixture_host_segment(fixture_data)
    word_expressions = _symbolic_argument_words(fixture_data)
    arg_vars = "\n".join(
        f"  arg_{index}: Word;" for index in range(len(word_expressions))
    )
    arg_assignments = "\n".join(
        f"  arg_{index} := {expression};"
        for index, expression in enumerate(word_expressions)
    )
    call_expressions: list[str] = []
    word_index = 0
    for arg in fixture_data["params"]:
        type_name = arg["type"]
        if type_name in _POINTERS:
            call_expressions.append(f"@arena[arg_{word_index + 1} - $8000]")
            word_index += 2
        elif type_name == "longint":
            call_expressions.append(
                f"LongInt((LongInt(arg_{word_index + 1}) shl 16) or arg_{word_index})"
            )
            word_index += 2
        else:
            call_expressions.append(_call_arg(f"arg_{word_index}", type_name))
            word_index += 1
    args = ", ".join(call_expressions)
    call = f"{fixture_data['name']}({args});" if args else f"{fixture_data['name']};"
    if fixture_data["kind"] == "function":
        call = f"contractResult := LongInt({fixture_data['name']}({args}));"
    return_bytes = 2 if fixture_data["near"] else 4
    register_sources = {"AX": 0, "BX": 1, "CX": 2, "DX": 3, "SI": 1, "DI": 2}
    register_sources.update(fixture_data.get("register_inputs", {}))
    register_lines = " ".join(
        f"Register{name} := input[{register_sources[name]}];"
        for name in ("AX", "BX", "CX", "DX", "SI", "DI")
    )
    arena_base = "$0" if fixture_data.get("absolute_memory") else "$8000"
    words = _symbolic_stack_words(fixture_data)
    stack_writes = "\n".join(
        f"  RealModeMemory[(LongInt(${host_segment:x}) shl 4) + entry + {return_bytes} + {offset * 2}] := Byte(arg_{offset});\n"
        f"  RealModeMemory[(LongInt(${host_segment:x}) shl 4) + entry + {return_bytes} + {offset * 2} + 1] := Byte(arg_{offset} shr 8);"
        for offset, _ in enumerate(words)
    )
    # Mirror the original harness's per-case stack sentinels (movw $0x1357,
    # %ss:0xeff0 / movw $0x2468, %ss:0xeff2): a routine that reads the word
    # above its cleaned arguments (e.g. FUN_24dd_40d6's LES DI,[BX+6]) must
    # observe the same values on both sides of the comparison.
    sentinel_writes = "\n".join(
        f"  RealModeMemory[(LongInt(${host_segment:x}) shl 4) + ${address:x}] := ${value & 0xff:x};\n"
        f"  RealModeMemory[(LongInt(${host_segment:x}) shl 4) + ${address:x} + 1] := ${(value >> 8) & 0xff:x};"
        for address, value in ((0xEFF0, 0x1357), (0xEFF2, 0x2468))
    )
    if sentinel_writes:
        sentinel_writes += "\n"
    code_memory_writes = "\n".join(
        f"  for i := 0 to {window['byte_count'] - 1} do\n"
        f"    RealModeMemory[(LongInt(${host_segment:x}) shl 4) + "
        f"{window['code_offset']} + i] := arena[{window['arena_offset']} + i];"
        for window in fixture_data.get("code_memory_windows", [])
    )
    absolute_memory_setup = "\n".join(
        f"  RealModeMemory[(LongInt(${host_segment:x}) shl 4) + ${address:x}] := Byte(input[{index % 8}]);\n"
        f"  RealModeMemory[(LongInt(${host_segment:x}) shl 4) + ${address:x} + 1] := Byte(input[{index % 8}] shr 8);"
        for index, address in enumerate(fixture_data.get("absolute_memory_words", []))
    )
    if absolute_memory_setup:
        absolute_memory_setup += "\n"
    if code_memory_writes:
        code_memory_writes += "\n"
    if stack_writes:
        stack_writes += "\n"
    # Mirror the original harness's per-case ``input`` record and the previous
    # case's ``snapshot`` record.  Both blocks live in the COM image (linked at
    # 0x100), so a routine that dereferences ES:[w1+6k] can observe real bytes
    # there instead of the zeros an arena-only probe would present.  Offsets are
    # supplied by compile_candidate from the assembled harness layout; when
    # absent (absolute fixtures, or callers that build a fixture by hand) the
    # mirror is skipped and the probe behaves exactly as before.
    input_mirror = ""
    snapshot_mirror = ""
    input_offset = fixture_data.get("input_offset")
    snapshot_offset = fixture_data.get("snapshot_offset")
    if input_offset is not None and snapshot_offset is not None:
        base = f"(LongInt(${host_segment:x}) shl 4)"
        mirror_lines: list[str] = []
        for index in range(4):
            mirror_lines.append(
                f"  RealModeMemory[{base} + ${input_offset + 2 * index:x}] := "
                f"Byte(input[{index}]);"
            )
            mirror_lines.append(
                f"  RealModeMemory[{base} + ${input_offset + 2 * index + 1:x}] := "
                f"Byte(input[{index}] shr 8);"
            )
        mirror_lines.append(
            f"  for i := 0 to {ARENA - 1} do\n"
            f"    RealModeMemory[{base} + ${input_offset + 8:x} + i] := arena[i];"
        )
        input_mirror = "\n".join(mirror_lines) + "\n"
        snapshot_lines: list[str] = []
        for index in range(16):
            snapshot_lines.append(
                f"  RealModeMemory[{base} + ${snapshot_offset + 2 * index:x}] := "
                f"Byte(row[{index}]);"
            )
            snapshot_lines.append(
                f"  RealModeMemory[{base} + ${snapshot_offset + 2 * index + 1:x}] := "
                f"Byte(row[{index}] shr 8);"
            )
        snapshot_lines.append(
            f"  for i := 0 to {ARENA - 1} do\n"
            f"    RealModeMemory[{base} + ${snapshot_offset + 32:x} + i] := arena[i];"
        )
        snapshot_mirror = "\n".join(snapshot_lines) + "\n"
    # Modeled DOS handle state at routine-call time for this case: 0..2
    # console, 3..4 reserved devices, 5 read-only input, 6 write-only output;
    # >=7 stay unopened.  Positions mirror the harness (input read one case
    # ahead, output not yet written for the current case).  FileSize on the
    # record-size-1 input file yields the byte size for lseek end-relative.
    handle_init = (
        "    for i := 0 to 6 do\n"
        "    begin\n"
        "      DosHandleOpen[i] := False;\n"
        "      DosHandleWritable[i] := False;\n"
        "      DosHandlePosition[i] := 0;\n"
        "      DosHandleSize[i] := 0;\n"
        "    end;\n"
        "    DosHandleOpen[0] := True; DosHandleWritable[0] := True;\n"
        "    DosHandleOpen[1] := True; DosHandleWritable[1] := True;\n"
        "    DosHandleOpen[2] := True; DosHandleWritable[2] := True;\n"
        "    DosHandleOpen[3] := True; DosHandleWritable[3] := True;\n"
        "    DosHandleOpen[4] := True; DosHandleWritable[4] := True;\n"
        "    DosHandleOpen[5] := True;\n"
        f"    DosHandlePosition[5] := (emuCase + 1) * {CASE_BYTES};\n"
        "    DosHandleSize[5] := FileSize(inputFile);\n"
        "    DosHandleOpen[6] := True; DosHandleWritable[6] := True;\n"
        f"    DosHandlePosition[6] := emuCase * {RECORD_BYTES};\n"
        f"    DosHandleSize[6] := emuCase * {RECORD_BYTES};\n"
    )
    return f"""program ContractTrial;
uses LieroRuntime;
{{$I candidate.inc}}
    var arena: array[0..4095] of Byte;
    input: array[0..7] of Word; row: array[0..15] of Word;
    inputFile, outputFile: file; transferred: LongInt;
    entry: Word; contractResult: LongInt; flagsWord: Word; i: Word;
    emuCase: LongInt;
{arg_vars}
begin
  if SizeOf(Integer) <> 2 then Halt(1);
  Assign(inputFile, 'CASES.BIN'); Reset(inputFile, 1);
  Assign(outputFile, 'PASCAL.BIN'); Rewrite(outputFile, 1);
  emuCase := 0;
  while not Eof(inputFile) do
  begin
    BlockRead(inputFile, input, 8, transferred);
    if transferred <> 8 then Halt(2);
    BlockRead(inputFile, arena, 4096, transferred);
    if transferred <> 4096 then Halt(3);
    entry := $eff0 - {len(words) * 2} - {return_bytes};
    {register_lines}
    flagsWord := Word(arena[0]) or (Word(arena[1]) shl 8);
    RegisterFlagsWord := flagsWord or $202;
    RegisterParityFlag := (RegisterFlagsWord and $4) <> 0;
    RegisterSP := entry; RegisterBP := ${FIXTURE_BP:x};
    RegisterDS := ${host_segment:x}; RegisterES := ${host_segment:x}; RegisterSS := ${host_segment:x};
    for i := 0 to 4095 do
      RealModeMemory[(LongInt(${host_segment:x}) shl 4) + {arena_base} + i] := arena[i];
{arg_assignments}{sentinel_writes}{code_memory_writes}{absolute_memory_setup}{stack_writes}{input_mirror}
    flagsWord := Word(arena[0]) or (Word(arena[1]) shl 8);
    RegisterCarryFlag := (flagsWord and 1) <> 0;
    RegisterZeroFlag := (flagsWord and $40) <> 0;
    RegisterDirectionFlag := (flagsWord and $400) <> 0;
    RegisterSignFlag := (flagsWord and $80) <> 0;
    RegisterOverflowFlag := (flagsWord and $800) <> 0;
{handle_init}    {call}
    for i := 0 to 4095 do
      arena[i] := RealModeMemory[(LongInt(${host_segment:x}) shl 4) + {arena_base} + i];
    row[0] := RegisterAX; row[1] := RegisterBX; row[2] := RegisterCX;
    row[3] := RegisterDX; row[4] := RegisterSI; row[5] := RegisterDI;
    row[6] := RegisterBP; row[7] := entry; row[8] := RegisterSP;
    row[9] := RegisterDS; row[10] := RegisterES; row[11] := RegisterSS;
    row[12] := Word(RegisterCarryFlag) + Word(RegisterZeroFlag) * $40 +
      Word(RegisterDirectionFlag) * $400;
    row[13] := $1357; row[14] := $2468; row[15] := ${host_segment:x};
{snapshot_mirror}    BlockWrite(outputFile, row, 32, transferred);
    if transferred <> 32 then Halt(4);
    BlockWrite(outputFile, arena, 4096, transferred);
    if transferred <> 4096 then Halt(5);
    emuCase := emuCase + 1;
  end;
  Close(inputFile); Close(outputFile);
end.
"""


def _harness_mirror_offsets(
    fixture_data: dict[str, Any], workdir: pathlib.Path
) -> tuple[int, int]:
    """Return the ``(input, snapshot)`` DS offsets of the assembled harness.

    The COM image is linked at 0x100, so the trailing ``input`` (case record)
    and ``snapshot`` (previous-case record) blocks sit at DS offset
    ``0x100 + image_offset``.  Mirroring them in the candidate probe keeps
    routines that dereference ``ES:[w1+6k]`` in those blocks observing the same
    bytes the original harness presents instead of zeros.
    """
    (workdir / "harness.S").write_text(harness(fixture_data))
    image = assemble_probe(workdir / "harness.S", workdir)
    return (
        0x100 + len(image) - CASE_BYTES - RECORD_BYTES,
        0x100 + len(image) - RECORD_BYTES,
    )


def compile_candidate(
    root: pathlib.Path,
    output: pathlib.Path,
    fixture_data: dict[str, Any],
    source: str,
) -> dict:
    output.mkdir(parents=True, exist_ok=False)
    (output / "candidate.inc").write_text(source)
    if not fixture_data.get("absolute_memory"):
        input_offset, snapshot_offset = _harness_mirror_offsets(fixture_data, output)
        fixture_data = {
            **fixture_data,
            "input_offset": input_offset,
            "snapshot_offset": snapshot_offset,
        }
    (output / "probe.pas").write_text(program(fixture_data))
    command = [
        "fpc",
        "-Mtp",
        "-Cr",
        f"-Fu{root.resolve() / 'targets/liero/src'}",
        "-FU.",
        "probe.pas",
    ]
    result = subprocess.run(
        command, cwd=output, capture_output=True, timeout=30, check=False
    )
    (output / "compile.log").write_bytes(result.stdout + result.stderr)
    return {
        "status": "passed" if result.returncode == 0 else "compile-failed",
        "returncode": result.returncode,
    }


def original(
    output: pathlib.Path,
    fixture_data: dict[str, Any],
    inputs: list[bytes],
) -> dict:
    output.mkdir(parents=True, exist_ok=False)
    (output / "harness.S").write_text(harness(fixture_data))
    image = assemble_probe(output / "harness.S", output)
    raw = bytes.fromhex(fixture_data["bytes"])
    if not fixture_data.get("raw_asm") and image.count(raw) != 1:
        raise ValueError("contract-original routine bytes missing or duplicated")
    if len(image) + 0x100 >= 0x6000:
        raise ValueError("contract-original harness overlaps protected arena")
    (output / "PROBE.COM").write_bytes(image)
    (output / "CASES.BIN").write_bytes(b"".join(inputs))
    run_dosbox(output)
    trace = (output / "TRACE.BIN").read_bytes()
    if len(trace) != len(inputs) * RECORD_BYTES:
        raise ValueError("contract-original trace has wrong length")
    result = {"status": "passed", "cases": len(inputs)}
    pilot.save(output / "result.json", result)
    return result


def run_candidate(
    output: pathlib.Path,
    fixture_data: dict[str, Any],
    inputs: list[bytes],
    original_trace: bytes,
) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    (output / "CASES.BIN").write_bytes(b"".join(inputs))
    try:
        result = subprocess.run(
            [str(output / "probe")],
            cwd=output,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        (output / "runtime.log").write_bytes((error.stdout or b"") + (error.stderr or b""))
        return {"status": "runtime-timeout"}
    (output / "runtime.log").write_bytes(result.stdout + result.stderr)
    if result.returncode:
        return {"status": "runtime-failed", "returncode": result.returncode}
    trace = (output / "PASCAL.BIN").read_bytes()
    flag_mask = fixture_data.get("flag_mask", 0x441)
    if isinstance(flag_mask, str):
        flag_mask = int(flag_mask, 0)
    return compare(original_trace, trace, flag_mask=int(flag_mask))


def compare(original_trace: bytes, candidate_trace: bytes, flag_mask: int = 0x441) -> dict:
    if len(original_trace) != len(candidate_trace) or len(original_trace) % RECORD_BYTES:
        raise ValueError("partial or extra contract-oracle output")
    checked = (0, 2, 4, 6, 8, 10, 12, 14, 24, 26, 28)
    failures = []
    count = len(original_trace) // RECORD_BYTES
    for index in range(count):
        start = index * RECORD_BYTES
        original = bytearray(original_trace[start:start + RECORD_BYTES])
        candidate = bytearray(candidate_trace[start:start + RECORD_BYTES])
        differences = []
        for offset in checked:
            if offset == 24:
                mask = flag_mask
                left = struct.unpack_from("<H", original, offset)[0] & mask
                right = struct.unpack_from("<H", candidate, offset)[0] & mask
                if left != right:
                    differences.append(offset)
            elif original[offset:offset + 2] != candidate[offset:offset + 2]:
                differences.append(offset)
        if original[14:16] != candidate[16:18]:
            differences.append(16)
        if original[32:] != candidate[32:]:
            differences.append(32)
        if differences:
            failures.append({"case": index, "first_different_bytes": differences[:12]})
    return {
        "status": "failed" if failures else "passed",
        "cases": count,
        "matches": count - len(failures),
        "failures": failures,
    }


def run(
    root: pathlib.Path,
    output: pathlib.Path,
    source_path: pathlib.Path,
    routine: str,
    suites: tuple[str, ...] = ("training", "terminal"),
) -> dict:
    root_path = pathlib.Path(root)
    source = pathlib.Path(source_path).read_text()
    fixture_data = fixture(root_path, "liero", routine)
    output = pathlib.Path(output)
    output.mkdir(parents=True, exist_ok=False)
    result: dict[str, Any] = {
        "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "source_path": str(pathlib.Path(source_path).resolve()),
        "compile": {"status": "pending"},
        "suites": {},
    }
    pilot.save(output / "freeze.json", {
        "routine": routine,
        "source_sha256": result["source_sha256"],
        "fixture_sha256": fixture_data["bytes_sha256"],
        "corpora": {suite: corpus_hash(fixture_data, suite) for suite in suites},
        "policy": "training first, terminal once only if training passes",
        "budget": "no model requests, no repair, no source promotion",
    })
    pilot.save(output / "result.json", result)
    result["compile"] = compile_candidate(
        root_path, output / "candidate", fixture_data, source
    )
    pilot.save(output / "result.json", result)
    if result["compile"]["status"] != "passed":
        return result
    for suite in suites:
        inputs = cases(fixture_data, suite)
        original_dir = output / f"original-{suite}"
        original_result = original(original_dir, fixture_data, inputs)
        original_trace = (original_dir / "TRACE.BIN").read_bytes()
        candidate_dir = output / f"candidate-{suite}"
        candidate_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(output / "candidate" / "probe", candidate_dir / "probe")
        candidate_result = run_candidate(
            candidate_dir, fixture_data, inputs, original_trace
        )
        result["suites"][suite] = {
            "original": original_result,
            "candidate": candidate_result,
        }
        pilot.save(output / "result.json", result)
        if suite == "training" and candidate_result["status"] != "passed":
            break
    return result


def run_training(
    root: pathlib.Path,
    output: pathlib.Path,
    source_path: pathlib.Path,
    routine: str,
) -> dict:
    return run(root, output, source_path, routine, suites=("training",))
