#!/usr/bin/env python3
"""Cascade Zero AI Asset Generator - Headless Blender Pipeline."""
import subprocess
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BLENDER_PATH = "/snap/bin/blender"  # Snap-installed Blender 5.3.0
SCRIPTS_DIR = PROJECT_ROOT / "blender" / "scripts"
GENERATED_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"
AUDIO_DIR = GENERATED_DIR / "Audio"
TILES_DIR = GENERATED_DIR / "Tiles"
SPRITES_DIR = GENERATED_DIR / "Sprites"

def ensure_directories():
    """Create necessary output directories."""
    for d in [AUDIO_DIR, TILES_DIR, SPRITES_DIR / "Ember", SPRITES_DIR / "Tiles", SPRITES_DIR / "Effects"]:
        d.mkdir(parents=True, exist_ok=True)

def render_blender_assets():
    """Run Blender headless to generate all sprites."""
    print("🎨 Rendering 3D models to 2D sprites (headless Blender)...")
    
    scripts = [
        "render_ember.py",
        "render_tiles.py",
        "render_effects.py"
    ]
    
    for script in scripts:
        script_path = SCRIPTS_DIR / script
        if not script_path.exists():
            print(f"⚠️  Script not found: {script_path}")
            continue
            
        print(f"  Running {script}...")
        cmd = [
            BLENDER_PATH,
            "--background",
            "--python", str(script_path)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
            if result.returncode != 0:
                print(f"❌ Blender error in {script}:")
                print(result.stderr[-1000:])  # Last 1000 chars
                return False
            print(f"  ✅ {script} completed")
        except subprocess.TimeoutExpired:
            print(f"❌ {script} timed out")
            return False
        except Exception as e:
            print(f"❌ Error running {script}: {e}")
            return False
    
    return True

def normalize_loudness(input_path: Path, target_lufs: float = -18.0):
    """Normalize audio loudness using ffmpeg loudnorm filter."""
    try:
        import subprocess
        import json
        output_path = input_path.with_suffix('.normalized.wav')
        
        # Two-pass loudnorm
        measure_cmd = [
            'ffmpeg', '-i', str(input_path),
            '-af', f'loudnorm=I={target_lufs}:LRA=11:TP=-1.0:print_JSON',
            '-f', 'null', '-'
        ]
        result = subprocess.run(measure_cmd, capture_output=True, text=True, timeout=60)
        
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
                normalize_cmd = [
                    'ffmpeg', '-y', '-i', str(input_path),
                    '-af', f'loudnorm=I={target_lufs}:LRA=11:TP=-1.0:'
                           f'measured_I={metrics.get("input_i", target_lufs)}:'
                           f'measured_LRA={metrics.get("input_lra", 11)}:'
                           f'measured_TP={metrics.get("input_tp", -1.0)}:'
                           f'measured_thresh={metrics.get("input_thresh", -24.0)}:'
                           f'linear=true',
                    str(output_path)
                ]
                subprocess.run(normalize_cmd, capture_output=True, timeout=60)
                if output_path.exists():
                    input_path.unlink()
                    output_path.rename(input_path)
                    return True
            except (json.JSONDecodeError, KeyError):
                pass
        return False
    except Exception as e:
        print(f"  ⚠️  Loudness normalization failed: {e}")
        return False


def generate_audio_assets():
    """Generate actual audio files (WAV) for the prototype."""
    print("🔊 Generating audio assets (WAV files)...")
    
    import numpy as np
    import wave
    
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    sample_rate = 44100
    
    def save_wav(filename, data):
        with wave.open(str(filename), 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            data_int16 = (data * 32767).astype(np.int16)
            wav_file.writeframes(data_int16.tobytes())
    
    # Core activation (1.5s) - moderate amplitude for loudnorm
    t = np.linspace(0, 1.5, int(sample_rate * 1.5), False)
    core_data = np.sin(2 * np.pi * 440 * t) * 0.3 + np.sin(2 * np.pi * 523.25 * t) * 0.3
    core_data = np.clip(core_data, -1, 1)
    attack = int(0.1 * sample_rate)
    release = int(0.3 * sample_rate)
    core_data[:attack] *= np.linspace(0, 1, attack)
    core_data[-release:] *= np.linspace(1, 0, release)
    save_wav(AUDIO_DIR / "core_activation.wav", core_data)
    
    # Ember jump (0.4s) - moderate amplitude
    t = np.linspace(0, 0.4, int(sample_rate * 0.4), False)
    freq = np.linspace(200, 800, len(t))
    jump_data = np.sin(2 * np.pi * freq * t) * 0.3
    attack = int(0.05 * sample_rate)
    release = int(0.1 * sample_rate)
    jump_data[:attack] *= np.linspace(0, 1, attack)
    jump_data[-release:] *= np.linspace(1, 0, release)
    save_wav(AUDIO_DIR / "ember_jump.wav", jump_data)
    
    # Music (120s) - moderate amplitude
    duration = 120.0
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    music_data = np.zeros_like(t)
    for freq in [110, 146.83, 185, 220, 277.18]:
        music_data += np.sin(2 * np.pi * freq * t) * 0.05
    music_data += np.random.normal(0, 0.02, len(t))
    music_data = np.clip(music_data, -1, 1)
    fade_len = int(0.5 * sample_rate)
    music_data[:fade_len] *= np.linspace(0, 1, fade_len)
    music_data[-fade_len:] *= np.linspace(1, 0, fade_len)
    save_wav(AUDIO_DIR / "music_antechamber.wav", music_data)
    
    # Tile topple sounds - generate longer versions for proper loudness measurement
    # Prime - clean click (extend to 1s with silence for loudnorm to work)
    t_short = np.linspace(0, 0.3, int(sample_rate * 0.3), False)
    t_long = np.linspace(0, 1.0, int(sample_rate * 1.0), False)
    prime_data = np.zeros_like(t_long)
    prime_data[:len(t_short)] = np.sin(2 * np.pi * 1000 * t_short) * 0.7 * np.exp(-t_short * 10)
    save_wav(AUDIO_DIR / "tile_topple_prime.wav", prime_data)
    
    # Anchor - heavy thud (extend to 1s)
    anchor_data = np.zeros_like(t_long)
    anchor_data[:len(t_short)] = np.sin(2 * np.pi * 100 * t_short) * 0.7 * np.exp(-t_short * 5)
    save_wav(AUDIO_DIR / "tile_topple_anchor.wav", anchor_data)
    
    # Nova - expanding ring (extend to 1s)
    nova_data = np.zeros_like(t_long)
    nova_data[:len(t_short)] = (np.sin(2 * np.pi * 500 * t_short) * 0.6 + np.sin(2 * np.pi * 1000 * t_short) * 0.4) * np.exp(-t_short * 8)
    save_wav(AUDIO_DIR / "tile_topple_nova.wav", nova_data)
    
    # Normalize loudness to -18 LUFS with limiter to prevent clipping
    print("🎵 Normalizing audio loudness to -18 LUFS...")
    for wav_file in AUDIO_DIR.glob("*.wav"):
        normalize_loudness(wav_file, target_lufs=-18.0)
    
    print(f"✅ Generated {len(list(AUDIO_DIR.glob('*.wav')))} audio files")
    return True

def generate_assets():
    """Main asset generation pipeline."""
    print("=" * 60)
    print("Cascade Zero - Asset Generation Pipeline")
    print("=" * 60)
    
    # Clean generated directory
    if GENERATED_DIR.exists():
        import shutil
        shutil.rmtree(GENERATED_DIR)
    
    ensure_directories()
    
    # Step 1: Render Blender assets
    if not render_blender_assets():
        return False
    
    # Step 2: Generate audio assets (actual WAV files, not just metadata)
    if not generate_audio_assets():
        return False
    
    print("=" * 60)
    print("✅ All assets generated successfully!")
    print(f"📁 Output: {GENERATED_DIR}")
    print("=" * 60)
    return True

if __name__ == "__main__":
    if generate_assets():
        sys.exit(0)
    else:
        sys.exit(1)
