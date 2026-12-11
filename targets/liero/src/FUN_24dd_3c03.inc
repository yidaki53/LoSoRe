procedure FUN_24dd_3c03;
label emuL3;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
begin
  emuTemp1 := (LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) and $ffff;
  emuTemp2 := LongInt(emuTemp1) < LongInt((($d7b3) and $ffff));
  emuTemp1 := (LongInt(emuTemp1) - LongInt((($d7b3) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) xor ($d7b3)) and LongInt((LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff))) xor (emuTemp1)) and $8000) <> 0;
  if RegisterZeroFlag then goto emuL3;
  LEmuSetW(RegisterDS, (((($6410)) and $ffff) and $ffff), $67);
  emuL3:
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
