{ liero::FUN_24dd_40d6 sibling: MOVSB.REP block copy with far pointers.
  Oracle: routine-trace-parity. Binary ABI: far call, RETF 0xa (five Word
  arguments cleaned): param_1=count, param_2/param_3=destination offset/
  segment, param_4/param_5=source offset/segment.
  asm: targets/liero/asm/FUN_24dd_3d68.s (byte-truth: the trailing 8e:da is
  MOV DS,DX, not the listing's "MOV DX,DS" — 8E /r moves Sreg <- r/m)
    MOV BX,SP; MOV DX,DS; LDS SI,[BX+0xa]; LES DI,[BX+6];
    MOV CX,[BX+4]; CLD; MOVSB.REP ES:DI,SI; MOV DS,DX; RETF 0xa
  No instruction here sets flags besides CLD (DF:=0); CF/ZF mirrors keep the
  input values on both sides (flag_mask 0x441 compares CF/ZF/DF).
  SP cleanup of RETF 0xa is intentionally not emulated: the oracle compares
  candidate final SP against the recorded entry (see contract_oracle.compare).
}
procedure FUN_24dd_3d68(param_1: Word; param_2: Word; param_3: Word; param_4: Word; param_5: Word);
var emuStep: LongInt;
begin
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterSI := LEmuMemW(RegisterSS, ((RegisterBX + $a) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, ((RegisterBX + $a + $2) and $ffff));
  RegisterDI := LEmuMemW(RegisterSS, ((RegisterBX + $6) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, ((RegisterBX + $6 + $2) and $ffff));
  RegisterCX := LEmuMemW(RegisterSS, ((RegisterBX + $4) and $ffff));
  RegisterDirectionFlag := False;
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
    the routine restores DS from the DX saved by the leading MOV DX,DS, so
    DX keeps the entry DS value (0x191) and DS is restored. Matches the
    verified FUN_24dd_3eaf body (RegisterDS := RegisterDX). }
  RegisterDS := RegisterDX;
end;