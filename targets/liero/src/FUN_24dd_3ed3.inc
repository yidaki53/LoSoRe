procedure FUN_24dd_3ed3(param_1: Word; param_2: Word; param_3: Word; param_4: Word);
label emuL11, emuL19, emuL23, emuL24;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
    emuTemp3: LongInt;
    emuTemp4: Boolean;
    emuTemp5: LongInt;
    emuTemp6: Boolean;
    emuTemp7: LongInt;
    emuTemp8: Boolean;
    emuTemp9: LongInt;
    emuTemp10: LongInt;
    emuTemp11: Boolean;
    emuTemp12: LongInt;
    emuTemp13: Boolean;
    emuTemp14: LongInt;
    emuTemp15: Boolean;
    emuTemp16: LongInt;
    emuTemp17: Boolean;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  RegisterCX := Word(param_3);
  RegisterDX := Word(param_4);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));
  LEmuSetW(RegisterSS, ((RegisterSP + 8) and $ffff), Word(param_3));
  LEmuSetW(RegisterSS, ((RegisterSP + 10) and $ffff), Word(param_4));
  RegisterDirectionFlag := False;
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($c)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($c) + ($2)) and $ffff));
  RegisterSI := LEmuMemW(RegisterSS, (((RegisterBX) + ($8)) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, (((RegisterBX) + ($8) + ($2)) and $ffff));
  RegisterAX := (RegisterAX and $ff00) or (LEmuMemB(RegisterDS, (((RegisterSI)) and $ffff)) and $ff);
  emuTemp1 := ((RegisterAX shr 8) and $ff) and $ff;
  emuTemp2 := False;
  emuTemp1 := (LongInt(emuTemp1) xor LongInt((((RegisterAX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterAX := (RegisterAX and $ff) or ((emuTemp1 and $ff) shl 8);
  RegisterCX := LEmuMemW(RegisterSS, (((RegisterBX) + ($6)) and $ffff));
  emuTemp3 := (RegisterCX) and $ffff;
  emuTemp4 := False;
  emuTemp3 := (LongInt(emuTemp3) or LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp4;
  RegisterZeroFlag := (emuTemp3) = 0;
  RegisterSignFlag := ((emuTemp3) and $8000) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := emuTemp3;
  if (not RegisterZeroFlag) and (RegisterSignFlag = RegisterOverflowFlag) then goto emuL11;
  RegisterCX := $1;
  emuL11:
  emuTemp5 := (RegisterSI) and $ffff;
  emuTemp6 := LongInt(emuTemp5) + LongInt(((RegisterCX) and $ffff)) > $ffff;
  emuTemp5 := (LongInt(emuTemp5) + LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp6;
  RegisterZeroFlag := (emuTemp5) = 0;
  RegisterSignFlag := ((emuTemp5) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((RegisterSI) xor (emuTemp5)) and LongInt((RegisterCX) xor (emuTemp5)) and $8000) <> 0;
  RegisterSI := emuTemp5;
  emuTemp7 := (RegisterAX) and $ffff;
  emuTemp8 := LongInt(emuTemp7) < LongInt(((RegisterCX) and $ffff));
  emuTemp7 := (LongInt(emuTemp7) - LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp8;
  RegisterZeroFlag := (emuTemp7) = 0;
  RegisterSignFlag := ((emuTemp7) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((RegisterAX) xor (RegisterCX)) and LongInt((RegisterAX) xor (emuTemp7)) and $8000) <> 0;
  RegisterAX := emuTemp7;
  if RegisterCarryFlag then goto emuL23;
  emuTemp9 := (LongInt(RegisterAX) + 1) and $ffff;
  RegisterZeroFlag := (emuTemp9) = 0;
  RegisterSignFlag := ((emuTemp9) and $8000) <> 0;
  RegisterOverflowFlag := (RegisterAX) = $7fff;
  RegisterAX := emuTemp9;
  RegisterCX := LEmuMemW(RegisterSS, (((RegisterBX) + ($4)) and $ffff));
  emuTemp10 := (RegisterCX) and $ffff;
  emuTemp11 := False;
  emuTemp10 := (LongInt(emuTemp10) or LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp11;
  RegisterZeroFlag := (emuTemp10) = 0;
  RegisterSignFlag := ((emuTemp10) and $8000) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := emuTemp10;
  if RegisterSignFlag = RegisterOverflowFlag then goto emuL19;
  emuTemp12 := (RegisterCX) and $ffff;
  emuTemp13 := False;
  emuTemp12 := (LongInt(emuTemp12) xor LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp13;
  RegisterZeroFlag := (emuTemp12) = 0;
  RegisterSignFlag := ((emuTemp12) and $8000) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := emuTemp12;
  emuL19:
  emuTemp14 := (RegisterAX) and $ffff;
  emuTemp15 := LongInt(emuTemp14) < LongInt(((RegisterCX) and $ffff));
  emuTemp14 := (LongInt(emuTemp14) - LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp15;
  RegisterZeroFlag := (emuTemp14) = 0;
  RegisterSignFlag := ((emuTemp14) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((RegisterAX) xor (RegisterCX)) and LongInt((RegisterAX) xor (emuTemp14)) and $8000) <> 0;
  if RegisterCarryFlag or RegisterZeroFlag then goto emuL24;
  RegisterAX := RegisterCX;
  goto emuL24;
  emuL23:
  emuTemp16 := (RegisterAX) and $ffff;
  emuTemp17 := False;
  emuTemp16 := (LongInt(emuTemp16) xor LongInt(((RegisterAX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp17;
  RegisterZeroFlag := (emuTemp16) = 0;
  RegisterSignFlag := ((emuTemp16) and $8000) <> 0;
  RegisterOverflowFlag := False;
  RegisterAX := emuTemp16;
  emuL24:
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  begin

      LEmuSetB(RegisterES, RegisterDI, (RegisterAX and $ff));
      RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;
  end;

  RegisterCX := RegisterAX;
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
