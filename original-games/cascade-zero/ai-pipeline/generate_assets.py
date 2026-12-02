#!/usr/bin/env python3
"""Cascade Zero - Procedural Pixel Art Generator.
Generates actual pixel art PNGs without AI models."""
import struct, zlib, sys, argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
GENERATED_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"

PALETTE = {
    "russet": (180, 80, 40), "cream": (240, 220, 180), "dark_brown": (80, 40, 20),
    "white": (255, 255, 255), "glow": (255, 200, 50), "glow_dim": (200, 150, 30),
    "prime": (220, 180, 60), "prime_dark": (160, 120, 30),
    "anchor": (100, 100, 110), "anchor_dark": (60, 60, 70),
    "nova": (255, 100, 30), "spring": (60, 180, 80), "bridge": (160, 120, 60),
    "echo": (60, 120, 200), "vector": (160, 60, 200), "polar": (60, 200, 200),
    "ghost": (180, 140, 220), "fork": (200, 160, 60), "gate": (200, 100, 200),
    "seed": (80, 200, 80), "zero": (255, 220, 100),
    "bg_dark": (20, 25, 20),
}

def encode_png(w, h, pixels):
    def chunk(ctype, data):
        c = ctype + data
        crc = struct.pack('>I', zlib.crc32(c) & 0xFFFFFFFF)
        return struct.pack('>I', len(data)) + c + crc
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    raw = b''
    for y in range(h):
        raw += b'\x00'
        for x in range(w):
            r, g, b = pixels[y * w + x]
            raw += struct.pack('BBB', r, g, b)
    idat = chunk(b'IDAT', zlib.compress(raw))
    iend = chunk(b'IEND', b'')
    return sig + ihdr + idat + iend

def save_png(path, w, h, pixels):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode_png(w, h, pixels))
    return path

def make_tile(w, h, color, dark, pattern):
    pixels = []
    for y in range(h):
        for x in range(w):
            if x == 0 or y == 0 or x == w-1 or y == h-1:
                pixels.append(dark)
            else:
                pixels.append(color)
    if pattern: pattern(pixels, w, h)
    return pixels

def pat_prime(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            d = ((x-cx)**2+(y-cy)**2)**0.5
            if d<2: p[y*w+x]=PALETTE["glow"]
            elif d<4: p[y*w+x]=PALETTE["glow_dim"]

def pat_anchor(p, w, h):
    for y in range(1,h-1):
        for x in range(1,w-1):
            if (x+y)%3==0: p[y*w+x]=PALETTE["anchor_dark"]

def pat_nova(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            d = ((x-cx)**2+(y-cy)**2)**0.5
            if 2<d<4: p[y*w+x]=(255,150,80)

def pat_spring(p, w, h):
    for y in range(1,h-1):
        for x in range(1,w-1):
            if (x+y)%6<2: p[y*w+x]=(40,140,60)

def pat_bridge(p, w, h):
    for y in range(1,h-1):
        for x in range(1,w-1):
            if x==w//2 or y==h//2: p[y*w+x]=(120,90,40)

def pat_echo(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            d = int(((x-cx)**2+(y-cy)**2)**0.5)
            if d%2==0: p[y*w+x]=(40,100,180)

def pat_vector(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            if x==cx and y<cy: p[y*w+x]=(140,40,180)
            if y==cy and x<cx: p[y*w+x]=(140,40,180)

def pat_polar(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            if x==cx or y==cy: p[y*w+x]=(40,180,180)

def pat_ghost(p, w, h):
    for y in range(1,h-1):
        for x in range(1,w-1):
            if (x*y)%5==0: p[y*w+x]=(160,120,200)

def pat_fork(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            if x==cx and y>cy: p[y*w+x]=(180,140,40)
            if y==cy and x!=cx: p[y*w+x]=(180,140,40)

def pat_gate(p, w, h):
    for y in range(1,h-1):
        for x in range(1,w-1):
            if x==2 or x==w-3 or y==2 or y==h-3: p[y*w+x]=(180,80,180)

def pat_seed(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            if x==cx and y>cy: p[y*w+x]=(60,180,60)
            if abs(x-cx)==1 and y==cy+1: p[y*w+x]=(60,180,60)

def pat_zero(p, w, h):
    cx, cy = w//2, h//2
    for y in range(1,h-1):
        for x in range(1,w-1):
            d = ((x-cx)**2+(y-cy)**2)**0.5
            if d<3: p[y*w+x]=(255,200,80)

TILE_DEFS = {
    "prime": (PALETTE["prime"], PALETTE["prime_dark"], pat_prime),
    "anchor": (PALETTE["anchor"], PALETTE["anchor_dark"], pat_anchor),
    "nova": (PALETTE["nova"], (200,60,20), pat_nova),
    "spring": (PALETTE["spring"], (40,140,60), pat_spring),
    "bridge": (PALETTE["bridge"], (120,90,40), pat_bridge),
    "echo": (PALETTE["echo"], (40,100,180), pat_echo),
    "vector": (PALETTE["vector"], (140,40,180), pat_vector),
    "polar": (PALETTE["polar"], (40,180,180), pat_polar),
    "ghost": (PALETTE["ghost"], (160,120,200), pat_ghost),
    "fork": (PALETTE["fork"], (180,140,40), pat_fork),
    "gate": (PALETTE["gate"], (180,80,180), pat_gate),
    "seed": (PALETTE["seed"], (60,180,60), pat_seed),
    "zero": (PALETTE["zero"], (255,200,80), pat_zero),
}

def draw_ember(p, w, h, pose="idle"):
    cx, cy = w//2, h//2
    if pose == "jump": cy -= 4
    if pose == "push": cx -= 2
    for y in range(12,36):
        for x in range(8,24):
            if (x-cx)**2+(y-cy)**2<100: p[y*w+x]=PALETTE["russet"]
    for y in range(6,16):
        for x in range(10,22):
            if (x-cx)**2+(y-10)**2<49: p[y*w+x]=PALETTE["cream"]
    p[10*w+13]=PALETTE["dark_brown"]; p[10*w+19]=PALETTE["dark_brown"]
    for y in range(4,8):
        for x in range(8,12): p[y*w+x]=PALETTE["russet"]
        for x in range(20,24): p[y*w+x]=PALETTE["russet"]
    for y in range(36,46):
        for x in range(22,30):
            if (x-26)**2+(y-40)**2<25:
                p[y*w+x]=PALETTE["russet"] if y%4<2 else PALETTE["cream"]
    for y in range(20,26):
        for x in range(4,8):
            if (x-6)**2+(y-23)**2<9: p[y*w+x]=PALETTE["glow"]
    if pose == "push":
        for y in range(20,28):
            for x in range(22,28):
                if (x-25)**2+(y-24)**2<9: p[y*w+x]=PALETTE["russet"]
        for y in range(20,28):
            for x in range(26,30):
                if (x-28)**2+(y-24)**2<9: p[y*w+x]=PALETTE["glow"]
    if pose == "walk":
        for y in range(36,42):
            p[y*w+12]=PALETTE["russet"]; p[y*w+20]=PALETTE["russet"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--sprites", action="store_true")
    parser.add_argument("--tiles", action="store_true")
    args = parser.parse_args()
    if not any([args.all, args.sprites, args.tiles]): args.all = True
    print("="*60)
    print("Cascade Zero - Procedural Pixel Art Generator")
    print("="*60)
    count = 0
    if args.all or args.sprites:
        print("\n🎨 Generating Ember sprites...")
        for pose in ["idle", "walk", "jump", "push"]:
            pixels = [PALETTE["bg_dark"]] * (32*48)
            draw_ember(pixels, 32, 48, pose)
            path = save_png(GENERATED_DIR / "Sprites" / f"ember_{pose}.png", 32, 48, pixels)
            print(f"  ✅ {path.name}"); count += 1
    if args.all or args.tiles:
        print("\n🧱 Generating tile sprites...")
        for name, (color, dark, pat) in TILE_DEFS.items():
            pixels = make_tile(32, 32, color, dark, pat)
            path = save_png(GENERATED_DIR / "Tiles" / f"{name}.png", 32, 32, pixels)
            print(f"  ✅ {path.name}"); count += 1
    print(f"\n{'='*60}")
    print(f"Generated {count} assets to {GENERATED_DIR}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
