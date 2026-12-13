{ liero::FUN_24dd_4141 — skip+count MOVSB.REP block copy with far pointers.
  Oracle: routine-trace-parity. Binary ABI: far call, RETF 0xa (five Word
  arguments cleaned): param_1=packed (high byte skip, low byte count),
  param_2/param_3=destination offset/segment, param_4/param_5=source
  offset/segment.
  asm: targets/liero/asm/FUN_24dd_4141.s (byte-truth: the trailing 8e:da is
  MOV DS,DX, not the listing's "MOV DX,DS" — 8E /r moves Sreg <- r/m)
    CLD; MOV BX,SP; MOV DX,DS; LDS SI,[BX+0xa]; LES DI,[BX+6];
    MOV BX,[BX+4]; MOV CL,BH; XOR CH,CH; ADD SI,CX; MOV CL,BL;
    MOVSB.REP ES:DI,SI; MOV DS,DX; RETF 0xa
  ADD SI,CX is the last flag-setting instruction (MOVSB.REP and REP's
  implicit loop do not set flags); flag_mask 0x441 compares CF/ZF/DF.
  SP cleanup of RETF 0xa is intentionally not emulated: the oracle compares
  candidate final SP against the recorded entry (see contract_oracle.compare).
}
procedure FUN_24dd_4141(param_1: Word; param_2: Word; param_3: Word; param_4: Word; param_5: Word);
var emuStep: LongInt;
    emuSum: LongInt;
    emuResult: LongInt;
begin
  RegisterDirectionFlag := False;
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterSI := LEmuMemW(RegisterSS, ((RegisterBX + $a) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, ((RegisterBX + $a + $2) and $ffff));
  RegisterDI := LEmuMemW(RegisterSS, ((RegisterBX + $6) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, ((RegisterBX + $6 + $2) and $ffff));
  RegisterBX := LEmuMemW(RegisterSS, ((RegisterBX + $4) and $ffff));
  { MOV CL,BH; XOR CH,CH -> CX := skip (high byte of param_1) }
  RegisterCX := LongInt(RegisterBX shr 8) and $ff;
  { ADD SI,CX with 16-bit flag semantics }
  emuSum := LongInt(RegisterSI) + LongInt(RegisterCX);
  RegisterCarryFlag := emuSum > $ffff;
  emuResult := emuSum and $ffff;
  RegisterZeroFlag := emuResult = 0;
  RegisterSignFlag := (emuResult and $8000) <> 0;
  RegisterOverflowFlag :=
    ((LongInt(RegisterSI) xor emuResult)
      and (LongInt(RegisterCX) xor emuResult) and $8000) <> 0;
  RegisterSI := emuResult;
  { MOV CL,BL -> CX := count (low byte of param_1) }
  RegisterCX := LongInt(RegisterBX) and $ff;
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  while RegisterCX <> 0 do
  begin
    LEmuSetB(RegisterES, (LongInt(RegisterDI) + 0) and $ffff,
      LEmuMemB(RegisterDS, (LongInt(RegisterSI) + 0) and $ffff));
    RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
    RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;
    Dec(RegisterCX);
  end;
  { Final 8e:da is MOV DS,DX (8E /r: Sreg <- r/m; ModRM reg=DS, rm=DX):
    restores DS from the DX saved by the leading MOV DX,DS. Matches the
    verified FUN_24dd_3eaf body (RegisterDS := RegisterDX). }
  RegisterDS := RegisterDX;
end;