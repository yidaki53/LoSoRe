{ liero::FUN_24dd_40d6 — instruction-faithful reconstruction.
  Oracle: routine-trace-parity. Binary ABI: far call, RETF 0x2 (one Word
  argument cleaned); the destination far pointer is read from the caller's
  stack word above the argument ([BX+6]/[BX+8]), which under the harness ABI
  holds the per-case stack sentinels ($1357:$2468 at 0xeff0/0xeff2).
  asm: targets/liero/asm/FUN_24dd_40d6.s
    CLD; MOV BX,SP; LES DI,[BX+6]; MOV AX,[BX+4]; STOSW ES:DI;
    MOV CX,0xf; XOR AX,AX; STOSW.REP ES:DI; RETF 0x2
  SP cleanup of RETF 0x2 is intentionally not emulated: the oracle compares
  candidate final SP against the recorded entry (see contract_oracle.compare).
}
procedure FUN_24dd_40d6(param_1: Word);
var emuStep: LongInt;
begin
  RegisterDirectionFlag := False;
  RegisterBX := RegisterSP;
  RegisterDI := LEmuMemW(RegisterSS, ((RegisterBX + $6) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, ((RegisterBX + $6 + $2) and $ffff));
  RegisterAX := LEmuMemW(RegisterSS, ((RegisterBX + $4) and $ffff));
  LEmuSetW(RegisterES, (LongInt(RegisterDI) + 0) and $ffff, RegisterAX);
  RegisterDI := (LongInt(RegisterDI) + 2) and $ffff;
  RegisterCX := $f;
  RegisterAX := 0;
  { XOR AX,AX (asm: 24dd:40e5): clears CF/OF/SF, sets ZF; parity of zero is
    even -> PF set. This is the last flag-setting instruction (STOSW.REP and
    RETF do not set flags); flag_mask 0x441 compares CF/ZF/DF. }
  RegisterCarryFlag := False;
  RegisterOverflowFlag := False;
  RegisterSignFlag := False;
  RegisterZeroFlag := True;
  RegisterParityFlag := True;
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  while RegisterCX <> 0 do
  begin
    LEmuSetW(RegisterES, (LongInt(RegisterDI) + 0) and $ffff, RegisterAX);
    RegisterDI := (LongInt(RegisterDI) + emuStep * 2) and $ffff;
    Dec(RegisterCX);
  end;
end;