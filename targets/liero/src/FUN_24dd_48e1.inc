{ liero::FUN_24dd_48e1 — overlap-safe MOVSB.REP block copy with far pointers.
  Oracle: routine-trace-parity. Binary ABI: far call, RETF 0xa (five Word
  arguments cleaned): param_1=count, param_2/param_3=destination offset/
  segment, param_4/param_5=source offset/segment.
  asm: targets/liero/asm/FUN_24dd_48e1.s (byte-truth: the trailing 8e:da is
  MOV DS,DX, not the listing's "MOV DX,DS" — 8E /r moves Sreg <- r/m; and
  the listing's "JNC forward(0x2000:96cd)" is actually 73:07 = local JNC +7
  landing on the MOVSB.REP at entry+0x1c)
    MOV BX,SP; MOV DX,DS; LDS SI,[BX+0xa]; LES DI,[BX+6]; MOV CX,[BX+4];
    CLD; CMP SI,DI; JNC +7 (-> MOVSB.REP, forward copy when SI >= DI);
    backward (SI < DI): ADD SI,CX; ADD DI,CX; DEC SI; DEC DI; STD;
    MOVSB.REP; then CLD; MOV DS,DX; RETF 0xa on both paths.
  flag_mask is 0x0 for this routine (flags are not part of the compared
  observation), so flag mirrors are not emulated here.
  SP cleanup of RETF 0xa is intentionally not emulated: the oracle compares
  candidate final SP against the recorded entry (see contract_oracle.compare).
}
procedure FUN_24dd_48e1(param_1: Word; param_2: Word; param_3: Word; param_4: Word; param_5: Word);
var emuStep: LongInt;
    backward: Boolean;
begin
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterSI := LEmuMemW(RegisterSS, ((RegisterBX + $a) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, ((RegisterBX + $a + $2) and $ffff));
  RegisterDI := LEmuMemW(RegisterSS, ((RegisterBX + $6) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, ((RegisterBX + $6 + $2) and $ffff));
  RegisterCX := LEmuMemW(RegisterSS, ((RegisterBX + $4) and $ffff));
  RegisterDirectionFlag := False;
  backward := LongInt(RegisterSI) < LongInt(RegisterDI);
  if backward then
  begin
    { ADD SI,CX; ADD DI,CX; DEC SI; DEC DI; STD }
    RegisterSI := (LongInt(RegisterSI) + LongInt(RegisterCX)) and $ffff;
    RegisterDI := (LongInt(RegisterDI) + LongInt(RegisterCX)) and $ffff;
    RegisterSI := (RegisterSI - 1) and $ffff;
    RegisterDI := (RegisterDI - 1) and $ffff;
    emuStep := -1;
  end
  else
    emuStep := 1;
  while RegisterCX <> 0 do
  begin
    LEmuSetB(RegisterES, (LongInt(RegisterDI) + 0) and $ffff,
      LEmuMemB(RegisterDS, (LongInt(RegisterSI) + 0) and $ffff));
    RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
    RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;
    Dec(RegisterCX);
  end;
  RegisterDirectionFlag := False;
  { Final 8e:da is MOV DS,DX (8E /r: Sreg <- r/m; ModRM reg=DS, rm=DX):
    restores DS from the DX saved by the leading MOV DX,DS. Matches the
    verified FUN_24dd_3eaf body (RegisterDS := RegisterDX). }
  RegisterDS := RegisterDX;
end;