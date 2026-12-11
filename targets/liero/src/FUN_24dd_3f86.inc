procedure FUN_24dd_3f86(param_1: Longint; param_2: Longint);
label emuL12, emuL17, emuL18;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: LongInt;
    emuTemp3: Boolean;
    emuTemp4: LongInt;
    emuTemp5: Boolean;
    emuTemp6: LongInt;
    emuTemp7: Boolean;
    emuTemp8: LongInt;
    emuTemp9: LongInt;
    emuTemp10: LongInt;
    emuTemp11: Boolean;
    emuTemp12: Boolean;
    emuTemp13: Boolean;
    emuTemp14: LongInt;
    emuTemp15: LongInt;
    emuTemp16: Boolean;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_1 shr 16));
  LEmuSetW(RegisterSS, ((RegisterSP + 8) and $ffff), Word(param_2));
  LEmuSetW(RegisterSS, ((RegisterSP + 10) and $ffff), Word(param_2 shr 16));
  RegisterDirectionFlag := False;
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterSI := LEmuMemW(RegisterSS, (((RegisterBX) + ($8)) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, (((RegisterBX) + ($8) + ($2)) and $ffff));
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($4)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($4) + ($2)) and $ffff));
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  begin

      RegisterAX := (RegisterAX and $ff00) or LEmuMemB(RegisterDS, RegisterSI);
      RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
  end;

  RegisterAX := (RegisterAX and $ff) or ((LEmuMemB(RegisterES, (((RegisterDI)) and $ffff)) and $ff) shl 8);
  emuTemp1 := (LongInt(RegisterDI) + 1) and $ffff;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $8000) <> 0;
  RegisterOverflowFlag := (RegisterDI) = $7fff;
  RegisterDI := emuTemp1;
  RegisterCX := (RegisterCX and $ff00) or ((RegisterAX and $ff) and $ff);
  emuTemp2 := ((RegisterCX and $ff)) and $ff;
  emuTemp3 := LongInt(emuTemp2) < LongInt((((RegisterAX shr 8) and $ff) and $ff));
  emuTemp2 := (LongInt(emuTemp2) - LongInt((((RegisterAX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp3;
  RegisterZeroFlag := (emuTemp2) = 0;
  RegisterSignFlag := ((emuTemp2) and $80) <> 0;
  RegisterOverflowFlag := (LongInt(((RegisterCX and $ff)) xor ((RegisterAX shr 8) and $ff)) and LongInt(((RegisterCX and $ff)) xor (emuTemp2)) and $80) <> 0;
  if RegisterCarryFlag or RegisterZeroFlag then goto emuL12;
  RegisterCX := (RegisterCX and $ff00) or ((RegisterAX shr 8) and $ff and $ff);
  emuL12:
  emuTemp4 := ((RegisterCX and $ff)) and $ff;
  emuTemp5 := False;
  emuTemp4 := (LongInt(emuTemp4) or LongInt((((RegisterCX and $ff)) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp5;
  RegisterZeroFlag := (emuTemp4) = 0;
  RegisterSignFlag := ((emuTemp4) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := (RegisterCX and $ff00) or (emuTemp4 and $ff);
  if RegisterZeroFlag then goto emuL17;
  emuTemp6 := ((RegisterCX shr 8) and $ff) and $ff;
  emuTemp7 := False;
  emuTemp6 := (LongInt(emuTemp6) xor LongInt((((RegisterCX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp7;
  RegisterZeroFlag := (emuTemp6) = 0;
  RegisterSignFlag := ((emuTemp6) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := (RegisterCX and $ff) or ((emuTemp6 and $ff) shl 8);
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  while (RegisterCX <> 0) and RegisterZeroFlag do
  begin

      emuTemp8 := LongInt(LEmuMemB(RegisterDS, RegisterSI));
      emuTemp9 := LongInt(LEmuMemB(RegisterES, RegisterDI));
      emuTemp10 := (emuTemp8 - emuTemp9) and $ff;
      emuTemp11 := emuTemp8 < emuTemp9;
      emuTemp12 := ((emuTemp8 xor emuTemp9) and (emuTemp8 xor emuTemp10) and $80) <> 0;
      RegisterCarryFlag := emuTemp11;
      RegisterZeroFlag := (emuTemp10 and $ff) = 0;
      RegisterSignFlag := ((emuTemp10) and $80) <> 0;
      RegisterOverflowFlag := emuTemp12;
      emuTemp13 := True;
      emuTemp14 := emuTemp10 and $ff;
      if ((emuTemp14 shr 0) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 1) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 2) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 3) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 4) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 5) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 6) and 1) <> 0 then emuTemp13 := not emuTemp13;
      if ((emuTemp14 shr 7) and 1) <> 0 then emuTemp13 := not emuTemp13;
      RegisterParityFlag := emuTemp13;
      RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
      RegisterDI := (LongInt(RegisterDI) + emuStep * 1) and $ffff;
      Dec(RegisterCX);
  end;

  if not RegisterZeroFlag then goto emuL18;
  emuL17:
  emuTemp15 := ((RegisterAX and $ff)) and $ff;
  emuTemp16 := LongInt(emuTemp15) < LongInt((((RegisterAX shr 8) and $ff) and $ff));
  emuTemp15 := (LongInt(emuTemp15) - LongInt((((RegisterAX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp16;
  RegisterZeroFlag := (emuTemp15) = 0;
  RegisterSignFlag := ((emuTemp15) and $80) <> 0;
  RegisterOverflowFlag := (LongInt(((RegisterAX and $ff)) xor ((RegisterAX shr 8) and $ff)) and LongInt(((RegisterAX and $ff)) xor (emuTemp15)) and $80) <> 0;
  emuL18:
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
