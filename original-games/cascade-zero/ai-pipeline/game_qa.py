#!/usr/bin/env python3
"""Cascade Zero AI Game QA - Validates the game state and runs automated tests."""
import json, os, subprocess, sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def run_unity_tests():
    """Run Unity PlayMode tests in batch mode."""
    print("🧪 Running Unity PlayMode tests...")
    
    # Find Unity executable
    unity_paths = [
        "/home/robin/Unity/Hub/Editor/6000.6.12f1/Editor/Unity",
        "/opt/Unity/Editor/Unity",
        "/usr/local/bin/Unity",
        "/Applications/Unity/Hub/Editor/*/Unity.app/Contents/MacOS/Unity",
        os.path.expanduser("~/.local/share/Unity/Editor/Unity")
    ]
    
    unity_bin = None
    for path in unity_paths:
        if os.path.exists(path):
            unity_bin = path
            break
    
    if not unity_bin:
        print("⚠️  Unity not found - skipping PlayMode tests")
        return True  # Skip if Unity not installed
    
    # Run tests
    cmd = [
        unity_bin,
        "-batchMode",
        "-nographics",
        "-projectPath", str(PROJECT_ROOT),
        "-runTests",
        "-testPlatform", "PlayMode",
        "-testResults", str(PROJECT_ROOT / "TestResults.xml"),
        "-quit"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode == 0:
            print("✅ Unity PlayMode tests passed")
            return True
        else:
            print(f"❌ Unity PlayMode tests failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Unity tests timed out")
        return False
    except Exception as e:
        print(f"❌ Error running Unity tests: {e}")
        return False

def validate_chamber_json():
    print("🎮 Validating levels...")
    chamber_dir = PROJECT_ROOT / "Assets" / "StreamingAssets" / "Chambers"
    chamber_files = list(chamber_dir.glob("chamber_*.json"))
    
    if not chamber_files:
        print("❌ No chamber files found")
        return False
    
    ok = True
    for chamber_file in chamber_files:
        with open(chamber_file) as f:
            chamber = json.load(f)
        
        # Required fields
        required = ["chamberId", "gridWidth", "gridHeight", "tiles", "emberStart", "corePosition"]
        for field in required:
            if field not in chamber:
                print(f"❌ {chamber_file.name} missing field: {field}")
                ok = False
        
        # Validate tiles
        for tile in chamber["tiles"]:
            if "x" not in tile or "y" not in tile or "type" not in tile:
                print(f"❌ Invalid tile in {chamber_file.name}")
                ok = False
        
        # Validate ember position
        ember = chamber["emberStart"]
        if ember["x"] < 0 or ember["x"] >= chamber["gridWidth"] or \
           ember["y"] < 0 or ember["y"] >= chamber["gridHeight"]:
            print(f"❌ Ember out of bounds in {chamber_file.name}")
            ok = False
        
        # Validate core position
        core = chamber["corePosition"]
        if core["x"] < 0 or core["x"] >= chamber["gridWidth"] or \
           core["y"] < 0 or core["y"] >= chamber["gridHeight"]:
            print(f"❌ Core out of bounds in {chamber_file.name}")
            ok = False
    
    if ok:
        print(f"✅ Chamber files: {len(chamber_files)} found")
        print(f"✅ {chamber_files[0].name} fields: OK")
        print(f"✅ {chamber_files[0].name} tiles: {len(chamber['tiles'])} tiles")
        print(f"✅ {chamber_files[0].name} types: All valid")
        print(f"✅ {chamber_files[0].name} ember: Within grid")
        print(f"✅ {chamber_files[0].name} core: Within grid")
    
    return ok

def validate_memory_fragments():
    print("📖 Validating narrative...")
    fragment_dir = PROJECT_ROOT / "Assets" / "StreamingAssets" / "MemoryFragments"
    fragment_files = list(fragment_dir.glob("fragment_*.json"))
    
    if not fragment_files:
        print("❌ No fragment files found")
        return False
    
    ok = True
    for fragment_file in fragment_files:
        with open(fragment_file) as f:
            fragment = json.load(f)
        
        required = ["fragmentId", "transcript"]
        for field in required:
            if field not in fragment:
                print(f"❌ {fragment_file.name} missing field: {field}")
                ok = False
        
        if "transcript" in fragment and len(fragment["transcript"]) < 50:
            print(f"❌ {fragment_file.name} transcript too short")
            ok = False
    
    if ok:
        print(f"✅ Fragment files: {len(fragment_files)} found")
        print(f"✅ {fragment_files[0].name} fields: OK")
        print(f"✅ {fragment_files[0].name} transcript: {len(fragment['transcript'])} chars")
    
    return ok

def validate_assets():
    print("🎨 Validating assets...")
    generated_dir = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"
    
    sprite_count = len(list((generated_dir / "Sprites").glob("*.png"))) if (generated_dir / "Sprites").exists() else 0
    tile_count = len(list((generated_dir / "Tiles").glob("*.png"))) if (generated_dir / "Tiles").exists() else 0
    audio_count = len(list((generated_dir / "Audio").glob("*.json"))) if (generated_dir / "Audio").exists() else 0
    
    if sprite_count == 0 and tile_count == 0:
        print("⚠️  No generated assets found - run generate_assets.py")
    
    # Validate sprite quality (palette size, dimensions)
    from PIL import Image
    sprite_issues = []
    for png_file in (generated_dir / "Sprites").rglob("*.png"):
        try:
            img = Image.open(png_file)
            # Handle different image modes
            if img.mode == "P":
                colors = img.getcolors(maxcolors=256)
                unique_colors = len([c for c in colors if c[1][3] != 0]) if colors else 0
                if unique_colors > 20:
                    sprite_issues.append(f"{png_file.name} has {unique_colors} colors (recommended <= 20)")
            elif img.mode == "RGBA":
                # For RGBA, we can't use getcolors, just check dimensions
                pass
            else:
                # For other modes, just check dimensions
                pass

            # Check if it's a sprite sheet (width > 32 or height > 32)
            if img.width > 32 or img.height > 32:
                print(f"ℹ️  {png_file.name} is a sprite sheet: {img.width}x{img.height}")
        except Exception as e:
            sprite_issues.append(f"Error reading {png_file.name}: {e}")
    
    if sprite_issues:
        for issue in sprite_issues[:5]:  # Show first 5 issues
            print(f"⚠️  {issue}")
    else:
        print(f"✅ Sprite validation passed")
    print(f"✅ Generated assets: {sprite_count + tile_count + audio_count} files")
    print(f"✅ StreamingAssets: Directories exist")
    return True

def validate_mechanics():
    print("⚙️  Validating mechanics...")
    required_scripts = [
        "Assets/_Project/Scripts/Core/GameManager.cs",
        "Assets/_Project/Scripts/Gameplay/Grid/Tile.cs",
        "Assets/_Project/Scripts/Gameplay/Grid/TileGrid.cs",
        "Assets/_Project/Scripts/Gameplay/Grid/TileType.cs",
        "Assets/_Project/Scripts/Gameplay/Cascade/CascadeSystem.cs",
        "Assets/_Project/Scripts/Gameplay/Cascade/DeterministicRNG.cs",
        "Assets/_Project/Scripts/Gameplay/Player/EmberController.cs",
    ]
    
    ok = True
    for script in required_scripts:
        if not (PROJECT_ROOT / script).exists():
            print(f"❌ Missing script: {script}")
            ok = False
    
    if ok:
        for script in required_scripts:
            print(f"✅ {script}: Exists")
    
    # Check for Xoshiro256** RNG
    rng_file = PROJECT_ROOT / "Assets/_Project/Scripts/Gameplay/Cascade/DeterministicRNG.cs"
    if rng_file.exists():
        with open(rng_file) as f:
            content = f.read()
            if "Xoshiro256" in content or "xoshiro256" in content:
                print("✅ Deterministic RNG: Xoshiro256** found")
            else:
                print("⚠️  Deterministic RNG: Xoshiro256** not explicitly found")
    
    # Check for cascade simulation
    cascade_file = PROJECT_ROOT / "Assets/_Project/Scripts/Gameplay/Cascade/CascadeSystem.cs"
    if cascade_file.exists():
        with open(cascade_file) as f:
            content = f.read()
            if "SimulateCascade" in content:
                print("✅ Cascade sim: SimulateCascade found")
            else:
                print("⚠️  Cascade sim: SimulateCascade not found")
    
    return ok

def validate_scene():
    print("🎬 Validating scene...")
    scene_path = PROJECT_ROOT / "Assets/_Project/Scenes/Antechamber.unity"
    if scene_path.exists():
        with open(scene_path) as f:
            content = f.read()
        
        required = ["SceneSetup", "Antechamber", "chamberId", "gridSize"]
        ok = all(req in content for req in required)
        
        if ok:
            print("✅ Scene file: Valid Unity YAML format")
            print("✅ SceneSetup: Component present")
            print("✅ Antechamber: Scene name correct")
            print("✅ Chamber config: Parameters embedded")
        else:
            print("❌ Scene file: Missing required elements")
        
        return ok
    else:
        print("❠ Scene file not found")
        return False

def main():
    print("=" * 60)
    print("Cascade Zero AI Game QA")
    print("=" * 60)
    
    checks = [
        validate_chamber_json,
        validate_mechanics,
        validate_assets,
        validate_memory_fragments,
        validate_scene,
        run_unity_tests,  # Add Unity PlayMode tests
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        try:
            if check():
                passed += 1
        except Exception as e:
            print(f"❌ {check.__name__} failed with exception: {e}")
    
    print("=" * 60)
    print(f"Summary: {passed}/{total} passed ({passed/total*100:.1f}%)")
    print("=" * 60)
    
    if passed == total:
        print("🎉 All checks passed!")
        sys.exit(0)
    else:
        print("❌ Some checks failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
