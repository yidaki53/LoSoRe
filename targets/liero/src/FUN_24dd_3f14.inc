procedure FUN_24dd_3f14(param_1: Word; param_2: Word);
label emuL13;
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
    emuTemp3: LongInt;
    emuTemp4: Boolean;
    emuTemp5: LongInt;
    emuTemp6: LongInt;
    emuTemp7: LongInt;
    emuTemp8: Boolean;
    emuTemp9: LongInt;
begin
  RegisterAX := Word(param_1);
  RegisterBX := Word(param_2);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  LEmuSetW(RegisterSS, ((RegisterSP + 6) and $ffff), Word(param_2));
  RegisterDirectionFlag := False;
  RegisterBX := RegisterSP;
  RegisterDX := RegisterDS;
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($8)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($8) + ($2)) and $ffff));
  RegisterSI := LEmuMemW(RegisterSS, (((RegisterBX) + ($4)) and $ffff));
  RegisterDS := LEmuMemW(RegisterSS, (((RegisterBX) + ($4) + ($2)) and $ffff));
  RegisterCX := (RegisterCX and $ff00) or (LEmuMemB(RegisterES, (((RegisterDI)) and $ffff)) and $ff);
  emuTemp1 := ((RegisterCX shr 8) and $ff) and $ff;
  emuTemp2 := False;
  emuTemp1 := (LongInt(emuTemp1) xor LongInt((((RegisterCX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := (RegisterCX and $ff) or ((emuTemp1 and $ff) shl 8);
  emuStep := 1;
  if RegisterDirectionFlag then emuStep := -1;
  begin

      RegisterAX := (RegisterAX and $ff00) or LEmuMemB(RegisterDS, RegisterSI);
      RegisterSI := (LongInt(RegisterSI) + emuStep * 1) and $ffff;
  end;

  emuTemp3 := (LEmuMemB(RegisterES, (((RegisterDI)) and $ffff))) and $ff;
  emuTemp4 := LongInt(emuTemp3) + LongInt((((RegisterAX and $ff)) and $ff)) > $ff;
  emuTemp3 := (LongInt(emuTemp3) + LongInt((((RegisterAX and $ff)) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp4;
  RegisterZeroFlag := (emuTemp3) = 0;
  RegisterSignFlag := ((emuTemp3) and $80) <> 0;
  RegisterOverflowFlag := (LongInt((LEmuMemB(RegisterES, (((RegisterDI)) and $ffff))) xor (emuTemp3)) and LongInt(((RegisterAX and $ff)) xor (emuTemp3)) and $80) <> 0;
  LEmuSetB(RegisterES, (((RegisterDI)) and $ffff), emuTemp3);
  if not RegisterCarryFlag then goto emuL13;
  LEmuSetB(RegisterES, (((RegisterDI)) and $ffff), $ff);
  RegisterAX := (RegisterAX and $ff00) or ((RegisterCX and $ff) and $ff);
  emuTemp5 := ((RegisterAX and $ff)) and $ff;
  RegisterOverflowFlag := False;
  emuTemp6 := LongInt(not emuTemp5) and $ff;
  RegisterSignFlag := ((emuTemp6) and $80) <> 0;
  RegisterAX := (RegisterAX and $ff00) or (emuTemp6 and $ff);
  emuL13:
  emuTemp7 := (RegisterDI) and $ffff;
  emuTemp8 := LongInt(emuTemp7) + LongInt(((RegisterCX) and $ffff)) > $ffff;
  emuTemp7 := (LongInt(emuTemp7) + LongInt(((RegisterCX) and $ffff))) and $ffff;
  RegisterCarryFlag := emuTemp8;
  RegisterZeroFlag := (emuTemp7) = 0;
  RegisterSignFlag := ((emuTemp7) and $8000) <> 0;
  RegisterOverflowFlag := (LongInt((RegisterDI) xor (emuTemp7)) and LongInt((RegisterCX) xor (emuTemp7)) and $8000) <> 0;
  RegisterDI := emuTemp7;
  emuTemp9 := (LongInt(RegisterDI) + 1) and $ffff;
  RegisterZeroFlag := (emuTemp9) = 0;
  RegisterSignFlag := ((emuTemp9) and $8000) <> 0;
  RegisterOverflowFlag := (RegisterDI) = $7fff;
  RegisterDI := emuTemp9;
  RegisterCX := (RegisterCX and $ff00) or ((RegisterAX and $ff) and $ff);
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
