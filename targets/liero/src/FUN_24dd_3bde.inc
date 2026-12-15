procedure FUN_24dd_3bde(param_1: Word; param_2: Word);
label emuL11, emuL12, emuL16_c1;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
    emuTemp3: LongInt;
    emuTemp4: Boolean;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  RegisterSI := Word(param_2);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));
  RegisterBX := RegisterSP;
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($4)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($4) + ($2)) and $ffff));
  RegisterSP := (RegisterSP - 2) and $ffff;
  emuTemp1 := (LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) and $ffff;
  emuTemp2 := LongInt(emuTemp1) < LongInt((($d7b3) and $ffff));
  emuTemp1 := (LongInt(emuTemp1) - LongInt((($d7b3) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) xor ($d7b3)) and LongInt((LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) xor (emuTemp1)) and $8000) <> 0;
  if RegisterZeroFlag then goto emuL16_c1;
  LEmuSetW(RegisterDS, (((($6410)) and $ffff) and $ffff), $67);
  emuL16_c1:
  RegisterSP := (RegisterSP + 2) and $ffff;
  if not RegisterZeroFlag then goto emuL12;
  RegisterBX := LEmuMemW(RegisterES, (((RegisterDI)) and $ffff));
  emuTemp3 := (RegisterBX) and $ffff;
  emuTemp4 := LongInt(emuTemp3) < LongInt((($4) and $ffff));
  emuTemp3 := (LongInt(emuTemp3) - LongInt((($4) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp4;
  RegisterZeroFlag := (emuTemp3) = 0;
  RegisterSignFlag := ((emuTemp3) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((RegisterBX) xor ($4)) and LongInt((RegisterBX) xor (emuTemp3)) and $8000) <> 0;
  if RegisterCarryFlag or RegisterZeroFlag then goto emuL11;
  RegisterAX := (RegisterAX and $ff) or (($3e and $ff) shl 8);
  if not RegisterCarryFlag then goto emuL11;
  LEmuSetW(RegisterDS, $6410, RegisterAX);
  emuL11:
  LEmuSetW(RegisterES, (((RegisterDI) + ($2)) and $ffff), $d7b0);
  emuL12:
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
