"""Tests for decomp/contract-derived original-trace fixtures."""

from __future__ import annotations

import pathlib
import struct

from engine import contract_oracle as oracle
from engine import oracle_gate, routine_contract, target_packet

REPO = pathlib.Path(__file__).resolve().parent.parent


def test_fixture_derives_safe_contract_leaf():
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_04dc")
    assert fixture["declaration"] == "function FUN_24dd_04dc: Longint;"
    assert fixture["kind"] == "function"
    assert fixture["params"] == []
    assert fixture["near"] is True
    assert fixture["cleanup"] == 0
    evidence = target_packet.evidence_for_routine(REPO, "liero", "FUN_24dd_04dc")
    assert fixture["bytes"] == evidence["bytes"]["hex"]
    assert oracle.supported(REPO, "liero", "FUN_24dd_04dc") is True
    harness = oracle.program(fixture)
    assert "input: array[0..7] of Word" in harness
    assert "flagsWord := Word(arena[0]) or (Word(arena[1]) shl 8);" in harness
    assert "RegisterFlagsWord := flagsWord or $202;" in harness


def test_composed_fixture_attaches_proposed_capability_rules(monkeypatch):
    seen = []

    def capture(evidence):
        seen.append(evidence)
        return True

    monkeypatch.setattr(oracle.asm_emulator, "supported", capture)
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_4654")
    assert fixture["declaration_source"] == "derived-composed"
    assert seen and seen[-1]["capability_rules"]


def test_derived_declaration_infers_signed_word_result():
    declaration = routine_contract.derived_declaration(
        REPO / "targets/liero", "FUN_1ec2_086b"
    )
    assert declaration == (
        "function FUN_1ec2_086b(param_1: Word; param_2: Integer): Word;"
    )


def test_derived_declaration_infers_word_result_from_absolute_xchg(tmp_path):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (asm_dir / "FN.s").write_text(
        "1000:0000  XOR AX,AX\n"
        "1000:0002  XCHG word ptr [0x6410],AX\n"
        "1000:0007  RETF\n"
    )
    assert routine_contract.derived_declaration(target, "FN") == (
        "function FN: Word;"
    )


def test_harness_loads_arguments_from_current_case():
    harness = oracle.harness(oracle.fixture(REPO, "liero", "FUN_1ec2_086b"))
    assert "mov input+0, %ax" in harness
    assert "mov input+2, %ax" in harness
    assert "mov %ax, %ss:0xefec" in harness
    assert "mov %ax, %ss:0xefee" in harness


def test_harness_resets_segment_registers_for_each_case():
    text = oracle.harness(oracle.fixture(REPO, "liero", "FUN_24dd_3f86"))
    assert (
        "next_case:\n"
        "    push %cs\n"
        "    pop %ds\n"
        "    push %cs\n"
        "    pop %es\n"
    ) in text


def test_program_assigns_arguments_before_stack_writes():
    text = oracle.program(oracle.fixture(REPO, "liero", "FUN_1ec2_086b"))
    assert text.index("arg_0 := ") < text.index(
        "RealModeMemory[(LongInt($191) shl 4) + entry"
    )


def test_program_mirrors_original_stack_sentinels():
    text = oracle.program(oracle.fixture(REPO, "liero", "FUN_1ec2_086b"))
    for literal in (
        "RealModeMemory[(LongInt($191) shl 4) + $eff0] := $57;",
        "RealModeMemory[(LongInt($191) shl 4) + $eff0 + 1] := $13;",
        "RealModeMemory[(LongInt($191) shl 4) + $eff2] := $68;",
        "RealModeMemory[(LongInt($191) shl 4) + $eff2 + 1] := $24;",
    ):
        assert literal in text
    # sentinels must precede the stack argument writes (original harness order:
    # sentinels first, then code/absolute/stack setup)
    assert text.index("shl 4) + $eff0]") < text.index("shl 4) + entry + 2")


def test_harness_restores_segments_before_arena_copy_out():
    text = oracle.harness(oracle.fixture(REPO, "liero", "FUN_24dd_3f86"))
    assert (
        "    push %cs\n"
        "    pop %ds\n"
        "    push %cs\n"
        "    pop %es\n"
        "    cld\n"
        "    mov $0x8000, %si\n"
    ) in text


def test_program_passes_longint_words_in_stack_order():
    text = oracle.program(oracle.fixture(REPO, "liero", "FUN_24dd_3f86"))
    assert (
        "FUN_24dd_3f86(LongInt((LongInt(arg_1) shl 16) or arg_0), "
        "LongInt((LongInt(arg_3) shl 16) or arg_2));"
    ) in text


def test_absolute_harness_maps_arena_into_data_segment():
    fixture = {
        "bytes": "c3",
        "params": [],
        "near": True,
        "cleanup": 0,
        "args_bytes": 0,
        "absolute_memory": True,
        "absolute_memory_words": [0x6410],
    }
    text = oracle.harness(fixture)
    assert "mov $0x48, %ah" in text
    assert f"mov $0x{oracle.ABSOLUTE_HOST_SEGMENT:x}, data_segment" in text
    assert "mov data_segment, %ax" in text
    assert "xor %di, %di" in text
    assert "mov $0x8000, %di" in text
    fixture["absolute_memory"] = False
    plain = oracle.harness(fixture)
    assert "data_segment" not in plain


def test_unsafe_contract_routine_is_not_supported():
    assert oracle.supported(REPO, "liero", "FUN_24dd_010f") is False


def test_reviewed_external_exit_fixture_is_supported(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "demo"
    (target / "config").mkdir(parents=True)
    (target / "asm").mkdir()
    (target / "decomp").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {"FN": {"declaration": "procedure FN;"}}}'
    )
    (target / "decomp" / "FN.c").write_text("void FN(void) {}\n")
    (target / "asm" / "FN.s").write_text(
        "1000:0000  CMP AX,0X1\n"
        "1000:0003  JZ 0X2000:0010\n"
        "1000:0005  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "3d01007502c3"}},
    )

    fixture = oracle.fixture(tmp_path, "demo", "FN")

    assert fixture["declaration_source"] == "reviewed"
    assert oracle.supported(tmp_path, "demo", "FN") is True


def test_cases_are_frozen_and_bounded():
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_04dc")
    first = oracle.cases(fixture, "training")
    second = oracle.cases(fixture, "training")
    assert first == second
    assert len(first) == 56
    assert all(len(item) == oracle.CASE_BYTES for item in first)
    assert oracle.cases(fixture, "terminal") != first


def test_compare_normalizes_segments_and_unsupported_flags():
    row = bytearray(oracle.RECORD_BYTES)
    struct.pack_into("<H", row, 0, 0x1234)
    struct.pack_into("<H", row, 24, 0x8001)
    struct.pack_into("<H", row, 30, 0x24DD)
    candidate = bytearray(row)
    struct.pack_into("<H", candidate, 24, 0x0001)
    struct.pack_into("<H", candidate, 30, 0x2000)
    result = oracle.compare(bytes(row), bytes(candidate))
    assert result == {"status": "passed", "cases": 1, "matches": 1, "failures": []}

    struct.pack_into("<H", candidate, 0, 0x1235)
    result = oracle.compare(bytes(row), bytes(candidate))
    assert result["status"] == "failed"
    assert result["failures"][0]["first_different_bytes"] == [0]


def test_compare_honors_scoped_flag_mask():
    row = bytearray(oracle.RECORD_BYTES)
    struct.pack_into("<H", row, 24, 0x0841)
    candidate = bytearray(row)
    struct.pack_into("<H", candidate, 24, 0x0001)
    assert oracle.compare(bytes(row), bytes(candidate))["failures"][0]["first_different_bytes"] == [24]
    result = oracle.compare(bytes(row), bytes(candidate), flag_mask=0)
    assert result == {"status": "passed", "cases": 1, "matches": 1, "failures": []}


def test_fixture_propagates_contract_scoping():
    scoped = oracle.fixture(REPO, "liero", "FUN_24dd_3e95")
    assert scoped["flag_mask"] == "0x0"
    registered = oracle.fixture(REPO, "liero", "FUN_24dd_23c0")
    assert registered["register_inputs"] == {"SI": 0}


def test_argument_masks_are_applied_before_projection():
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_4905")
    data = struct.pack("<4H", 0xFFFF, 0xFFFF, 0x8200, 0) + bytes(oracle.CASE_BYTES - 8)
    values = oracle._argument_values(fixture, data)
    assert values == [(0xFFFF, "byte"), (0x3F, "word"), (0x8200, "pointer")]


def test_derived_absolute_fixture_masks_index_registers(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text(
        "1000:0000  MOV SI,0X5DC\n"
        "1000:0003  MOV CX,0X6\n"
        "1000:0006  MOVSW.REP ES:DI,SI\n"
        "1000:0008  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["absolute_memory"] is True
    assert fixture["flag_mask"] == 0
    assert fixture["register_masks"] == {"1": "0x0fff", "2": "0x0fff"}
    words = struct.unpack_from("<4H", oracle.cases(fixture, "training")[0])
    assert words[1] <= 0x0FFF
    assert words[2] <= 0x0FFF


def test_derived_string_fixture_keeps_destination_in_arena(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text(
        "1000:0000  MOV AX,0X10\n"
        "1000:0003  STOSW ES:DI\n"
        "1000:0004  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["absolute_memory"] is False
    assert fixture["register_masks"] == {"2": "0x0fff"}
    assert fixture["register_bases"] == {"2": "0x8000"}
    words = struct.unpack_from("<4H", oracle.cases(fixture, "training")[0])
    assert 0x8000 <= words[2] <= 0x8FFF


def test_derived_far_pointer_source_words_detects_lds_read_source():
    # Family 1 (BX frame): LODS* (into AL/AX) and MOV reg,[SI] (into a general
    # register) read DS:SI into registers the compared trace observes, so the
    # frame words LDS SI assembles DS:SI from must point into the owned arena.
    # [BX+disp] is word (disp - 4) // 2 (the four-byte far return address occupies
    # [BX+0..3]).  MOVS*/STOS* alone do not trigger family 1: their source content
    # flows to the unobserved destination, so constraining it would needlessly
    # narrow the corpus.  (Family 2 - a BP-frame REP MOVS* whose buffer is read
    # back - is pinned by test_..._bp_string_source below.)
    assert oracle._derived_far_pointer_source_words(
        ["CLD", "LDS SI,SS:[BX + 0XA]", "LODSB SI", "RETF 0XA"], False
    ) == [(3, 4)]
    # No register read of the source (no LODS*, no MOV reg,[SI]) -> the source
    # content flows only to the unobserved destination; leave the corpus alone.
    assert oracle._derived_far_pointer_source_words(
        ["LDS SI,SS:[BX + 0XA]", "MOVSB.REP ES:DI,SI", "RETF 0XA"], False
    ) == []
    # MOV reg,[SI] reads DS:SI into a compared general register (the FUN_24dd_3ed3
    # pattern: MOV AL,BYTE PTR [SI] ahead of a MOVSB), so it triggers too.
    assert oracle._derived_far_pointer_source_words(
        ["LDS SI,SS:[BX + 0X8]", "MOV AL,BYTE PTR [SI]",
         "MOVSB.REP ES:DI,SI", "RETF 0X8"], False
    ) == [(2, 3)]
    # LODS* with no LDS SI load -> nothing to constrain.
    assert oracle._derived_far_pointer_source_words(["LODSB SI", "RETF 0XA"], False) == []
    # Decimal displacement form is accepted too.
    assert oracle._derived_far_pointer_source_words(
        ["LDS SI,SS:[BX + 6]", "LODSW SI", "RETF 0XA"], False
    ) == [(1, 2)]


def test_derived_far_pointer_source_words_bp_string_source():
    # Family 2 (BP frame): REP MOVS* copies DS:SI into a frame buffer addressed by
    # LEA DI,[BP±disp]; when the routine reads that buffer back through BP-relative
    # addressing the copied source content reaches observed state, so the LDS
    # SI,[BP+disp] source words must be constrained (the FUN_1ec2_0734 pattern).
    # Far frame: [BP+2]=retaddr, [BP+4]=CS, word 0 at [BP+6] -> (disp - 6) // 2.
    assert oracle._derived_far_pointer_source_words(
        ["LEA DI,[BP + 0XFF00]", "LDS SI,[BP + 0XC]", "MOV CX,0X100",
         "MOVSB.REP ES:DI,SI", "CMP BYTE PTR [BP + DI + 0XFF00],0X0", "RETF 0XE"],
        False,
    ) == [(3, 4)]
    # Near frame: word 0 at [BP+4] -> (disp - 4) // 2; MOV reg,[BP+DI+disp] is the
    # read-back form.  [BP+0x8] is word 2 -> pair (2, 3).
    assert oracle._derived_far_pointer_source_words(
        ["LEA DI,[BP + 0XFD00]", "LDS SI,[BP + 0X8]", "MOVSB.REP ES:DI,SI",
         "MOV AL,BYTE PTR [BP + DI + 0XFD00]", "RET 0X6"],
        True,
    ) == [(2, 3)]
    # MOVS* whose destination is never read back -> content unobserved, no constraint.
    assert oracle._derived_far_pointer_source_words(
        ["LEA DI,[BP + 0XFF00]", "LDS SI,[BP + 0XC]", "MOVSB.REP ES:DI,SI",
         "RETF 0XE"],
        False,
    ) == []
    # A BP read that happens only BEFORE the copy does not observe the copied
    # content -> no constraint.
    assert oracle._derived_far_pointer_source_words(
        ["CMP BYTE PTR [BP + 0X6],0X0", "LEA DI,[BP + 0XFF00]",
         "LDS SI,[BP + 0XC]", "MOVSB.REP ES:DI,SI", "RETF 0XE"],
        False,
    ) == []
    # [BP+0x4] is the CS slot in a far frame -> word index -1, skipped (not a
    # parameter word), so no pair is produced.
    assert oracle._derived_far_pointer_source_words(
        ["LEA DI,[BP + 0XFF00]", "LDS SI,[BP + 0X4]", "MOVSB.REP ES:DI,SI",
         "CMP BYTE PTR [BP + DI + 0XFF00],0X0", "RETF 0XE"],
        False,
    ) == []


def test_derived_fixture_constrains_lds_read_source_into_arena(tmp_path, monkeypatch):
    # Regression pin for FUN_24dd_3eaf: a derived routine that assembles the
    # DS:SI read source from Word-parameter frame words (LDS SI,[BX+disp]) and
    # reads it with LODSB must constrain those words into the owned arena, so
    # the candidate's modelled memory matches the original on the observed read.
    # Left free, the original reads non-zero residue from unmodelled physical
    # memory while the candidate's zero-initialised memory reads 0, diverging on
    # the compared AX/SI/DI.
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text(
        "1000:0000  CLD\n"
        "1000:0001  MOV BX,SP\n"
        "1000:0002  MOV DX,DS\n"
        "1000:0003  LDS SI,SS:[BX + 0XA]\n"
        "1000:0007  LODSB SI\n"
        "1000:0008  RETF 0XA\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["far_pointer_source_words"] == [(3, 4)]
    case = oracle.cases(fixture, "training")[0]
    words = struct.unpack_from("<4H", case)
    # SI offset (word 3) points into the owned arena; the DS segment (word 4,
    # which lives in arena[0..1]) is the host segment.
    assert 0x8200 <= words[3] <= 0x827F
    assert case[8:10] == struct.pack("<H", oracle.HOST_SEGMENT)


def test_derived_division_fixture_avoids_zero_low_bytes(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text("1000:0000  DIV BL\n1000:0002  RET\n")
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["nonzero_low_bytes"] is True
    assert fixture["register_masks"] == {str(index): "0x00ff" for index in range(4)}
    assert all(
        1 <= word <= 0xFF
        for case in oracle.cases(fixture, "training")
        for word in struct.unpack_from("<4H", case)
    )


def test_derived_absolute_bp_load_stays_inside_arena(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text(
        "1000:0000  MOV BP,word ptr [0xd8]\n"
        "1000:0004  MOV AX,word ptr [BP + 0x4]\n"
        "1000:0008  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["absolute_memory"] is True
    assert fixture["memory_words"] == {"0xd8": "0x8000"}
    case = oracle.cases(fixture, "training")[0]
    assert case[8 + 0xd8:8 + 0xda] == b"\x00\x80"


def test_derived_bp_index_memory_stays_inside_arena(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text(
        "1000:0000  MOV AL,byte ptr [BP + SI + -0x28]\n"
        "1000:0004  INC SI\n"
        "1000:0006  OR AL,AL\n"
        "1000:0009  JNZ 0x1000:000e\n"
        "1000:000b  MOV AL,0x30\n"
        "1000:000e  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["register_masks"] == {"1": "0x07ff"}
    assert fixture["register_bases"] == {"1": "0x189f"}
    assert fixture["flag_mask"] == 0
    words = struct.unpack_from("<4H", oracle.cases(fixture, "training")[0])
    address = (oracle.FIXTURE_BP + words[1] - 0x28) & 0xFFFF
    assert 0x8000 <= address <= 0x87FF


def test_derived_memory_register_masks_pins_bare_readonly_soundness():
    # Soundness rule for the contract oracle: a bare [reg] memory operand is
    # constrained into the owned arena ONLY when the register is a read-only
    # source.  Constraining a write destination (or read-modify-write register)
    # would relocate writes into the observed arena and alter the contract, so
    # those stay free.  This is a property of the oracle's memory-ownership
    # model, derived from the target asm, independent of candidate language.
    default_sources = {"AX": 0, "BX": 1, "CX": 2, "DX": 3, "SI": 1, "DI": 2}

    # Bare read-only [SI] -> constrained to arena at the SI source index.
    read_only = ["MOV BX,WORD PTR ES:[SI]", "RET"]
    masks = oracle._derived_memory_register_masks(read_only, default_sources)
    assert masks == {"1": ("0x0fff", "0x8000")}

    # register_inputs remap is honoured: SI fed by word 0 -> mask on index 0.
    remapped = oracle._derived_memory_register_masks(
        read_only, {**default_sources, "SI": 0}
    )
    assert remapped == {"0": ("0x0fff", "0x8000")}

    # A register used as BOTH read source and write destination is left free.
    read_write = ["MOV AH,BYTE PTR ES:[DI]", "MOV BYTE PTR ES:[DI],AH", "RET"]
    assert oracle._derived_memory_register_masks(read_write, default_sources) == {}

    # A bare write-only destination is likewise left free.
    write_only = ["MOV BYTE PTR ES:[BX],AL", "RET"]
    assert oracle._derived_memory_register_masks(write_only, default_sources) == {}


def test_reviewed_fixture_derives_bare_readonly_register_mask(tmp_path, monkeypatch):
    # Regression pin for the generalization that fixed FUN_24dd_23c0: a reviewed
    # declaration whose routine reads through a bare register (SI fed by input
    # word 0) must receive the same arena-range memory-register derivation as a
    # derived declaration, so original and candidate observe identical memory.
    target = tmp_path / "targets" / "demo"
    (target / "config").mkdir(parents=True)
    (target / "asm").mkdir()
    (target / "decomp").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {"FN": {'
        '"declaration": "function FN(sourcePointer: Pointer): Longint;", '
        '"register_inputs": {"SI": 0}}}}'
    )
    (target / "decomp" / "FN.c").write_text("long FN(void) { return 0; }\n")
    (target / "asm" / "FN.s").write_text(
        "1000:0000  MOV BX,word ptr ES:[SI]\n"
        "1000:0003  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "8b1fc3"}},
    )

    fixture = oracle.fixture(tmp_path, "demo", "FN")

    assert fixture["declaration_source"] == "reviewed"
    # SI is remapped to input word 0, so the derived arena mask lands on index 0.
    assert fixture["register_masks"].get("0") == "0x0fff"
    assert fixture["register_bases"].get("0") == "0x8000"


def test_derived_write_destination_registers_sees_implicit_string_stores():
    # String stores address ES:DI implicitly (the operand names a segment:offset
    # pair, not a [reg] operand), so the bare-operand classification misses them;
    # STOS*/MOVS* mnemonics (with optional .REP suffix) must be detected.
    assert oracle._derived_write_destination_registers(
        ["STOSW ES:DI", "MOVSB.REP ES:DI,SI", "RET"]
    ) == {"DI"}
    assert (
        oracle._derived_write_destination_registers(["MOV BX,ES:[SI]", "RET"])
        == set()
    )


def test_reviewed_fixture_constrains_declared_string_store_write_word(
    tmp_path, monkeypatch
):
    # Regression pin for the harness-corruption hole behind FUN_24dd_05fd: a
    # reviewed declaration whose routine writes through an implicit string store
    # (STOSW ES:DI, DI fed by declared input word 0) must constrain that word
    # into the owned arena.  Left free, the original routine's writes can land
    # in the harness image and corrupt the recorded original trace for every
    # later case; constrained, the writes stay observed by the arena comparison.
    # Default (undeclared) register sources stay unconstrained: routines that
    # load the address register from the stack do not take it from that word.
    target = tmp_path / "targets" / "demo"
    (target / "config").mkdir(parents=True)
    (target / "asm").mkdir()
    (target / "decomp").mkdir()
    contract_path = target / "config" / "routine_contracts.json"
    contract_path.write_text(
        '{"schema_version": 1, "functions": {"FN": {'
        '"declaration": "procedure FN(destPointer: Pointer);", '
        '"register_inputs": {"DI": 0}}}}'
    )
    (target / "decomp" / "FN.c").write_text("void FN(void) {}\n")
    (target / "asm" / "FN.s").write_text(
        "1000:0000  STOSW ES:DI\n"
        "1000:0001  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "abc3"}},
    )

    fixture = oracle.fixture(tmp_path, "demo", "FN")

    assert fixture["declaration_source"] == "reviewed"
    # DI is declared as fed by input word 0; the string-store write destination
    # must be constrained into the owned arena at index 0.
    assert fixture["register_masks"].get("0") == "0x0fff"
    assert fixture["register_bases"].get("0") == "0x8000"

    # Without the explicit register_inputs declaration the same routine stays
    # unconstrained (no blast radius onto fixtures that do not declare it).
    contract_path.write_text(
        '{"schema_version": 1, "functions": {"FN": {'
        '"declaration": "procedure FN(destPointer: Pointer);"}}}'
    )
    undeclared = oracle.fixture(tmp_path, "demo", "FN")
    assert undeclared["register_masks"].get("2") is None
    assert undeclared["register_masks"].get("0") is None


def test_evaluate_routine_uses_contract_oracle_for_supported_routines(
    tmp_path, monkeypatch
):
    source = tmp_path / "candidate.inc"
    source.write_text("procedure candidate; begin end;")
    passes = {
        "compile": {"status": "passed"},
        "suites": {
            "training": {
                "original": {"status": "passed"},
                "candidate": {"status": "passed"},
            }
        },
    }
    terminal = {
        "compile": {"status": "passed"},
        "suites": {
            "terminal": {
                "original": {"status": "passed"},
                "candidate": {"status": "passed"},
            }
        },
    }
    monkeypatch.setattr(oracle, "supported", lambda *_: True)
    monkeypatch.setattr(oracle, "run_training", lambda *_: passes)
    monkeypatch.setattr(oracle, "run", lambda *_a, **_k: terminal)
    result = oracle_gate.evaluate_routine(
        tmp_path, "liero", "FUN_24dd_04dc", source, tmp_path / "eval"
    )
    assert result["status"] == "verified"
    assert result["promotion_eligible"] is True
    assert result["training"] == passes
    assert result["terminal"] == terminal


def test_derived_declaration_allows_high_data_segment_globals(tmp_path):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    path = asm_dir / "FN.s"
    path.write_text(
        "1000:0000  MOV AX,[0X6412]\n"
        "1000:0004  MOV [0X6414],AX\n"
        "1000:0008  RET\n"
    )

    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"


def test_derived_declaration_allows_conditional_external_exit(tmp_path):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    path = asm_dir / "FN.s"
    path.write_text(
        "1000:0000  CMP AX,0X1\n"
        "1000:0003  JZ 0X2000:0010\n"
        "1000:0005  RET\n"
    )

    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"


def test_derived_declaration_uses_stack_cleanup_and_rejects_large_rep(tmp_path):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    path = asm_dir / "FN.s"
    path.write_text("1000:0000  MOV AX,1\n1000:0002  RETF 0x4\n")
    assert routine_contract.derived_declaration(target, "FN") == (
        "procedure FN(param_1: Word; param_2: Word);"
    )
    path.write_text("1000:0000  MOV BYTE PTR [0X05EE],0X0\n1000:0005  RETF\n")
    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"
    path.write_text("1000:0000  MOV BYTE PTR [0X65EE],0X0\n1000:0005  RETF\n")
    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"
    path.write_text("1000:0000  MOV DI,AX\n1000:0002  MOV BYTE PTR [DI+0X67FC],0X0\n1000:0007  RET\n")
    assert routine_contract.derived_declaration(target, "FN") is None
    path.write_text("1000:0000  MOV AX,CS:[0X1234]\n1000:0004  RET\n")
    assert routine_contract.derived_declaration(target, "FN") is None
    path.write_text("1000:0000  MOV CX,CS\n1000:0002  MOV DS,CX\n1000:0004  RET\n")
    assert routine_contract.derived_declaration(target, "FN") is None
    path.write_text(
        "1000:0000  CMP AX,0x0\n"
        "1000:0003  JGE 0x1000:000a\n"
        "1000:0005  MOV AX,0x1\n"
        "1000:0008  JMP 0x1000:000a\n"
        "1000:000a  RET\n"
    )
    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"
    path.write_text("1000:0000  JMP 0x2000:9000\n")
    assert routine_contract.derived_declaration(target, "FN") is None
    path.write_text(
        "1000:0000  CMP AX,0x0\n"
        "1000:0003  JL 0x1000:0000\n"
        "1000:0005  RET\n"
    )
    assert routine_contract.derived_declaration(target, "FN") is None
    path.write_text(
        "1000:0000  MOV CX,0x3e80\n"
        "1000:0003  MOVSB.REP ES:DI,SI\n"
        "1000:0005  RET\n"
    )
    assert routine_contract.derived_declaration(target, "FN") is None


def test_ret_cleanup_immediate_stays_on_the_ret_line():
    # Regression: a bare RETF/RET at end-of-line must not capture the next
    # line's hex address prefix as the stack-cleanup immediate. The old \s+
    # quantifier crossed the newline, so a listing like "RETF\n24dd:..." derived
    # cleanup 0x24dd instead of 0. Horizontal whitespace only keeps the
    # optional immediate on the RET's own line.
    assert oracle._RET.findall(
        "1000:0005  RETF\n1000:0006  MOV AX,0xca\n"
    ) == [("RETF", "")]
    assert oracle._RET.findall(
        "1000:0004  RET\n2000:0000  JMP 0x1000:0000\n"
    ) == [("RET", "")]
    # An explicit same-line immediate is still captured (regression surface).
    assert oracle._RET.findall("1000:0002  RETF 0x4\n") == [("RETF", "4")]
    assert oracle._RET.findall("1000:0003  RETF 0xa\n") == [("RETF", "a")]


def test_derived_oracle_fixture_uses_asm_metadata(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text("1000:0000  RET\n")
    monkeypatch.setattr(
        target_packet, "evidence_for_routine",
        lambda *_args, **_kwargs: {"bytes": {"hex": "c3"}},
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["declaration"] == "procedure FN;"
    assert fixture["declaration_source"] == "derived"
    assert fixture["kind"] == "procedure"
    assert fixture["params"] == []


def test_call_arg_casts_unsigned_integer_within_pascal_range():
    assert oracle._call_arg(49468, "integer") == "Integer(Word(LongInt(49468) and $ffff))"
    assert oracle._call_arg(49468, "word") == "Word(LongInt(49468) and $ffff)"
    assert oracle._call_arg(49468, "byte") == "Byte(LongInt(49468) and $ff)"


def test_high_absolute_memory_word_fixture_is_supported():
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_04ed")
    assert fixture["declaration"] == "function FUN_24dd_04ed: Word;"
    assert fixture["absolute_memory"] is True
    assert oracle.supported(REPO, "liero", "FUN_24dd_04ed") is True


def test_high_absolute_memory_words_are_initialized_in_both_harnesses():
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_02b9")
    assert fixture["absolute_memory_words"] == [0x63EE, 0x63F0]
    harness = oracle.harness(fixture)
    assert "mov %ax, %es:0x63ee" in harness
    assert "mov %ax, %es:0x63f0" in harness
    program = oracle.program(fixture)
    assert "RealModeMemory[(LongInt($2000) shl 4) + $63ee]" in program
    assert "RealModeMemory[(LongInt($2000) shl 4) + $63f0]" in program


def test_composed_fixture_inlines_verified_callee():
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_462e")
    assert fixture["declaration_source"] == "derived-composed"
    assert fixture["declaration"] == "procedure FUN_24dd_462e;"
    assert fixture["raw_asm"].startswith(".byte 0xe8\n.word composedBlock1 - . - 2\n")
    assert "composedBlock1:" in fixture["raw_asm"]


def test_patched_near_call_relocation_lands_on_label(tmp_path):
    # Regression (FUN_24dd_23ef probe hang): the near-call patch emitted
    # ".word label - ." -- GNU as evaluates '.' at the operand position and
    # the CPU adds the displacement from the byte AFTER the 2-byte operand,
    # so every patched call landed 2 bytes past the label.  The block's
    # leading pushes were skipped; its trailing pops consumed the return
    # address and the caller frame; RET jumped into garbage and the probe
    # hung before completing case 0.  Drive the real _patch_branch output
    # through the real assembler and assert the call lands on the label.
    from engine.composed_trace import _patch_branch
    from tools.liero_file_probe import assemble_probe

    patch = _patch_branch(b"\xe8\x00\x00", 0, 3, "target", far=False)
    assert patch == [".byte 0xe8", ".word target - . - 2"]
    asm = (
        ".code16\n"
        "original:\n"
        + "\n".join(f"    {line}" for line in patch)
        + "\n    .byte 0x90\n    .byte 0x90\n"
        "target:\n    .byte 0xf4\n"
    )
    (tmp_path / "harness.S").write_text(asm)
    image = assemble_probe(tmp_path / "harness.S", tmp_path)
    # e8 at file offset 0; operand at 1..2; CPU target = offset 3 + rel.
    rel = int.from_bytes(image[1:3], "little", signed=True)
    assert 3 + rel == 5, (
        f"patched call targets file offset {3 + rel}, expected 5 "
        "(the label); displacement semantics drifted again"
    )
    assert image[5] == 0xF4


def test_composed_fixture_patches_short_branch_and_mirrors_code_window():
    evidence = target_packet.evidence_for_routine(REPO, "liero", "FUN_24dd_0582")
    facts = evidence["static_evidence"]["raw_byte_facts"]["instructions"]
    instructions = evidence["static_evidence"]["assembly"]["instructions"]
    assert "composedBlock1 - . - 1" in evidence["bytes"]["composed_asm"]
    assert len(facts) == len(instructions)
    assert [item["offset"] for item in facts] == sorted(item["offset"] for item in facts)
    fixture = oracle.fixture(REPO, "liero", "FUN_24dd_0582")
    assert fixture["declaration_source"] == "derived-composed"
    assert fixture["code_memory_windows"] == [{
        "code_offset": 1398,
        "arena_offset": 3840,
        "byte_count": 12,
    }]
    assert "mov $input+8+3840, %si" in oracle.harness(fixture)
    assert "+ 1398 + i] := arena[3840 + i]" in oracle.program(fixture)


def test_derived_declaration_allows_balanced_register_segment_moves(tmp_path):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (asm_dir / "FN.s").write_text(
        "1000:0000  PUSH DS\n"
        "1000:0001  MOV CX,CS\n"
        "1000:0003  MOV DS,CX\n"
        "1000:0005  MOV AX,0X400\n"
        "1000:0008  XCHG AX,SI\n"
        "1000:0009  CLD\n"
        "1000:000A  MOV CX,0X4\n"
        "1000:000D  MOVSW.REP ES:DI,SI\n"
        "1000:000F  SUB DI,0X8\n"
        "1000:0012  XCHG AX,SI\n"
        "1000:0013  POP DS\n"
        "1000:0014  RET\n"
    )
    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"


def test_derived_declaration_allows_owned_pointer_loads(tmp_path):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (asm_dir / "FN.s").write_text(
        "1000:0000  LDS SI,SS:[BX + 0X4]\n"
        "1000:0003  LES DI,SS:[BX + 0X6]\n"
        "1000:0006  RET\n"
    )

    assert routine_contract.derived_declaration(target, "FN") == "procedure FN;"


def test_code_memory_window_comes_from_register_segment_move_and_string_source():
    instructions = [
        "MOV CX,CS", "MOV DS,CX", "MOV AX,0X400", "XCHG AX,SI",
        "CLD", "MOV CX,0X4", "MOVSW.REP ES:DI,SI", "RET",
    ]
    windows = oracle._derived_code_memory_windows(
        instructions, "b800048cc98ed996fcb90600f3a5c3"
    )
    assert windows == [{
        "code_offset": 0x400, "arena_offset": 0x0F00, "byte_count": 8,
    }]


def test_code_memory_window_is_mirrored_in_both_harnesses(tmp_path, monkeypatch):
    target = tmp_path / "targets" / "liero"
    asm_dir = target / "asm"
    asm_dir.mkdir(parents=True)
    (target / "config").mkdir()
    (target / "config" / "routine_contracts.json").write_text(
        '{"schema_version": 1, "functions": {}}'
    )
    (asm_dir / "FN.s").write_text(
        "1000:0000  PUSH DS\n"
        "1000:0001  MOV CX,CS\n"
        "1000:0003  MOV DS,CX\n"
        "1000:0005  MOV AX,0X400\n"
        "1000:0008  XCHG AX,SI\n"
        "1000:0009  CLD\n"
        "1000:000A  MOV CX,0X4\n"
        "1000:000D  MOVSW.REP ES:DI,SI\n"
        "1000:000F  SUB DI,0X8\n"
        "1000:0012  XCHG AX,SI\n"
        "1000:0013  POP DS\n"
        "1000:0014  RET\n"
    )
    monkeypatch.setattr(
        target_packet,
        "evidence_for_routine",
        lambda *_args, **_kwargs: {
            "bytes": {"hex": "b800048cc98ed996fcb90600f3a583ef0c961fc3"}
        },
    )
    fixture = oracle.fixture(tmp_path, "liero", "FN")
    assert fixture["code_memory_windows"] == [{
        "code_offset": 0x400, "arena_offset": 0x0F00, "byte_count": 8,
    }]
    assert "mov $input+8+3840, %si" in oracle.harness(fixture)
    assert "mov $1024, %di" in oracle.harness(fixture)
    assert "+ 1024 + i] := arena[3840 + i];" in oracle.program(fixture)
