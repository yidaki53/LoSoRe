#!/usr/bin/env python3
"""Cascade Zero AI Asset Generator - Headless Blender Pipeline."""
import subprocess
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BLENDER_PATH = "/opt/blender/blender"  # Installed via wget in setup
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
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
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

def generate_audio_assets():
    """Generate procedural audio metadata (placeholder for actual audio generation)."""
    print("🔊 Generating audio metadata...")
    
    audio_assets = {
        "core_activation": {
            "duration": 1.5,
            "samples": [{"time": 0.0, "sound": "core_activation_start"}, {"time": 0.8, "sound": "core_activation_peak"}],
            "format": "wav",
            "sample_rate": 44100
        },
        "ember_jump": {
            "duration": 0.4,
            "samples": [{"time": 0.0, "sound": "ember_jump_start"}, {"time": 0.2, "sound": "ember_jump_land"}],
            "format": "wav",
            "sample_rate": 44100
        },
        "music_antechamber": {
            "duration": 120.0,
            "loop": True,
            "format": "ogg",
            "sample_rate": 44100,
            "tracks": ["melody", "bass", "drums", "pad"]
        },
        "tile_topple_anchor": {
            "duration": 0.3,
            "samples": [{"time": 0.0, "sound": "tile_topple_anchor"}],
            "format": "wav",
            "sample_rate": 44100
        },
        "tile_topple_nova": {
            "duration": 0.3,
            "samples": [{"time": 0.0, "sound": "tile_topple_nova"}],
            "format": "wav",
            "sample_rate": 44100
        },
        "tile_topple_prime": {
            "duration": 0.3,
            "samples": [{"time": 0.0, "sound": "tile_topple_prime"}],
            "format": "wav",
            "sample_rate": 44100
        }
    }
    
    for name, data in audio_assets.items():
        output_path = AUDIO_DIR / f"{name}.json"
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    print(f"✅ Generated {len(audio_assets)} audio metadata files")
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
    
    # Step 1: Render 3D models to 2D sprites (headless Blender)
    if not render_blender_assets():
        return False
    
    # Step 2: Generate audio assets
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
