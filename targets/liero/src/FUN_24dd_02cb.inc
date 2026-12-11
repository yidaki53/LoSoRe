procedure FUN_24dd_02cb(param_1: Word; param_2: Word);
var emuStep: LongInt;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));
  RegisterBX := RegisterSP;
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($4)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($4) + ($2)) and $ffff));
  RegisterDI := LEmuMemW(RegisterES, (((RegisterDI)) and $ffff));
  RegisterES := LEmuMemW(RegisterES, (((RegisterDI) + ($2)) and $ffff));
  LEmuSetW(RegisterDS, (((($63ee)) and $ffff) and $ffff), RegisterDI);
  LEmuSetW(RegisterDS, (((($63f0)) and $ffff) and $ffff), RegisterES);
  LEmuSetW(RegisterDS, (((($63f6)) and $ffff) and $ffff), RegisterDI);
  LEmuSetW(RegisterDS, (((($63f8)) and $ffff) and $ffff), RegisterES);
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
