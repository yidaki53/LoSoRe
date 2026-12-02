#!/usr/bin/env python3
"""Cascade Zero AI Game QA - Validates level design, mechanics, and assets."""
import argparse, json, sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
CHAMBERS_DIR = PROJECT_ROOT / "Assets" / "StreamingAssets" / "Chambers"
FRAGMENTS_DIR = PROJECT_ROOT / "Assets" / "StreamingAssets" / "MemoryFragments"
SCRIPTS_DIR = PROJECT_ROOT / "Assets" / "_Project" / "Scripts"


def check(name, passed, message=""):
    status = "✅" if passed else "❌"
    print(f"{status} {name}: {message}")
    return passed


def validate_levels():
    """Validate level design."""
    print("\n🎮 Validating levels...")
    results = []
    
    if not CHAMBERS_DIR.exists():
        results.append(check("Chambers directory", False, "Not found"))
        return results
    
    files = list(CHAMBERS_DIR.glob("*.json"))
    results.append(check("Chamber files", len(files) > 0, f"{len(files)} found"))
    
    for f in files:
        try:
            with open(f) as fh:
                data = json.load(fh)
            
            required = ["chamberId", "gridWidth", "gridHeight", "tiles", "emberStart", "corePosition"]
            missing = [r for r in required if r not in data]
            results.append(check(f"{f.name} fields", len(missing) == 0, f"Missing: {missing}" if missing else "OK"))
            
            tiles = data.get("tiles", [])
            results.append(check(f"{f.name} tiles", len(tiles) > 0, f"{len(tiles)} tiles"))
            
            valid_types = {"prime", "anchor", "nova", "spring", "bridge", "echo", "vector", "polar", "ghost", "fork", "gate", "seed", "zero"}
            invalid = [t["type"] for t in tiles if t.get("type", "").lower() not in valid_types]
            results.append(check(f"{f.name} types", len(invalid) == 0, f"Invalid: {invalid}" if invalid else "All valid"))
            
            ember = data.get("emberStart", {})
            results.append(check(f"{f.name} ember", 0 <= ember.get("x", 0) < data.get("gridWidth", 0), "Within grid"))
            
            core = data.get("corePosition", {})
            results.append(check(f"{f.name} core", 0 <= core.get("x", 0) < data.get("gridWidth", 0), "Within grid"))
            
            if "sector0_00" in f.name:
                results.append(check(f"{f.name} tutorial", "tutorialSteps" in data, "Has tutorial"))
        
        except json.JSONDecodeError as e:
            results.append(check(f"{f.name} JSON", False, str(e)))
    
    return results


def validate_mechanics():
    """Validate game mechanics."""
    print("\n⚙️  Validating mechanics...")
    results = []
    
    scripts = ["Core/GameManager.cs", "Gameplay/Grid/Tile.cs", "Gameplay/Grid/TileGrid.cs",
               "Gameplay/Grid/TileType.cs", "Gameplay/Cascade/CascadeSystem.cs",
               "Gameplay/Cascade/DeterministicRNG.cs", "Gameplay/Player/EmberController.cs"]
    
    for script in scripts:
        path = SCRIPTS_DIR / script
        results.append(check(script, path.exists(), "Exists" if path.exists() else "Not found"))
    
    # Check deterministic RNG
    rng_path = SCRIPTS_DIR / "Gameplay" / "Cascade" / "DeterministicRNG.cs"
    if rng_path.exists():
        content = rng_path.read_text()
        results.append(check("Deterministic RNG", "Xoshiro256" in content, "Xoshiro256** found"))
    
    # Check cascade simulation
    cascade_path = SCRIPTS_DIR / "Gameplay" / "Cascade" / "CascadeSystem.cs"
    if cascade_path.exists():
        content = cascade_path.read_text()
        results.append(check("Cascade sim", "SimulateCascade" in content, "SimulateCascade found"))
    
    return results


def validate_assets():
    """Validate assets."""
    print("\n🎨 Validating assets...")
    results = []
    
    generated = PROJECT_ROOT / "Assets" / "_Project" / "Resources" / "Generated"
    if generated.exists():
        count = sum(1 for _ in generated.rglob("*") if _.is_file())
        results.append(check("Generated assets", True, f"{count} files"))
    else:
        results.append(check("Generated assets", False, "No directory"))
    
    results.append(check("StreamingAssets", CHAMBERS_DIR.exists() and FRAGMENTS_DIR.exists(), "Directories exist"))
    return results


def validate_narrative():
    """Validate narrative."""
    print("\n📖 Validating narrative...")
    results = []
    
    if not FRAGMENTS_DIR.exists():
        results.append(check("Fragments dir", False, "Not found"))
        return results
    
    files = list(FRAGMENTS_DIR.glob("*.json"))
    results.append(check("Fragment files", len(files) > 0, f"{len(files)} found"))
    
    for f in files:
        try:
            with open(f) as fh:
                data = json.load(fh)
            
            required = ["fragmentId", "title", "transcript", "duration"]
            missing = [r for r in required if r not in data]
            results.append(check(f"{f.name} fields", len(missing) == 0, f"Missing: {missing}" if missing else "OK"))
            
            transcript = data.get("transcript", "")
            results.append(check(f"{f.name} transcript", len(transcript) >= 20, f"{len(transcript)} chars"))
        
        except json.JSONDecodeError as e:
            results.append(check(f"{f.name} JSON", False, str(e)))
    
    return results


def main():
    print("=" * 60)
    print("Cascade Zero AI Game QA")
    print("=" * 60)
    
    all_results = []
    all_results.extend(validate_levels())
    all_results.extend(validate_mechanics())
    all_results.extend(validate_assets())
    all_results.extend(validate_narrative())
    
    passed = sum(1 for r in all_results if r)
    total = len(all_results)
    
    print("\n" + "=" * 60)
    print(f"Summary: {passed}/{total} passed ({passed/total*100:.1f}%)")
    print("=" * 60)
    
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()