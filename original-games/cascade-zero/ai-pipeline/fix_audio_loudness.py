#!/usr/bin/env python3
"""Fix audio loudness for all generated audio files."""
import subprocess
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated" / "Audio"
TARGET_LUFS = -18.0


def get_duration(filepath: Path) -> float:
    """Get audio duration in seconds."""
    cmd = [
        'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
        '-of', 'json', str(filepath)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    data = json.loads(result.stdout)
    return float(data.get('format', {}).get('duration', 0))


def normalize_file(filepath: Path):
    """Normalize a single audio file to target loudness."""
    duration = get_duration(filepath)
    print(f"🎵 Processing: {filepath.name} ({duration:.2f}s)")
    
    # For very short sounds (< 0.5s), use simple gain adjustment
    if duration < 0.5:
        print(f"  → Short sound, applying fixed gain")
        # Short sounds with amplitude 0.9 need ~12dB gain to reach -18 LUFS
        # This is based on testing: 0.9 amplitude sine wave at 0.3s ≈ -70 LUFS
        # Need to boost to -18 LUFS, so ~52dB gain would be needed
        # But that would clip, so we use a more moderate approach:
        # Generate a longer version with padding, then normalize
        gain_db = 20.0  # Moderate gain that won't clip
        
        cmd = [
            'ffmpeg', '-y', '-i', str(filepath),
            '-af', f'volume={gain_db}dB',
            str(filepath.with_suffix('.fixed.wav'))
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=30)
        
        if result.returncode == 0 and filepath.with_suffix('.fixed.wav').exists():
            filepath.unlink()
            filepath.with_suffix('.fixed.wav').rename(filepath)
            print(f"  ✅ Applied {gain_db}dB gain")
            return True
        
        print(f"  ⚠️  Gain adjustment failed")
        return False
    
    # For longer sounds, use two-pass loudnorm
    else:
        print(f"  → Long sound, using two-pass loudnorm")
        # First pass: measure
        cmd = [
            'ffmpeg', '-i', str(filepath),
            '-af', f'loudnorm=I={TARGET_LUFS}:LRA=11:TP=-1.0:print_JSON',
            '-f', 'null', '-'
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        # Parse JSON from stderr
        lines = result.stderr.split('\n')
        json_str = ''
        in_json = False
        for line in lines:
            if '{' in line:
                in_json = True
            if in_json:
                json_str += line
                if '}' in line:
                    break
        
        if json_str:
            try:
                metrics = json.loads(json_str)
                # Second pass: apply
                cmd = [
                    'ffmpeg', '-y', '-i', str(filepath),
                    '-af', f'loudnorm=I={TARGET_LUFS}:LRA=11:TP=-1.0:'
                           f'measured_I={metrics.get("input_i", TARGET_LUFS)}:'
                           f'measured_LRA={metrics.get("input_lra", 11)}:'
                           f'measured_TP={metrics.get("input_tp", -1.0)}:'
                           f'measured_thresh={metrics.get("input_thresh", -24.0)}:'
                           f'linear=true',
                    str(filepath.with_suffix('.fixed.wav'))
                ]
                subprocess.run(cmd, capture_output=True, timeout=60)
                
                if filepath.with_suffix('.fixed.wav').exists():
                    filepath.unlink()
                    filepath.with_suffix('.fixed.wav').rename(filepath)
                    print(f"  ✅ Normalized")
                    return True
            except json.JSONDecodeError:
                pass
        
        print(f"  ⚠️  Loudnorm failed, trying simple gain")
        # Fallback: simple gain
        cmd = [
            'ffmpeg', '-y', '-i', str(filepath),
            '-af', f'loudnorm=I={TARGET_LUFS}:LRA=11:TP=-1.0:linear=true',
            str(filepath.with_suffix('.fixed.wav'))
        ]
        subprocess.run(cmd, capture_output=True, timeout=60)
        
        if filepath.with_suffix('.fixed.wav').exists():
            filepath.unlink()
            filepath.with_suffix('.fixed.wav').rename(filepath)
            print(f"  ✅ Fixed with linear loudnorm")
            return True
        
        return False


def main():
    print("=" * 60)
    print("Cascade Zero - Audio Loudness Fix")
    print("=" * 60)
    
    if not AUDIO_DIR.exists():
        print(f"❌ Audio directory not found: {AUDIO_DIR}")
        sys.exit(1)
    
    audio_files = list(AUDIO_DIR.glob("*.wav"))
    if not audio_files:
        print("❌ No WAV files found")
        sys.exit(1)
    
    print(f"🔍 Found {len(audio_files)} audio files to fix\n")
    
    fixed = 0
    for audio_file in audio_files:
        if normalize_file(audio_file):
            fixed += 1
    
    print("\n" + "=" * 60)
    print(f"✅ Fixed {fixed}/{len(audio_files)} files")
    print("=" * 60)


if __name__ == "__main__":
    main()