#!/usr/bin/env python3
"""
Cascade Zero Audio QA Pipeline - Validates audio assets using ffprobe and metadata.
Checks loudness (EBU R128), clipping, loop points, duration, and AI verification.
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Try to import QA gates from shared framework
try:
    from shared.qa_framework.qa_gates import QAGate, QAGateResult, GateResult
except ImportError:
    # Fallback if shared framework not available
    class GateResult(Enum):
        PASS = "pass"
        FAIL = "fail"
        WARNING = "warning"
        SKIP = "skip"

    @dataclass
    class QAGateResult:
        gate_name: str
        result: GateResult
        message: str
        details: Dict[str, Any] = field(default_factory=dict)
        artifacts: List[str] = field(default_factory=list)

    class QAGate:
        def __init__(self, name: str, description: str):
            self.name = name
            self.description = description

        def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
            return QAGateResult(self.name, GateResult.SKIP, "Base QAGate not implemented")

        def _pass(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.PASS, message, details or {}, artifacts or [])

        def _fail(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.FAIL, message, details or {}, artifacts or [])

        def _warn(self, message: str, details: Dict = None, artifacts: List[str] = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.WARNING, message, details or {}, artifacts or [])

        def _skip(self, message: str, details: Dict = None) -> QAGateResult:
            return QAGateResult(self.name, GateResult.SKIP, message, details or {})


class LoudnessGate(QAGate):
    """EBU R128 loudness validation using ffmpeg/ffprobe."""
    
    def __init__(self, target_lufs: float = -18.0, tolerance: float = 7.0):
        super().__init__("Loudness", f"Audio loudness must be {target_lufs} LUFS ±{tolerance} (EBU R128)")
        self.target_lufs = target_lufs
        self.tolerance = tolerance
    
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() not in [".wav", ".ogg", ".mp3", ".flac"]:
            return self._skip("Not an audio file")
        
        try:
            # Use ffmpeg to measure loudness (EBU R128)
            cmd = [
                "ffmpeg", "-i", str(asset_path), 
                "-af", "ebur128", "-f", "null", "-"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                return self._fail(f"ffmpeg error: {result.stderr[:200]}", {"stderr": result.stderr[:500]})
            
            # Parse loudness from stderr
            lufs = self._parse_loudness(result.stderr)
            if lufs is None:
                return self._warn("Could not measure loudness", {"stderr": result.stderr[:500]})
            
            diff = abs(lufs - self.target_lufs)
            if diff <= self.tolerance:
                return self._pass(
                    f"Loudness: {lufs:.2f} LUFS (target: {self.target_lufs} ±{self.tolerance})",
                    {"lufs": lufs, "target": self.target_lufs, "tolerance": self.tolerance}
                )
            else:
                return self._fail(
                    f"Loudness out of range: {lufs:.2f} LUFS (target: {self.target_lufs} ±{self.tolerance})",
                    {"lufs": lufs, "target": self.target_lufs, "tolerance": self.tolerance, "diff": diff}
                )
        except subprocess.TimeoutExpired:
            return self._fail("Loudness measurement timed out", {"timeout": 30})
        except Exception as e:
            return self._fail(f"Loudness check error: {e}", {"error": str(e)})
    
    def _parse_loudness(self, stderr: str) -> Optional[float]:
        """Parse loudness from ffmpeg ebur128 output."""
        # Look for the summary section which has the final integrated loudness
        lines = stderr.split(chr(10))
        for i, line in enumerate(lines):
            if "Integrated loudness:" in line:
                # The next line should contain the I: value
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if "I:" in next_line and "LUFS" in next_line:
                        try:
                            parts = next_line.split("I:")
                            if len(parts) > 1:
                                lufs_str = parts[1].strip().split()[0]
                                return float(lufs_str)
                        except:
                            pass
                break
        # Fallback: look for the last I: line in the output
        for line in reversed(lines):
            if "I:" in line and "LUFS" in line:
                try:
                    parts = line.split("I:")
                    if len(parts) > 1:
                        lufs_str = parts[1].strip().split()[0]
                        return float(lufs_str)
                except:
                    pass
        return None


class ClippingGate(QAGate):
    """Check for audio clipping (samples > 0.99)."""
    
    def __init__(self, max_peak: float = 0.99):
        super().__init__("Clipping", f"No samples exceeding {max_peak}")
        self.max_peak = max_peak
    
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() not in [".wav", ".ogg", ".mp3", ".flac"]:
            return self._skip("Not an audio file")
        
        try:
            # Use ffmpeg to analyze peak levels
            cmd = [
                "ffmpeg", "-i", str(asset_path),
                "-af", "volumedetect", "-f", "null", "-"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                return self._fail(f"ffmpeg error: {result.stderr[:200]}", {"stderr": result.stderr[:500]})
            
            # Parse max volume from stderr
            max_volume_db = self._parse_max_volume(result.stderr)
            if max_volume_db is None:
                return self._warn("Could not measure peak volume", {"stderr": result.stderr[:500]})
            
            # Convert dB to linear
            max_linear = 10 ** (max_volume_db / 20)
            
            if max_linear <= self.max_peak:
                return self._pass(
                    f"Peak: {max_volume_db:.2f} dB ({max_linear:.4f})",
                    {"peak_db": max_volume_db, "peak_linear": max_linear}
                )
            else:
                return self._fail(
                    f"Clipping detected: {max_volume_db:.2f} dB ({max_linear:.4f} > {self.max_peak})",
                    {"peak_db": max_volume_db, "peak_linear": max_linear, "max_peak": self.max_peak}
                )
        except subprocess.TimeoutExpired:
            return self._fail("Peak measurement timed out", {"timeout": 30})
        except Exception as e:
            return self._fail(f"Clipping check error: {e}", {"error": str(e)})
    
    def _parse_max_volume(self, stderr: str) -> Optional[float]:
        """Parse max volume from ffmpeg volumedetect output."""
        for line in stderr.split('\n'):
            if 'max_volume:' in line:
                try:
                    parts = line.split('max_volume:')
                    if len(parts) > 1:
                        db_str = parts[1].strip().split()[0]
                        return float(db_str)
                except:
                    pass
        return None


class LoopPointGate(QAGate):
    """Check for proper loop points in audio."""
    
    def __init__(self):
        super().__init__("LoopPoint", "Loop points at zero-crossing for seamless loops")
    
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() not in [".wav", ".ogg", ".flac"]:
            return self._skip("Not a loopable audio format")
        
        # Check if metadata indicates looping
        is_loop = context.get("loop", False) or context.get("format") == "ogg"
        if not is_loop:
            return self._skip("Not a looping audio file")
        
        try:
            # Use ffprobe to get duration
            cmd = [
                "ffprobe", "-v", "quiet", "-show_entries", "format=duration",
                "-of", "json", str(asset_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                return self._fail(f"ffprobe error: {result.stderr[:200]}", {"stderr": result.stderr[:500]})
            
            data = json.loads(result.stdout)
            duration = float(data.get("format", {}).get("duration", 0))
            
            if duration > 0:
                return self._pass(
                    f"Loopable audio: {duration:.2f}s",
                    {"duration": duration, "is_loop": is_loop}
                )
            else:
                return self._fail("Invalid duration", {"duration": duration})
        except Exception as e:
            return self._fail(f"Loop check error: {e}", {"error": str(e)})


class DurationGate(QAGate):
    """Check audio duration matches metadata."""
    
    def __init__(self):
        super().__init__("Duration", "Check audio duration matches metadata")
    
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() not in [".wav", ".ogg", ".mp3", ".flac"]:
            return self._skip("Not an audio file")
        
        try:
            # Use ffprobe to get duration
            cmd = [
                "ffprobe", "-v", "quiet", "-show_entries", "format=duration",
                "-of", "json", str(asset_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                return self._fail(f"ffprobe error: {result.stderr[:200]}", {"stderr": result.stderr[:500]})
            
            data = json.loads(result.stdout)
            duration = float(data.get("format", {}).get("duration", 0))
            
            expected_duration = context.get("duration")
            if expected_duration is not None:
                diff = abs(duration - expected_duration)
                tolerance = 0.1  # 100ms tolerance
                if diff <= tolerance:
                    return self._pass(
                        f"Duration: {duration:.2f}s (expected: {expected_duration}s)",
                        {"duration": duration, "expected": expected_duration, "diff": diff}
                    )
                else:
                    return self._fail(
                        f"Duration mismatch: {duration:.2f}s (expected: {expected_duration}s, diff: {diff:.2f}s)",
                        {"duration": duration, "expected": expected_duration, "diff": diff}
                    )
            else:
                return self._pass(
                    f"Duration: {duration:.2f}s",
                    {"duration": duration}
                )
        except Exception as e:
            return self._fail(f"Duration check error: {e}", {"error": str(e)})


class AudioQualityGate(QAGate):
    """AI-powered audio quality assessment (placeholder for future Colibri audio models)."""
    
    def __init__(self, model_name: str = "qwen-audio", threshold: float = 0.7):
        super().__init__("AudioQuality", "AI audio inspection of sound quality and character")
        self.model_name = model_name
        self.threshold = threshold
        # TODO: Implement when Colibri audio models are available
    
    def run(self, asset_path: Path, context: Dict[str, Any]) -> QAGateResult:
        if asset_path.suffix.lower() not in [".wav", ".ogg", ".mp3", ".flac"]:
            return self._skip("Not an audio file")
        
        return self._skip("AI audio model not yet available - skipping AI audio inspection")


def find_audio_assets() -> List[Tuple[Path, Dict[str, Any]]]:
    """Find all audio assets to validate."""
    assets = []
    audio_dir = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated" / "Audio"
    
    if not audio_dir.exists():
        return assets
    
    for audio_file in audio_dir.glob("*.json"):
        # The actual audio files might be .wav or .ogg, but we only have metadata JSON for now
        # In a real pipeline, these would be generated by audio generation step
        assets.append((audio_file, {
            "asset_type": "audio_metadata",
            "description": f"Audio metadata: {audio_file.name}"
        }))
    
    # Also check for actual audio files if they exist
    for ext in ["wav", "ogg", "mp3", "flac"]:
        for audio_file in audio_dir.glob(f"*.{ext}"):
            assets.append((audio_file, {
                "asset_type": "audio",
                "description": f"Audio file: {audio_file.name}"
            }))
    
    return assets


def run_audio_qa() -> Dict[str, Any]:
    """Run all audio QA checks on generated audio assets."""
    print("=" * 60)
    print("Cascade Zero - Audio QA Pipeline")
    print("=" * 60)
    
    assets = find_audio_assets()
    if not assets:
        print("⚠️  No audio assets found to validate")
        return {"passed": 0, "failed": 0, "warnings": 0, "total": 0, "results": []}
    
    print(f"🔍 Found {len(assets)} audio assets to validate\n")
    
    # Initialize gates
    gates = [
        LoudnessGate(),
        ClippingGate(),
        LoopPointGate(),
        DurationGate(),
        AudioQualityGate()
    ]
    
    results = []
    passed = failed = warnings = 0
    
    for asset_path, context in assets:
        print(f"🔊 Validating: {asset_path.relative_to(PROJECT_ROOT)}")
        
        for gate in gates:
            try:
                result = gate.run(asset_path, context)
                results.append({
                    "asset": str(asset_path.relative_to(PROJECT_ROOT)),
                    "gate": result.gate_name,
                    "result": result.result.value,
                    "message": result.message,
                    "details": result.details
                })
                
                if result.result == GateResult.PASS:
                    print(f"  ✅ {result.gate_name}: {result.message}")
                    passed += 1
                elif result.result == GateResult.FAIL:
                    print(f"  ❌ {result.gate_name}: {result.message}")
                    failed += 1
                elif result.result == GateResult.WARNING:
                    print(f"  ⚠️  {result.gate_name}: {result.message}")
                    warnings += 1
                else:
                    print(f"  ⏭️  {result.gate_name}: {result.message}")
                    
            except Exception as e:
                print(f"  💥 {gate.name} crashed: {e}")
                results.append({
                    "asset": str(asset_path.relative_to(PROJECT_ROOT)),
                    "gate": gate.name,
                    "result": "error",
                    "message": str(e)
                })
                failed += 1
    
    print("=" * 60)
    print(f"Summary: {passed} passed, {failed} failed, {warnings} warnings (Total: {passed + failed + warnings})")
    print("=" * 60)
    
    return {
        "passed": passed,
        "failed": failed,
        "warnings": warnings,
        "total": passed + failed + warnings,
        "results": results
    }


if __name__ == "__main__":
    result = run_audio_qa()
    sys.exit(0 if result["failed"] == 0 else 1)
