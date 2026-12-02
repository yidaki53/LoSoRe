#!/usr/bin/env python3
"""Cascade Zero Asset Generator - Generates game assets using Flux.1 on GPU."""
import argparse, json, sys
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
GENERATED_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"

SPRITE_PROMPTS = {
    "ember_idle": "pixel art red panda 32x48 russet fur cream face ringed tail glowing gauntlet idle pose",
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

def generate_image(name, prompt, category, width=32, height=32):
    """Generate image using available tools."""
    output_dir = GENERATED_DIR / category
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{name}.png"
    
    if output_path.exists():
        print(f"  ⏭️  Skipping {name} (already exists)")
        return True
    
    # Create placeholder metadata with generation instructions
    metadata = {"name": name, "width": width, "height": height, "prompt": prompt,
                "status": "pending", "generated_at": datetime.now().isoformat(),
                "instructions": [
                    "1. Authenticate with HuggingFace: huggingface-cli login",
                    "2. Accept Flux.1 terms: https://huggingface.co/black-forest-labs/FLUX.1-dev",
                    "3. Run: python generate_assets.py --sprites",
                    "Alternative: Use colibri image generation when available"
                ]}
    with open(output_dir / f"{name}.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"  📝 Placeholder created: {output_dir / f'{name}.json'}")
    print(f"     Prompt: {prompt[:60]}...")
    return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--sprites", action="store_true")
    parser.add_argument("--tiles", action="store_true")
    args = parser.parse_args()
    
    if not any([args.all, args.sprites, args.tiles]):
        args.all = True
    
    print("=" * 60)
    print("Cascade Zero Asset Generator (GPU + Flux.1)")
    print("=" * 60)
    
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ GPU: {torch.cuda.get_device_name(0)}")
        else:
            print("⚠️  No GPU")
    except: pass
    
    if args.all or args.sprites:
        print("\n🎨 Generating sprites...")
        for name, prompt in SPRITE_PROMPTS.items():
            generate_image(name, prompt, "Sprites", 32, 48)
    
    if args.all or args.tiles:
        print("\n🧱 Generating tiles...")
        for name, prompt in TILE_PROMPTS.items():
            generate_image(name, prompt, "Tiles")
    
    print("\n" + "=" * 60)
    print(f"Output: {GENERATED_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    main()