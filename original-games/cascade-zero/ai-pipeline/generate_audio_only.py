#!/usr/bin/env python3
"""Generate audio assets only - no Blender required for M0 prototype."""

import subprocess
import json
import os
import sys
from pathlib import Path
import numpy as np
import wave

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GENERATED_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"
AUDIO_DIR = GENERATED_DIR / "Audio"
TILES_DIR = GENERATED_DIR / "Tiles"
SPRITES_DIR = GENERATED_DIR / "Sprites"

def ensure_directories():
    """Create necessary output directories."""
    for d in [AUDIO_DIR, TILES_DIR, SPRITES_DIR / "Ember", SPRITES_DIR / "Tiles", SPRITES_DIR / "Effects"]:
        d.mkdir(parents=True, exist_ok=True)

def save_wav(filename, data, sample_rate=44100):
    """Save numpy array as 16-bit WAV."""
    with wave.open(str(filename), 'w') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        # Convert float32 [-1, 1] to int16
        data_int16 = (data * 32767).astype(np.int16)
        wav_file.writeframes(data_int16.tobytes())

def generate_audio_assets():
    """Generate actual audio files (WAV) for the prototype."""
    print("🔊 Generating audio assets (WAV files)...")
    
    ensure_directories()
    
    # Audio parameters
    sample_rate = 44100
    
    # Generate core activation sound (1.5s, two tones)
    t = np.linspace(0, 1.5, int(sample_rate * 1.5), False)
    core_data = np.sin(2 * np.pi * 440 * t) * 0.3  # A4
    core_data += np.sin(2 * np.pi * 523.25 * t) * 0.3  # C5
    core_data = np.clip(core_data, -1, 1)
    # Envelope
    attack = int(0.1 * sample_rate)
    release = int(0.3 * sample_rate)
    core_data[:attack] *= np.linspace(0, 1, attack)
    core_data[-release:] *= np.linspace(1, 0, release)
    save_wav(AUDIO_DIR / "core_activation.wav", core_data)
    
    # Ember jump sound (0.4s, rising pitch)
    t = np.linspace(0, 0.4, int(sample_rate * 0.4), False)
    freq = np.linspace(200, 800, len(t))
    jump_data = np.sin(2 * np.pi * freq * t) * 0.3
    # Envelope
    attack = int(0.05 * sample_rate)
    release = int(0.1 * sample_rate)
    jump_data[:attack] *= np.linspace(0, 1, attack)
    jump_data[-release:] *= np.linspace(1, 0, release)
    save_wav(AUDIO_DIR / "ember_jump.wav", jump_data)
    
    # Antechamber music (loopable, 120s)
    # Generate a simple ambient loop
    duration = 120.0
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    # Mix of low notes for ambient
    music_data = np.zeros_like(t)
    for freq in [110, 146.83, 185, 220, 277.18]:  # A2, D3, F#3, A3, C#4
        music_data += np.sin(2 * np.pi * freq * t) * 0.05
    # Add some noise
    music_data += np.random.normal(0, 0.02, len(t))
    music_data = np.clip(music_data, -1, 1)
    # Fade in/out for loop
    fade_len = int(0.5 * sample_rate)
    music_data[:fade_len] *= np.linspace(0, 1, fade_len)
    music_data[-fade_len:] *= np.linspace(1, 0, fade_len)
    save_wav(AUDIO_DIR / "music_antechamber.wav", music_data)
    
    # Tile topple sounds (0.3s each)
    # Prime - clean click
    t = np.linspace(0, 0.3, int(sample_rate * 0.3), False)
    prime_data = np.sin(2 * np.pi * 1000 * t) * 0.3
    prime_data *= np.exp(-t * 10)  # Quick decay
    save_wav(AUDIO_DIR / "tile_topple_prime.wav", prime_data)
    
    # Anchor - heavy thud
    t = np.linspace(0, 0.3, int(sample_rate * 0.3), False)
    anchor_data = np.sin(2 * np.pi * 100 * t) * 0.4
    anchor_data *= np.exp(-t * 5)
    save_wav(AUDIO_DIR / "tile_topple_anchor.wav", anchor_data)
    
    # Nova - expanding ring
    t = np.linspace(0, 0.3, int(sample_rate * 0.3), False)
    nova_data = np.sin(2 * np.pi * 500 * t) * 0.3
    nova_data += np.sin(2 * np.pi * 1000 * t) * 0.2
    nova_data *= np.exp(-t * 8)
    save_wav(AUDIO_DIR / "tile_topple_nova.wav", nova_data)
    
    # Additional tile sounds
    tile_sfx = [
        ("tile_topple_sink.wav", 80, 0.2),
        ("tile_topple_void.wav", 60, 0.25),
        ("tile_topple_split.wav", 1200, 0.3),
        ("tile_topple_glitch.wav", 300, 0.2)
    ]
    for filename, freq, decay in tile_sfx:
        t = np.linspace(0, 0.3, int(sample_rate * 0.3), False)
        data = np.sin(2 * np.pi * freq * t) * 0.3
        data *= np.exp(-t * decay)
        save_wav(AUDIO_DIR / filename, data)
    
    print(f"✅ Generated {len(list(AUDIO_DIR.glob('*.wav')))} audio files")
    return True

def generate_procedural_sprites():
    """Generate procedural sprites for M0 prototype without Blender."""
    print("🎨 Generating procedural sprites (without Blender)...")
    
    from PIL import Image, ImageDraw
    
    # Tile types and their colors
    tile_colors = {
        "Prime": (255, 100, 100),      # Red
        "Anchor": (100, 100, 255),     # Blue
        "Nova": (255, 200, 100),       # Orange
        "Sink": (100, 255, 100),       # Green
        "Void": (50, 50, 50),          # Dark Gray
        "Split": (200, 100, 255),      # Purple
        "Latch": (255, 255, 100),      # Yellow
        "Rift": (100, 255, 255),       # Cyan
        "Echo": (180, 180, 180),       # Light Gray
        "Bond": (255, 150, 150),       # Light Red
        "EchoBase": (120, 120, 120),   # Medium Gray
        "Core": (255, 255, 255),       # White
        "Null": (0, 0, 0, 0),          # Transparent
    }
    
    # Create tile sprites
    tile_size = 32
    for tile_name, color in tile_colors.items():
        if tile_name == "Null":
            # Null tile is transparent
            img = Image.new("RGBA", (tile_size, tile_size), (0, 0, 0, 0))
        else:
            img = Image.new("RGBA", (tile_size, tile_size), color + (255,))
            draw = ImageDraw.Draw(img)
            
            # Add a border to make it look like a tile
            draw.rectangle([0, 0, tile_size-1, tile_size-1], outline=(0, 0, 0, 255), width=1)
            
            # Add a simple pattern based on tile type
            if tile_name == "Prime":
                # X shape
                draw.line([(4, 4), (28, 28)], fill=(255, 255, 255, 200), width=2)
                draw.line([(28, 4), (4, 28)], fill=(255, 255, 255, 200), width=2)
            elif tile_name == "Anchor":
                # Anchor shape
                draw.line([(16, 4), (16, 28)], fill=(255, 255, 255, 200), width=2)
                draw.line([(10, 16), (22, 16)], fill=(255, 255, 255, 200), width=2)
                draw.ellipse([10, 4, 22, 12], outline=(255, 255, 255, 200), width=2)
            elif tile_name == "Nova":
                # Star shape
                for i in range(8):
                    angle = i * 45
                    x1 = 16 + 10 * np.cos(np.radians(angle))
                    y1 = 16 + 10 * np.sin(np.radians(angle))
                    x2 = 16 + 16 * np.cos(np.radians(angle))
                    y2 = 16 + 16 * np.sin(np.radians(angle))
                    draw.line([(x1, y1), (x2, y2)], fill=(255, 255, 255, 200), width=2)
        
        img.save(SPRITES_DIR / "Tiles" / f"{tile_name}.png")
    
    # Create Ember animations (simple colored squares for now)
    ember_states = ["idle", "walk", "jump", "push", "sense", "phase", "burst"]
    ember_directions = ["down", "right", "upleft", "up", "left"]
    
    for state in ember_states:
        for direction in ember_directions:
            dir_dir = SPRITES_DIR / "Ember" / state / direction
            dir_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate 4 frames per direction
            for frame in range(4):
                img = Image.new("RGBA", (32, 48), (255, 100, 100, 255))  # Red panda color
                draw = ImageDraw.Draw(img)
                
                # Simple body shape
                draw.ellipse([8, 12, 24, 36], fill=(255, 100, 100, 255))
                draw.ellipse([10, 16, 22, 28], fill=(255, 200, 200, 255))  # Belly
                draw.ellipse([12, 18, 16, 22], fill=(255, 255, 255, 255))  # Eye
                draw.ellipse([12, 18, 14, 20], fill=(0, 0, 0, 255))       # Pupil
                
                img.save(dir_dir / f"frame_{frame:03d}.png")
    
    # Create effects sprites
    effects = ["core_flash", "particle_burst", "null_static"]
    for effect in effects:
        img = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        if effect == "core_flash":
            draw.ellipse([16, 16, 48, 48], fill=(255, 255, 100, 200))
            draw.ellipse([24, 24, 40, 40], fill=(255, 255, 255, 150))
        elif effect == "particle_burst":
            for i in range(16):
                angle = i * 22.5
                x = 32 + 20 * np.cos(np.radians(angle))
                y = 32 + 20 * np.sin(np.radians(angle))
                draw.ellipse([x-2, y-2, x+2, y+2], fill=(255, 255, 100, 200))
        elif effect == "null_static":
            for i in range(256):
                x = np.random.randint(0, 64)
                y = np.random.randint(0, 64)
                brightness = np.random.randint(100, 200)
                draw.point([x, y], fill=(brightness, brightness, brightness, 100))
        
        img.save(SPRITES_DIR / "Effects" / f"{effect}.png")
    
    print(f"✅ Generated procedural sprites")
    return True

def main():
    """Main entry point."""
    print("=" * 60)
    print("Cascade Zero - M0 Prototype Asset Generation")
    print("=" * 60)
    
    # Clean generated directory
    if GENERATED_DIR.exists():
        import shutil
        shutil.rmtree(GENERATED_DIR)
    
    ensure_directories()
    
    # Step 1: Generate procedural sprites (no Blender)
    if not generate_procedural_sprites():
        return False
    
    # Step 2: Generate audio assets
    if not generate_audio_assets():
        return False
    
    print("=" * 60)
    print("✅ All M0 prototype assets generated successfully!")
    print(f"📁 Output: {GENERATED_DIR}")
    print("=" * 60)
    return True

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
