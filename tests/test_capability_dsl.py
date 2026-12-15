import pathlib

from engine import asm_emulator, capability_dsl, capability_proposer, capability_registry


def _evidence(tmp_path, instructions=None):
    binary = tmp_path / "binary.bin"
    data = bytearray(0x100)
    data[0x20] = 0x34
    data[0x21] = 0x12
    binary.write_bytes(data)
    return {
        "target": "synthetic",
        "routine": "FN",
        "binary": {"path": str(binary)},
        "address_mapping": {"load_segment_inferred_from_entry": 0x191},
        "fixture_cs": 0x191,
        "static_evidence": {
            "assembly": {
                "instructions": instructions or ["MOV AX,WORD PTR CS:[0X0020]"],
                "addresses": list(range(len(instructions or ["MOV AX,WORD PTR CS:[0X0020]"]))),
                "segments": [0x191] * len(instructions or ["MOV AX,WORD PTR CS:[0X0020]"]),
            }
        },
    }


def test_code_memory_rule_maps_code_operand_to_runtime_mirror(tmp_path):
    evidence = _evidence(tmp_path)
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    assert len(proposals) == 1
    compiled = capability_dsl.compile_rules([proposals[0][1]])
    assert capability_dsl.rewrite(
        compiled, "MOV AX,WORD PTR CS:[0X0020]", evidence
    ) == "MOV AX,WORD PTR CodeMemory[0X0020]"


def test_emulator_applies_learned_rule(tmp_path):
    evidence = _evidence(tmp_path, ["MOV AX,WORD PTR CS:[0X0020]", "RET"])
    evidence["oracle_contract"] = {"declaration": "function FN: Word;"}
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    evidence["capability_rules"] = [rule for _, rule in proposals]
    source = asm_emulator.translate(evidence)
    assert "CodeMemory[$20]" in source or "CodeMemory[$21]" in source


def test_memory_rules_model_persistent_absolute_state(tmp_path):
    evidence = _evidence(
        tmp_path,
        [
            "MOV AX,WORD PTR [0X6412]",
            "MOV BX,WORD PTR [0X6414]",
            "MOV WORD PTR [0X6412],AX",
            "MOV WORD PTR [0X6414],AX",
            "RET",
        ],
    )
    evidence["oracle_contract"] = {"declaration": "function FN: Word;"}
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    assert {rule["id"] for _, rule in proposals} == {
        "memory-read-absolute-6412",
        "memory-read-absolute-6414",
        "memory-write-absolute-6412",
        "memory-write-absolute-6414",
    }
    evidence["capability_rules"] = [rule for _, rule in proposals]
    compiled = capability_dsl.compile_rules([rule for _, rule in proposals])
    read = capability_dsl.apply(compiled, "MOV AX,WORD PTR [0X6412]", evidence)
    assert read[0].startswith("if (Word(DosMemory[$6412])")
    assert read[-1] == "RegisterAX := emuAbsState0;"
    read_high = capability_dsl.apply(compiled, "MOV AX,WORD PTR [0X6414]", evidence)
    assert read_high[-1] == "RegisterAX := emuAbsState1;"
    assert capability_dsl.apply(
        compiled, "MOV WORD PTR [0X6412],AX", evidence
    ) == [
        "emuAbsState0 := RegisterAX;",
        "emuAbsState0Mirror := RegisterAX;",
        "DosMemory[$6412] := Byte(RegisterAX);",
        "DosMemory[$6413] := Byte((RegisterAX shr 8) and $ff);",
    ]
    assert capability_dsl.apply(
        compiled, "MOV WORD PTR [0X6414],AX", evidence
    ) == [
        "emuAbsState1 := RegisterAX;",
        "emuAbsState1Mirror := RegisterAX;",
        "DosMemory[$6414] := Byte(RegisterAX);",
        "DosMemory[$6415] := Byte((RegisterAX shr 8) and $ff);",
    ]
    source = asm_emulator.translate(evidence)
    assert "emuAbsState0: LongInt;" in source
    assert "emuAbsState0Mirror: LongInt;" in source
    assert "DosMemory[$6414] := Byte(RegisterAX);" in source
    assert "LEmuSetW(RegisterDS, $6414, RegisterAX);" not in source

    evidence["absolute_memory"] = True
    assert capability_dsl.apply(
        compiled, "MOV AX,WORD PTR [0X6412]", evidence
    ) == ["RegisterAX := LEmuMemW(RegisterDS, $6412);"]
    absolute_source = asm_emulator.translate(evidence)
    assert "emuAbsState0: LongInt;" not in absolute_source
    assert "emuAbsState0Mirror: LongInt;" not in absolute_source


def test_flags_rule_preserves_zero_flag_for_adc_zero(tmp_path):
    evidence = _evidence(tmp_path, ["ADC DX,0X0", "RET"])
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    assert proposals[0][1]["kind"] == "flags_adc_zero"
    evidence["capability_rules"] = [rule for _, rule in proposals]
    source = asm_emulator.translate(evidence)
    assert "emuAdcZeroCarry: Boolean;" in source
    assert "RegisterCarryFlag := emuAdcZeroCarry;" in source
    assert "RegisterZeroFlag := (emuAdcZeroResult) = 0;" in source
    assert source.rindex("RegisterCarryFlag") > source.rindex("RegisterDX := emuAdcZeroResult;")


def test_function_source_binds_parameters_to_emulated_registers(tmp_path):
    evidence = _evidence(tmp_path, ["MOV AX,BX", "RET"])
    evidence["oracle_contract"] = {
        "declaration": "function FN(param_1: Word; param_2: Integer): Word;"
    }
    source = asm_emulator.translate(evidence)
    assert "RegisterAX := Word(param_1);" in source
    assert "RegisterBX := Word(param_2);" in source
    assert "LEmuSetW(RegisterSS, ((RegisterSP + 2) and $ffff), Word(param_1));" in source
    assert "LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_2));" in source
    assert "FN := RegisterAX;" in source


def test_far_procedure_source_binds_parameters_after_far_frame(tmp_path):
    evidence = _evidence(tmp_path, ["MOV AX,BX", "RETF 0X2"])
    evidence["oracle_contract"] = {
        "declaration": "procedure FN(param_1: Word; param_2: Word);"
    }
    source = asm_emulator.translate(evidence)
    assert "LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));" in source
    assert "LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));" in source


def test_final_far_return_preserves_harness_frame_pointer(tmp_path):
    evidence = _evidence(tmp_path, ["RETF 0X8"])
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)
    assert "RegisterSP := (RegisterSP + 12) and $ffff;" not in source



def test_hardware_flags_rule_uses_full_flags_word(tmp_path):
    evidence = _evidence(
        tmp_path, ["XOR AX,AX", "PUSHF", "POP BX", "PUSH BX", "POPF", "RET"]
    )
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    evidence["capability_rules"] = [{
        "id": "hardware-flags-word",
        "kind": "flags_hardware_word",
        "match": r"^PUSHF$",
    }]
    source = asm_emulator.translate(evidence)
    assert "LEmuPush(RegisterFlagsWord);" in source
    assert "LEmuSetFlagsWord(Word(" in source
    assert "procedure LEmuSetResultFlags" in source
    assert "Word(Word(RegisterCarryFlag)" not in source


def test_rules_adapt_to_byte_registers_and_numeric_segments(tmp_path):
    evidence = _evidence(tmp_path, ["MOV AL,BYTE PTR CS:[0X20]"])
    byte_proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    assert byte_proposals[0][1]["source"] == "code_memory"
    compiled = capability_dsl.compile_rules([byte_proposals[0][1]])
    assert capability_dsl.rewrite(
        compiled, "MOV AL,BYTE PTR CS:[0X20]", evidence
    ) == "MOV AL,BYTE PTR CodeMemory[0X0020]"

    evidence2 = _evidence(tmp_path, ["MOV BX,WORD PTR 0191:[0X0030]"])
    data = bytearray(pathlib.Path(evidence2["binary"]["path"]).read_bytes())
    data[0x40:0x42] = bytes([0x34, 0x12])
    pathlib.Path(evidence2["binary"]["path"]).write_bytes(data)
    evidence2["static_evidence"]["assembly"]["segments"] = [0x250]
    evidence2["address_mapping"]["load_segment_inferred_from_entry"] = 0x190
    word_proposals = capability_proposer.propose_for_evidence(tmp_path, evidence2)
    compiled2 = capability_dsl.compile_rules([word_proposals[0][1]])
    assert capability_dsl.rewrite(
        compiled2, "MOV BX,WORD PTR 0191:[0X0030]", evidence2
    ) == "MOV BX,WORD PTR CodeMemory[0X0030]"


def test_rules_use_routine_image_to_file_delta_for_segment_lengths(tmp_path):
    evidence = _evidence(tmp_path, ["MOV AX,WORD PTR 0100:[0X0020]"])
    binary = pathlib.Path(evidence["binary"]["path"])
    data = bytearray(0x1230)
    data[0x1220:0x1222] = bytes([0x34, 0x12])
    binary.write_bytes(data)
    evidence["bytes"] = {
        "file_offset": "0x1200",
        "image_offset": "0x1000",
    }
    evidence["address_mapping"] = {}
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    compiled = capability_dsl.compile_rules([proposals[0][1]])
    assert capability_dsl.rewrite(
        compiled, "MOV AX,WORD PTR 0100:[0X0020]", evidence
    ) == "MOV AX,WORD PTR CodeMemory[0X0020]"


def test_rules_take_cs_segment_from_evidence(tmp_path):
    evidence = _evidence(tmp_path, ["MOV AX,WORD PTR CS:[0X0020]"])
    evidence["static_evidence"]["assembly"]["segments"] = [0x200]
    evidence["address_mapping"]["load_segment_inferred_from_entry"] = 0x200
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    compiled = capability_dsl.compile_rules([proposals[0][1]])
    assert capability_dsl.rewrite(
        compiled, "MOV AX,WORD PTR CS:[0X0020]", evidence
    ) == "MOV AX,WORD PTR CodeMemory[0X0020]"


def test_rules_rewrite_new_operation_patterns(tmp_path):
    evidence = _evidence(tmp_path, ["MUL WORD PTR CS:[0X0020]"])
    proposals = capability_proposer.propose_for_evidence(tmp_path, evidence)
    assert proposals[0][1]["id"] == "rewrite-unary-word"
    compiled = capability_dsl.compile_rules([proposals[0][1]])
    assert capability_dsl.rewrite(
        compiled, "MUL WORD PTR CS:[0X0020]", evidence
    ) == "MUL WORD PTR CodeMemory[0X0020]"


def test_proposer_learns_code_memory_without_binary_mapping(tmp_path):
    evidence = _evidence(tmp_path)
    evidence.pop("binary")
    assert capability_proposer.propose_for_evidence(tmp_path, evidence)


def test_rule_capability_needs_two_verified_routines(tmp_path):
    evidence = _evidence(tmp_path)
    capability_id, _ = capability_proposer.propose_for_evidence(tmp_path, evidence)[0]
    capability_registry.record_outcome(
        tmp_path, "synthetic", "FN", [capability_id], "verified", evidence,
    )
    entry = capability_registry.load(tmp_path)["capabilities"][capability_id]
    assert entry["status"] == "candidate"
    assert entry["generalized"] is False
    capability_registry.record_outcome(
        tmp_path, "synthetic", "FN2", [capability_id], "verified", evidence,
    )
    entry = capability_registry.load(tmp_path)["capabilities"][capability_id]
    assert entry["status"] == "verified"
    assert entry["generalized"] is True


def test_emulator_uses_raw_opcode_for_segment_moves(tmp_path):
    evidence = _evidence(
        tmp_path, ["MOV DX,DS", "MOV DX,DS", "RET"]
    )
    evidence["bytes"] = {"hex": "8cda8edac3"}
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    evidence["static_evidence"]["raw_byte_facts"] = {
        "instructions": [
            {"offset": 0, "bytes_hex": "8cda", "relocation_offset": None},
            {"offset": 2, "bytes_hex": "8eda", "relocation_offset": None},
            {"offset": 4, "bytes_hex": "c3", "relocation_offset": None},
        ]
    }
    source = asm_emulator.translate(evidence)
    assert "RegisterDX := RegisterDS;" in source
    assert "RegisterDS := RegisterDX;" in source


def test_emulator_infers_raw_offsets_when_byte_facts_are_partial(tmp_path):
    evidence = _evidence(
        tmp_path, ["MOV DX,DS", "MOV DX,DS", "RET"]
    )
    evidence["bytes"] = {"hex": "8cda8edac3"}
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    evidence["static_evidence"]["assembly"]["addresses"] = [0, 2, 4]
    evidence["static_evidence"]["raw_byte_facts"] = {
        "instructions": [
            {"offset": 0, "bytes_hex": "8cda", "relocation_offset": None}
        ]
    }
    source = asm_emulator.translate(evidence)
    assert "RegisterDX := RegisterDS;" in source
    assert "RegisterDS := RegisterDX;" in source


def test_emulator_writes_longint_parameters_as_two_stack_words(tmp_path):
    evidence = _evidence(tmp_path, ["RETF 0X8"])
    evidence["oracle_contract"] = {
        "declaration": "procedure FN(first, second: Longint);"
    }
    source = asm_emulator.translate(evidence)
    assert "((RegisterSP + 4) and $ffff), Word(first));" in source
    assert "((RegisterSP + 6) and $ffff), Word(first shr 16));" in source
    assert "((RegisterSP + 8) and $ffff), Word(second));" in source
    assert "((RegisterSP + 10) and $ffff), Word(second shr 16));" in source


def test_entry_register_seeding_uses_case_word_indices(tmp_path):
    # The original harness seeds registers from case WORDS, not parameter
    # ordinals: AX<-word0, BX<-word1, CX<-word2, DX<-word3, SI<-word1,
    # DI<-word2. A leading Longint spans words 0-1, so BX must take the
    # high word of param_1 and DX must take word3 (param_3), never
    # param_2/param_4 as an ordinal seeding would.
    evidence = _evidence(tmp_path, ["RETF 0X0"])
    evidence["oracle_contract"] = {
        "declaration": (
            "procedure FN(param_1: Longint; param_2: Char;"
            " param_3, param_4: Integer);"
        )
    }
    source = asm_emulator.translate(evidence)
    assert "RegisterAX := Word(param_1);" in source
    assert "RegisterBX := Word(param_1 shr 16);" in source
    assert "RegisterDX := Word(param_3);" in source
    assert "RegisterSI := Word(param_1 shr 16);" in source
    assert "RegisterDX := Word(param_4);" not in source
    # 8-bit parameters cover a full case word but only carry the low byte:
    # CX/DI must keep the probe's full-word seeding, never the truncated
    # Char value (parity on early-exit paths where the register survives).
    assert "RegisterCX := Word(param_2);" not in source
    assert "RegisterDI := Word(param_2);" not in source
    # Frame seeding still places every argument word above the frame base.
    assert "((RegisterSP + 4) and $ffff), Word(param_1));" in source
    assert "((RegisterSP + 6) and $ffff), Word(param_1 shr 16));" in source
    assert "((RegisterSP + 8) and $ffff), Word(param_2));" in source
    assert "((RegisterSP + 10) and $ffff), Word(param_3));" in source
    assert "((RegisterSP + 12) and $ffff), Word(param_4));" in source


def test_rotate_through_carry_emits_interpolated_mask(tmp_path):
    # Regression: the RCL branch previously emitted a literal "${mask:x}"
    # in the rotate expression (the second string fragment was not an
    # f-string), which the Pascal compiler rejects as an invalid integer
    # expression.  RCR/ROL/ROR were already correct.
    evidence = _evidence(tmp_path, ["RCL AX,1", "RET"])
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)
    assert "${mask:x}" not in source
    assert "or LongInt(RegisterCarryFlag)) and $ffff;" in source


def test_repeated_inlined_calls_duplicate_callee_body(tmp_path):
    # Regression: the execution order used to deduplicate inlined call
    # regions, so a callee called more than once was emitted only at its
    # FIRST call site; later calls emitted just the frame stub (missing the
    # callee body and the SP restore).  Each call site must now emit a
    # fresh copy of the callee region, with per-copy label namespacing for
    # branches inside the region.
    evidence = _evidence(tmp_path, [
        "CALL 0X191:0003",   # 0: call callee (index 3)
        "CALL 0X191:0003",   # 1: repeated call to the SAME callee
        "RET",               # 2: routine return
        "MOV AX,0X1",        # 3: callee entry
        "JMP 0X191:0006",    # 4: internal forward branch (target index 6)
        "NOP",               # 5
        "ADD AX,AX",         # 6: branch label
        "RETF 0X0",          # 7: callee return
    ])
    assembly = evidence["static_evidence"]["assembly"]
    assembly["addresses"] = [0x1910 + i for i in range(8)]
    assembly["segments"] = [0x191] * 8
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)
    # Both copies of the callee region emitted, with unique labels/gotos.
    assert "emuL6_c1:" in source
    assert "emuL6_c2:" in source
    assert "goto emuL6_c1;" in source
    assert "goto emuL6_c2;" in source
    assert "emuL6:" not in source.replace("emuL6_c1:", "").replace("emuL6_c2:", "")
    # Two call-site frame stubs and two callee SP restores (scoped to the
    # FN body; the runtime helpers contain their own SP arithmetic).
    body_start = source.rindex("procedure FN;")
    body = source[body_start:source.index("\nend;", body_start)]
    assert body.count("(RegisterSP - 2) and $ffff;") == 2
    assert body.count("(RegisterSP + 2) and $ffff;") == 2
    # The label declaration section must declare exactly the emitted names.
    assert "label emuL6_c1, emuL6_c2;" in source
    assert "label emuL6;" not in source


def test_branch_into_inlined_call_region_is_rejected(tmp_path):
    # A routine-flow branch jumping into a duplicated callee region is
    # ambiguous (which copy?) and must be rejected explicitly rather than
    # silently mis-wired.
    evidence = _evidence(tmp_path, [
        "JZ 0X191:0006",     # 0: routine-flow branch into the callee region
        "CALL 0X191:0005",   # 1: call callee (region indices 5..7)
        "RET",               # 2: routine return
        "NOP",               # 3
        "NOP",               # 4
        "MOV AX,0X1",        # 5: callee entry
        "ADD AX,AX",         # 6: inside the callee region (branch target)
        "RETF 0X0",          # 7: callee return
    ])
    assembly = evidence["static_evidence"]["assembly"]
    assembly["addresses"] = [0x1910 + i for i in range(8)]
    assembly["segments"] = [0x191] * 8
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    try:
        asm_emulator.translate(evidence)
    except asm_emulator.Unsupported:
        return
    raise AssertionError("expected Unsupported for branch into call region")


def test_own_ret_terminates_flow_before_trailing_code(tmp_path):
    # Regression (FUN_24dd_04f4): the routine's own RET emitted nothing, so
    # a normal path ending in RETF fell through into trailing error-path
    # code laid out after it (the normal path clobbered AX with the error
    # path's load).  The own RET must terminate the straight-line flow
    # explicitly, without an SP adjustment (harness record convention).
    evidence = _evidence(tmp_path, ["RET", "MOV AX,0X1", "RET"])
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)
    lines = [line.strip() for line in source.splitlines()]
    exit_positions = [i for i, line in enumerate(lines) if line == "exit;"]
    mov_positions = [i for i, line in enumerate(lines) if "RegisterAX :=" in line]
    assert exit_positions, "own RET emitted no explicit exit"
    assert mov_positions
    assert min(exit_positions) < min(mov_positions)


def test_emulator_supports_multiple_external_exits(tmp_path):
    evidence = _evidence(tmp_path, ["JZ 0X2000:0010", "JNZ 0X2000:0020", "RET"])
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    evidence["capability_rules"] = [{
        "id": "external-exit",
        "kind": "external_exit",
        "match": r"^J[A-Z]+(?:\s+[A-Z]+)?\s+[0-9A-F]{1,4}:[0-9A-F]{1,4}$",
    }]
    source = asm_emulator.translate(evidence)
    assert "if RegisterZeroFlag then goto emuExit;" in source
    assert "if not RegisterZeroFlag then goto emuExit;" in source
    assert "emuExit:" in source


def test_emulator_models_bounded_loop_instruction(tmp_path):
    evidence = _evidence(
        tmp_path,
        ["MOV CX,0X2", "LOOP 0X0", "MOV AX,BX", "RET"],
    )
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)

    assert "Dec(RegisterCX);" in source
    assert "if RegisterCX <> 0 then goto emuL0;" in source


def test_emulator_executes_inlined_call_before_caller_epilogue(tmp_path):
    instructions = [
        "PUSH BP",
        "MOV BP,SP",
        "CALL 0X2:0010",
        "LEAVE",
        "RET",
        "MOV AX,0X1",
        "RETF 0X2",
    ]
    binary = tmp_path / "binary.bin"
    binary.write_bytes(bytes(0x100))
    evidence = {
        "target": "synthetic",
        "routine": "FN",
        "binary": {"path": str(binary)},
        "address_mapping": {"load_segment_inferred_from_entry": 0x2},
        "fixture_cs": 0x2,
        "oracle_contract": {"declaration": "function FN: Word;"},
        "static_evidence": {
            "assembly": {
                "instructions": instructions,
                "addresses": [0x20, 0x21, 0x22, 0x23, 0x24, 0x30, 0x31],
                "segments": [0x2] * len(instructions),
            }
        },
    }
    translator = asm_emulator._Translator(evidence)
    # Callee region (indices 5-6) emitted as a copy right after the call,
    # before the caller epilogue (3-4); copy ids namespace the emission.
    assert translator._execution_order() == [
        (0, 0), (1, 0), (2, 0), (5, 1), (6, 1), (3, 0), (4, 0),
    ]


def test_emulator_far_pointer_load_uses_learned_memory_rule(tmp_path):
    evidence = _evidence(
        tmp_path,
        ["LDS SI,WORD PTR CS:[0X0020]", "RET"],
    )
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    evidence["capability_rules"] = [{
        "id": "rewrite-lds-word",
        "kind": "rewrite",
        "match": (
            r"^LDS\s+(?P<dest>SI|DI|BX),\s*WORD PTR\s+"
            r"(?P<segment>CS):\[0X(?P<address>[0-9A-F]{1,8})\]$"
        ),
        "template": "LDS {dest},WORD PTR {value}",
        "source": "code_memory",
        "segment": "segment",
        "address": "address",
    }]
    source = asm_emulator.translate(evidence)

    assert "RegisterSI := " in source
    assert "RegisterDS := " in source
    assert "CodeMemory[$20]" in source
    assert "CodeMemory[$22]" in source


def test_emulator_accepts_repeat_prefix_before_string_operation(tmp_path):
    evidence = _evidence(
        tmp_path,
        ["CLD", "MOV CX,0X4", "REPE CMPSB ES:DI,SI", "RET"],
    )
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)

    assert "LEmuMemB(RegisterDS, RegisterSI)" in source
    assert "LEmuMemB(RegisterES, RegisterDI)" in source
    assert "RegisterZeroFlag := " in source


def test_emulator_models_repeat_compare_and_scan(tmp_path):
    evidence = _evidence(
        tmp_path,
        [
            "CLD",
            "MOV CX,0X4",
            "CMPSB.REPE ES:DI,SI",
            "SCASB.REPNE ES:DI",
            "RET",
        ],
    )
    evidence["oracle_contract"] = {"declaration": "procedure FN;"}
    source = asm_emulator.translate(evidence)

    assert "while (RegisterCX <> 0) and RegisterZeroFlag do" in source
    assert "while (RegisterCX <> 0) and (not RegisterZeroFlag) do" in source
    assert "LEmuMemB(RegisterDS, RegisterSI)" in source
    assert "LEmuMemB(RegisterES, RegisterDI)" in source
    assert source.count(
        "RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;"
    ) >= 1
    assert source.count(
        "RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;"
    ) >= 2
