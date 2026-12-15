procedure FUN_24dd_3cb0(param_1: Word; param_2: Word; param_3: Word; param_4: Word);
label emuL17, emuL22_c1;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
    emuTemp3: Int64;
    emuTemp4: Int64;
    emuTemp5: LongInt;
    emuTemp6: Boolean;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  RegisterCX := Word(param_3);
  RegisterDX := Word(param_4);
  RegisterSI := Word(param_2);
  RegisterDI := Word(param_3);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));
  LEmuSetW(RegisterSS, ((RegisterSP + 8) and $ffff), Word(param_3));
  LEmuSetW(RegisterSS, ((RegisterSP + 10) and $ffff), Word(param_4));
  LEmuPush(RegisterBP);
  RegisterBP := RegisterSP;
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBP) + ($a)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBP) + ($a) + ($2)) and $ffff));
  RegisterSP := (RegisterSP - 2) and $ffff;
  emuTemp1 := (LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) and $ffff;
  emuTemp2 := LongInt(emuTemp1) < LongInt((($d7b3) and $ffff));
  emuTemp1 := (LongInt(emuTemp1) - LongInt((($d7b3) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) xor ($d7b3)) and LongInt((LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) xor (emuTemp1)) and $8000) <> 0;
  if RegisterZeroFlag then goto emuL22_c1;
  LEmuSetW(RegisterDS, (((($6410)) and $ffff) and $ffff), $67);
  emuL22_c1:
  RegisterSP := (RegisterSP + 2) and $ffff;
  if not RegisterZeroFlag then goto emuL17;
  RegisterAX := LEmuMemW(RegisterSS, (((RegisterBP) + ($8)) and $ffff));
  emuTemp3 := Int64(RegisterAX) * Int64(LEmuMemW(RegisterES, (((RegisterDI) + ($4)) and $ffff)));
  RegisterAX := Word(emuTemp3 and $ffff);
  RegisterDX := Word((emuTemp3 shr 16) and $ffff);
  RegisterCarryFlag := RegisterDX <> 0;
  RegisterZeroFlag := RegisterAX = 0;
  RegisterSignFlag := (RegisterAX and $8000) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := RegisterAX;
  RegisterAX := LEmuMemW(RegisterSS, (((RegisterBP) + ($6)) and $ffff));
  emuTemp4 := Int64(RegisterAX) * Int64(LEmuMemW(RegisterES, (((RegisterDI) + ($4)) and $ffff)));
  RegisterAX := Word(emuTemp4 and $ffff);
  RegisterDX := Word((emuTemp4 shr 16) and $ffff);
  RegisterCarryFlag := RegisterDX <> 0;
  RegisterZeroFlag := RegisterAX = 0;
  RegisterSignFlag := (RegisterAX and $8000) <> 0;
  RegisterOverflowFlag := False;
  emuTemp5 := (RegisterCX) and $ffff;
  emuTemp6 := LongInt(emuTemp5) + LongInt(((RegisterDX) and $ffff)) > $ffff;
  emuTemp5 := (LongInt(emuTemp5) + LongInt(((RegisterDX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp6;
  RegisterZeroFlag := (emuTemp5) = 0;
  RegisterSignFlag := ((emuTemp5) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((RegisterCX) xor (emuTemp5)) and LongInt((RegisterDX) xor (emuTemp5)) and $8000) <> 0;
  RegisterCX := emuTemp5;
  RegisterDX := RegisterAX;
  RegisterBX := LEmuMemW(RegisterES, (((RegisterDI)) and $ffff));
  RegisterAX := $4200;
  if not RegisterCarryFlag then goto emuL17;
  LEmuSetW(RegisterDS, $6410, RegisterAX);
  emuL17:
  RegisterBP := LEmuPop();
  exit;
end;
{$IFNDEF LEMU_RUNTIME_HELPERS}
function LEmuMemB(segmentWord, offsetWord: Word): Byte;
begin
  LEmuMemB := RealModeMemory[((LongInt(segmentWord) shl 4) + offsetWord) and $fffff];
end;
function LEmuMemW(segmentWord, offsetWord: Word): Word;
var address: LongInt;
begin
  address := ((LongInt(segmentWord) shl 4) + offsetWord) and $fffff;
  LEmuMemW := RealModeMemory[address] or (RealModeMemory[address + 1] shl 8);
end;
procedure LEmuSetB(segmentWord, offsetWord: Word; value: Byte);
begin
  RealModeMemory[((LongInt(segmentWord) shl 4) + offsetWord) and $fffff] := value;
end;
procedure LEmuSetW(segmentWord, offsetWord: Word; value: Word);
var address: LongInt;
begin
  address := ((LongInt(segmentWord) shl 4) + offsetWord) and $fffff;
  RealModeMemory[address] := value and $ff;
  RealModeMemory[address + 1] := (value shr 8) and $ff;
end;
procedure LEmuPush(value: Word);
begin
  RegisterSP := (RegisterSP - 2) and $ffff;
  LEmuSetW(RegisterSS, RegisterSP, value);
end;
function LEmuPop: Word;
begin
  LEmuPop := LEmuMemW(RegisterSS, RegisterSP);
  RegisterSP := (RegisterSP + 2) and $ffff;
end;
function LEmuSigned16(valueWord: Word): LongInt;
var signedValue: LongInt;
begin
  signedValue := LongInt(valueWord);
  if (valueWord and $8000) <> 0 then signedValue := signedValue - $10000;
  LEmuSigned16 := signedValue;
end;
{$DEFINE LEMU_RUNTIME_HELPERS}
{$ENDIF}
