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
procedure LEmuSetFlagBit(maskValue: LongInt; flagValue: Boolean);
begin
  if flagValue then
    RegisterFlagsWord := RegisterFlagsWord or Word(maskValue)
  else
    RegisterFlagsWord := RegisterFlagsWord and Word(maskValue xor $ffff);
end;
procedure LEmuSetCarryFlag(flagValue: Boolean);
begin
  RegisterCarryFlag := flagValue;
  LEmuSetFlagBit($1, flagValue);
end;
procedure LEmuSetParityFlag(flagValue: Boolean);
begin
  RegisterParityFlag := flagValue;
  LEmuSetFlagBit($4, flagValue);
end;
procedure LEmuSetZeroFlag(flagValue: Boolean);
begin
  RegisterZeroFlag := flagValue;
  LEmuSetFlagBit($40, flagValue);
end;
procedure LEmuSetSignFlag(flagValue: Boolean);
begin
  RegisterSignFlag := flagValue;
  LEmuSetFlagBit($80, flagValue);
end;
procedure LEmuSetDirectionFlag(flagValue: Boolean);
begin
  RegisterDirectionFlag := flagValue;
  LEmuSetFlagBit($400, flagValue);
end;
procedure LEmuSetOverflowFlag(flagValue: Boolean);
begin
  RegisterOverflowFlag := flagValue;
  LEmuSetFlagBit($800, flagValue);
end;
procedure LEmuSetResultFlags(valueWord: LongInt; carryValue, overflowValue: Boolean);
var bitIndex: LongInt; parityValue: Boolean;
begin
  RegisterFlagsWord := (RegisterFlagsWord or $2) and $ffc7;
  LEmuSetCarryFlag(carryValue);
  LEmuSetZeroFlag((valueWord and $ffff) = 0);
  LEmuSetSignFlag((valueWord and $8000) <> 0);
  LEmuSetOverflowFlag(overflowValue);
  parityValue := True;
  for bitIndex := 0 to 7 do
    if ((valueWord shr bitIndex) and 1) <> 0 then parityValue := not parityValue;
  LEmuSetParityFlag(parityValue);
end;
procedure LEmuSetFlagsWord(valueWord: Word);
begin
  RegisterFlagsWord := ((valueWord and $0fff) or $7002) and $ffd7;
  RegisterCarryFlag := (valueWord and $1) <> 0;
  RegisterParityFlag := (valueWord and $4) <> 0;
  RegisterZeroFlag := (valueWord and $40) <> 0;
  RegisterSignFlag := (valueWord and $80) <> 0;
  RegisterDirectionFlag := (valueWord and $400) <> 0;
  RegisterOverflowFlag := (valueWord and $800) <> 0;
end;
procedure LEmuDosInt21;
{ Bounded model of the 0x21 file services, from measured DOSBox semantics.
  Only close ($3E), lseek ($42) and write ($40) are modelled; every other
  service is an explicit no-op gap counted in DosUnmodeledServiceCount.
  Errors set CF and AX=code while preserving the other flags; SI/DI/BP/SP
  and the segment registers are never touched. }
var
  service: Byte;
  handle: Word;
  mode: Byte;
  offset: LongInt;
  newPos: LongInt;
  errCode: Byte;
  modelled: Boolean;
begin
  service := (RegisterAX shr 8) and $FF;
  modelled := True;
  errCode := 0;
  case service of
    $3E:
      begin
        handle := RegisterBX;
        if handle > 255 then
          errCode := 6
        else if not DosHandleOpen[handle] then
          errCode := 6
        else
          DosHandleOpen[handle] := False;
      end;
    $42:
      begin
        handle := RegisterBX;
        mode := RegisterAX and $FF;
        if mode > 2 then
          errCode := 6
        else if handle > 255 then
          errCode := 6
        else if not DosHandleOpen[handle] then
          errCode := 6
        else if handle <= 4 then
          begin
            RegisterAX := 0;
            RegisterDX := 0;
          end
        else
          begin
            if (RegisterCX and $8000) <> 0 then
              offset := LEmuSigned16(RegisterCX) * $10000 + RegisterDX
            else
              offset := LongInt(RegisterCX) * $10000 + RegisterDX;
            if mode = 0 then
              newPos := offset
            else if mode = 1 then
              newPos := DosHandlePosition[handle] + offset
            else
              newPos := DosHandleSize[handle] + offset;
            DosHandlePosition[handle] := newPos;
            RegisterAX := Word(newPos and $FFFF);
            RegisterDX := Word((newPos shr 16) and $FFFF);
          end;
      end;
    $40:
      begin
        handle := RegisterBX;
        if handle > 255 then
          errCode := 6
        else if not DosHandleOpen[handle] then
          errCode := 6
        else if not DosHandleWritable[handle] then
          errCode := 5
        else
          begin
            DosHandlePosition[handle] := DosHandlePosition[handle] + RegisterCX;
            RegisterAX := RegisterCX;
          end;
      end;
  else
    modelled := False;
    Inc(DosUnmodeledServiceCount);
  end;
  if modelled then
  begin
    if errCode <> 0 then
      begin
        RegisterAX := errCode;
        LEmuSetCarryFlag(True);
      end
    else
      LEmuSetCarryFlag(False);
  end;
end;
{$DEFINE LEMU_RUNTIME_HELPERS}
{$ENDIF}
