procedure FUN_24dd_3eaf(param_1: Word; param_2: Word; param_3: Word; param_4: Word; param_5: Word);
label emuL10;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
    emuTemp3: LongInt;
    emuTemp4: Boolean;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  RegisterCX := Word(param_3);
  RegisterDX := Word(param_4);
  RegisterSI := Word(param_5);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));
  LEmuSetW(RegisterSS, ((RegisterSP + 8) and $ffff), Word(param_3));
  LEmuSetW(RegisterSS, ((RegisterSP + 10) and $ffff), Word(param_4));
  LEmuSetW(RegisterSS, ((RegisterSP + 12) and $ffff), Word(param_5));
  RegisterDirectionFlag := False;
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterSI := LEmuMemW(RegisterSS, (((RegisterBX) + ($a)) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, (((RegisterBX) + ($a) + ($2)) and $ffff));
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($6)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($6) + ($2)) and $ffff));
  RegisterCX := LEmuMemW(RegisterSS, (((RegisterBX) + ($4)) and $ffff));
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  begin

      RegisterAX := (RegisterAX and $ff00) or LEmuMemB(RegisterDS, RegisterSI);
      RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
  end;

  emuTemp1 := ((RegisterAX and $ff)) and $ff;
  emuTemp2 := LongInt(emuTemp1) < LongInt((((RegisterCX and $ff)) and $ff));
  emuTemp1 := (LongInt(emuTemp1) - LongInt((((RegisterCX and $ff)) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $80) <> 0;
  RegisterOverflowFlag := (LongInt(((RegisterAX and $ff)) xor ((RegisterCX and $ff))) and LongInt(((RegisterAX and $ff)) xor (emuTemp1)) and $80) <> 0;
  if RegisterCarryFlag or RegisterZeroFlag then goto emuL10;
  RegisterAX := (RegisterAX and $ff00) or ((RegisterCX and $ff) and $ff);
  emuL10:
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  begin

      LEmuSetB(RegisterES, RegisterDI, (RegisterAX and $ff));
      RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;
  end;

  RegisterCX := (RegisterCX and $ff00) or ((RegisterAX and $ff) and $ff);
  emuTemp3 := ((RegisterCX shr 8) and $ff) and $ff;
  emuTemp4 := False;
  emuTemp3 := (LongInt(emuTemp3) xor LongInt((((RegisterCX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp4;
  RegisterZeroFlag := (emuTemp3) = 0;
  RegisterSignFlag := ((emuTemp3) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := (RegisterCX and $ff) or ((emuTemp3 and $ff) shl 8);
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  while RegisterCX <> 0 do
  begin

      LEmuSetB(RegisterES, RegisterDI, LEmuMemB(RegisterDS, RegisterSI));
      RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
      RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;
      Dec(RegisterCX);
  end;

  RegisterDS := RegisterDX;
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
