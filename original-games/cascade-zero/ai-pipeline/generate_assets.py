#!/usr/bin/env python3
"""
Cascade Zero Asset Generator - Generates game assets using AI models.
Usage: python generate_assets.py --placeholders  # Generate placeholder assets
"""
import argparse, json, os, sys
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
GENERATED_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"

SPRITE_PROMPTS = {
    "ember_idle": "pixel art red panda 32x48 russet fur cream face ringed tail glowing gauntlet",
    "ember_walk": "pixel art red panda 32x48 4-frame walk cycle tail counter-balance",
    "ember_jump": "pixel art red panda 32x48 jump pose tail poof effect",
    "ember_push": "pixel art red panda 32x48 push pose strain glowing gauntlet grips tile",
}

TILE_PROMPTS = {
    "prime": "pixel art 32x32 tile clean lines central pulse warm amber glow",
    "anchor": "pixel art 32x32 tile heavy base dense hatch marks dark gray",
    "nova": "pixel art 32x32 tile expanding ring motif bright orange red",
    "spring": "pixel art 32x32 tile coil spiral compressed visual green",
    "bridge": "pixel art 32x32 tile flat interlocking edges brown wood",
    "echo": "pixel art 32x32 tile concentric rings number visible blue",
    "vector": "pixel art 32x32 tile arrow glyph directional glow purple",
    "polar": "pixel art 32x32 tile plus minus poles field lines cyan",
    "ghost": "pixel art 32x32 tile semi-transparent phase shimmer violet",
    "fork": "pixel art 32x32 tile Y-branch dual pulses dual-tone",
    "gate": "pixel art 32x32 tile portal frame linked partner glow prismatic",
    "seed": "pixel art 32x32 tile dormant sprout grows green plant",
    "zero": "pixel art 32x32 tile ember silhouette unique pulse golden",
}

AUDIO_PROMPTS = {
    "tile_topple_prime": "game SFX clean click tile topple short 0.2s",
    "tile_topple_anchor": "game SFX heavy thud tile crush short 0.3s",
    "tile_topple_nova": "game SFX expanding ring explosion short 0.4s",
    "core_activation": "game SFX harmonic chord core powers up 2s",
    "ember_jump": "game SFX cute jump sound short 0.15s",
    "music_antechamber": "ambient puzzle game music warm curious safe 120 BPM loop",
}


def create_placeholder(category, name, prompt, width=32, height=32):
    """Create placeholder metadata for an asset."""
    output_dir = GENERATED_DIR / category
    output_dir.mkdir(parents=True, exist_ok=True)
    
    metadata = {
        "name": name, "width": width, "height": height,
        "prompt": prompt, "status": "placeholder",
        "generated_at": datetime.now().isoformat(),
        "model": "flux1-dev or audiocraft",
    }
    
    metadata_path = output_dir / f"{name}.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"  📝 {metadata_path}")
    return metadata_path


def generate_all():
    """Generate all placeholder assets."""
    print("\n🎨 Generating Ember sprites...")
    for name, prompt in SPRITE_PROMPTS.items():
        create_placeholder("Sprites", name, prompt, 32, 48)
    
    print("\n🧱 Generating tile sprites...")
    for name, prompt in TILE_PROMPTS.items():
        create_placeholder("Tiles", name, prompt)
    
    print("\n🎵 Generating audio assets...")
    for name, prompt in AUDIO_PROMPTS.items():
        create_placeholder("Audio", name, prompt)
    
    print("\n✅ Placeholder assets generated!")
    print("   To generate real assets with AI:")
    print("   1. Install Flux.1: coli import flux1-dev-Q4_K_M.gguf")
    print("   2. Install AudioCraft: pip install audiocraft")
    print("   3. Run with --real flag when models are available")


def main():
    parser = argparse.ArgumentParser(description="Cascade Zero Asset Generator")
    parser.add_argument("--placeholders", action="store_true", help="Generate placeholder assets")
    parser.add_argument("--real", action="store_true", help="Use real AI models (requires GPU)")
    args = parser.parse_args()
    
    print("=" * 60)
    print("Cascade Zero Asset Generator")
    print("=" * 60)
    
    if args.real:
        print("\n⚠️  Real AI generation requires GPU and installed models.")
        print("   Falling back to placeholders...")
    
    generate_all()
    
    print("\n" + "=" * 60)
    print(f"Output directory: {GENERATED_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()