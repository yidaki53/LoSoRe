procedure FUN_24dd_40ec(param_1: Word);
var emuStep: LongInt;
    emuTemp1: LongInt;
    emuTemp2: Boolean;
    emuTemp3: LongInt;
    emuTemp4: Boolean;
    emuTemp5: LongInt;
    emuTemp6: LongInt;
    emuTemp7: Boolean;
    emuTemp8: LongInt;
    emuTemp9: Boolean;
    emuTemp10: LongInt;
    emuTemp11: LongInt;
    emuTemp12: Boolean;
begin
  RegisterAX := Word(param_1);
  LEmuSetW(RegisterSS, ((RegisterSP + 4) and $ffff), Word(param_1));
  RegisterBX := RegisterSP;
  RegisterDI := LEmuMemW(RegisterSS, (((RegisterBX) + ($6)) and $ffff));
  RegisterES := LEmuMemW(RegisterSS, (((RegisterBX) + ($6) + ($2)) and $ffff));
  RegisterAX := (RegisterAX and $ff00) or (LEmuMemB(RegisterSS, (((RegisterBX) + ($4)) and $ffff)) and $ff);
  RegisterBX := (RegisterBX and $ff00) or ((RegisterAX and $ff) and $ff);
  emuTemp1 := ((RegisterBX shr 8) and $ff) and $ff;
  emuTemp2 := False;
  emuTemp1 := (LongInt(emuTemp1) xor LongInt((((RegisterBX shr 8) and $ff) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp2;
  RegisterZeroFlag := (emuTemp1) = 0;
  RegisterSignFlag := ((emuTemp1) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterBX := (RegisterBX and $ff) or ((emuTemp1 and $ff) shl 8);
  RegisterCX := (RegisterCX and $ff00) or ($3 and $ff);
  emuTemp5 := ((RegisterCX and $ff)) and $1f;
  emuTemp3 := (RegisterBX) and $ffff;
  if emuTemp5 = 0 then begin
    emuTemp4 := RegisterCarryFlag;
  end else if emuTemp5 >= 16 then begin
    emuTemp3 := 0;
    emuTemp4 := False;
    RegisterZeroFlag := True;
  end else begin
    emuTemp4 := ((emuTemp3) shr (emuTemp5 - 1)) and 1 <> 0;
    emuTemp3 := (emuTemp3 shr emuTemp5) and $ffff;
    RegisterZeroFlag := (emuTemp3) = 0;
  end;
  RegisterSignFlag := ((emuTemp3) and $8000) <> 0;
  RegisterOverflowFlag := False;
  RegisterBX := emuTemp3;
  RegisterCX := (RegisterCX and $ff00) or ((RegisterAX and $ff) and $ff);
  emuTemp6 := ((RegisterCX and $ff)) and $ff;
  emuTemp7 := False;
  emuTemp6 := (LongInt(emuTemp6) and LongInt((($7) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp7;
  RegisterZeroFlag := (emuTemp6) = 0;
  RegisterSignFlag := ((emuTemp6) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterCX := (RegisterCX and $ff00) or (emuTemp6 and $ff);
  RegisterAX := (RegisterAX and $ff00) or ($1 and $ff);
  emuTemp10 := ((RegisterCX and $ff)) and $1f;
  emuTemp8 := ((RegisterAX and $ff)) and $ff;
  if emuTemp10 = 0 then begin
    emuTemp9 := RegisterCarryFlag;
  end else if emuTemp10 >= 8 then begin
    emuTemp8 := 0;
    emuTemp9 := False;
    RegisterZeroFlag := True;
  end else begin
    emuTemp9 := ((emuTemp8) shr (8 - emuTemp10)) and 1 <> 0;
    emuTemp8 := (emuTemp8 shl emuTemp10) and $ff;
    RegisterZeroFlag := (emuTemp8) = 0;
  end;
  RegisterSignFlag := ((emuTemp8) and $80) <> 0;
  RegisterOverflowFlag := False;
  RegisterAX := (RegisterAX and $ff00) or (emuTemp8 and $ff);
  emuTemp11 := (LEmuMemB(RegisterES, (((RegisterBX) + (RegisterDI)) and $ffff))) and $ff;
  emuTemp12 := False;
  emuTemp11 := (LongInt(emuTemp11) or LongInt((((RegisterAX and $ff)) and $ff))) and $ff;
  RegisterCarryFlag := emuTemp12;
  RegisterZeroFlag := (emuTemp11) = 0;
  RegisterSignFlag := ((emuTemp11) and $80) <> 0;
  RegisterOverflowFlag := False;
  LEmuSetB(RegisterES, (((RegisterBX) + (RegisterDI)) and $ffff), emuTemp11);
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
