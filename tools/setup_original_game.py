#!/usr/bin/env python3
"""
Scaffold a new original game project in original-games/.
Based on tools/new_target.py but for Unity-based original games.
"""

from __future__ import annotations
import argparse
import pathlib
import json
import shutil
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).parent.parent
ORIGINAL_GAMES_DIR = REPO_ROOT / "original-games"
SHARED_DIR = ORIGINAL_GAMES_DIR / "shared"

# Unity project template
UNITY_MANIFEST = {
    "dependencies": {
        "com.unity.2d.tilemap": "1.0.0",
        "com.unity.2d.animation": "7.0.0",
        "com.unity.2d.psdimporter": "7.0.0",
        "com.unity.render-pipelines.universal": "14.0.0",
        "com.unity.ml-agents": "3.0.0",
        "com.unity.addressables": "1.23.0",
        "com.unity.cinemachine": "2.9.0",
        "com.unity.inputsystem": "1.7.0",
        "com.unity.textmeshpro": "3.0.0",
        "com.unity.localization": "1.4.0",
        "com.unity.services.analytics": "4.0.0",
        "com.unity.services.core": "1.10.0",
        "com.unity.ugui": "1.0.0"
    },
    "scopedRegistries": [
        {
            "name": "Unity NuGet",
            "url": "https://packages.unity.com",
            "scopes": ["com.unity.nuget"]
        }
    ]
}

PROJECT_SETTINGS = """[ProjectSettings]
projectName = {prog}
organizationName = LoSoRe
"""

GITIGNORE = """# Unity generated
[Ll]ibrary/
[Oo]bj/
[Bb]uild/
[Bb]uilds/
[Ll]ogs/
[Uu]ser[Ss]ettings/
[Tt]emp/
[Oo]bs/[Bb]in/
[Oo]bs/[Ll]ibrary/

# AI-generated assets (store prompts, not outputs)
Assets/AI_Generated/
*.png.meta
*.wav.meta
*.ogg.meta

# OS
.DS_Store
Thumbs.db

# IDE
.vs/
.idea/
*.sln
*.csproj
"""

README_TEMPLATE = """# {slug} — Original Game

## Overview
{description}

## Core Mechanics
- {mechanic1}
- {mechanic2}
- {mechanic3}

## Target Platforms
- Steam (Windows, Linux, macOS)
- PS5 (via Unity PS5 module)
- Future: Xbox, Switch, Mobile

## Development Setup

### Prerequisites
- Unity 6 (6000.x LTS)
- Colibri AI server running (for asset generation)
- ai-memory configured for project tracking

### Quick Start
```bash
# Open in Unity Hub
unityhub open {slug}

# Or command line
cd {slug}
/opt/unity/Editor/Unity -projectPath .
```

### AI Asset Generation
```bash
cd ai-pipeline
python3 graphics_gen.py --tileset biome_forest
python3 audio_gen.py --sfx all
python3 mechanics_gen.py --tiles all
python3 level_gen.py --count 100
```

### QA Pipeline
```bash
# Run all QA gates
python3 -m ai_pipeline.qa_runner --all

# Specific gates
python3 -m ai_pipeline.qa_runner --gate graphics
python3 -m ai_pipeline.qa_runner --gate audio
python3 -m ai_pipeline.qa_runner --gate mechanics
python3 -m ai_pipeline.qa_runner --gate levels
```

## Shared Library Integration
This project uses the shared library at `../shared/`:
- `../shared/assets/` — Graphics, audio, shaders
- `../shared/mechanics/` — Physics, AI, PCG systems
- `../shared/qa-framework/` — Automated QA gates
- `../shared/editor-tools/` — Unity Editor extensions

Assets are symlinked into `Assets/Shared/`.

## Project Structure
```
{slug}/
├── Assets/
│   ├── _Project/           # Project-specific code/assets
│   │   ├── Scenes/
│   │   ├── Scripts/
│   │   ├── ScriptableObjects/
│   │   ├── Prefabs/
│   │   └── Resources/
│   ├── Shared/             # Symlink to ../shared/
│   └── StreamingAssets/    # Runtime data (levels, configs)
├── ai-pipeline/            # AI generation scripts
├── docs/                   # Design documents
├── ProjectSettings/        # Unity settings
├── Packages/               # manifest.json
└── README.md
```

## License
MIT — All code and assets original, no copyrighted material.
"""

AI_PIPELINE_INIT = '''#!/usr/bin/env python3
"""
AI Pipeline initialization for {slug}.
Run this after scaffolding to set up Colibri models and QA gates.
"""

import subprocess
import sys
from pathlib import Path

def setup_colibri_models():
    """Download and prepare Colibri models for asset generation."""
    models = [
        "flux.1-dev-Q4_K_M.gguf",
        "flux.1-schnell-Q4_K_M.gguf", 
        "sdxl-base-Q4_K_M.gguf",
        "controlnet-canny-Q4_K_M.gguf",
        "controlnet-depth-Q4_K_M.gguf",
        "controlnet-openpose-Q4_K_M.gguf",
        "controlnet-tile-Q4_K_M.gguf",
        "qwen3-coder-30b-Q4_K_M.gguf",
        "deepseek-v4-flash-Q4_K_M.gguf",
        "glm-5.3-Q4_K_M.gguf",
    ]
    
    for model in models:
        print(f"Importing {{model}}...")
        result = subprocess.run(["coli", "import", model], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Warning: Failed to import {{model}}: {{result.stderr}}")

def setup_audio_models():
    """Install AudioCraft for music/SFX generation."""
    print("Installing AudioCraft...")
    result = subprocess.run([
        sys.executable, "-m", "pip", "install", 
        "-U", "git+https://github.com/facebookresearch/audiocraft"
    ], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Warning: AudioCraft install failed: {{result.stderr}}")

def setup_qa_gates():
    """Initialize QA framework."""
    print("Setting up QA gates...")
    # QA gates are in ../shared/qa-framework/
    # They're imported as a Unity package

if __name__ == "__main__":
    print(f"Setting up AI pipeline for {{slug}}...")
    setup_colibri_models()
    setup_audio_models()
    setup_qa_gates()
    print("Done! Start Colibri server: coli serve --model flux.1-dev-Q4_K_M.gguf --port 8000")
'''

def create_symlinks(project_dir: pathlib.Path, shared_dir: pathlib.Path):
    """Create symlinks to shared library."""
    shared_link = project_dir / "Assets" / "Shared"
    if shared_link.exists() or shared_link.is_symlink():
        shared_link.unlink()
    shared_link.symlink_to(shared_dir, target_is_directory=True)
    print(f"Created symlink: {shared_link} -> {shared_dir}")

def setup_original_game(slug: str, kind: str = "game", description: str = "") -> None:
    root = ORIGINAL_GAMES_DIR / slug
    
    # Validate slug
    if not slug.replace("-", "").replace("_", "").isalnum():
        print(f"Error: slug must be alphanumeric with dashes/underscores only")
        sys.exit(1)
    
    prog = "".join(c for c in slug if c.isalnum() or c in "-_") or "game"
    
    # Create directory structure
    dirs = [
        "Assets/_Project/Scenes",
        "Assets/_Project/Scripts/Core",
        "Assets/_Project/Scripts/Gameplay/Grid",
        "Assets/_Project/Scripts/Gameplay/Player/Abilities",
        "Assets/_Project/Scripts/Gameplay/Topple",
        "Assets/_Project/Scripts/Gameplay/Camera",
        "Assets/_Project/Scripts/UI/Menus",
        "Assets/_Project/Scripts/Systems",
        "Assets/_Project/ScriptableObjects/TileTypes",
        "Assets/_Project/ScriptableObjects/Biomes",
        "Assets/_Project/ScriptableObjects/Levels",
        "Assets/_Project/ScriptableObjects/Audio",
        "Assets/_Project/Prefabs/Tiles",
        "Assets/_Project/Prefabs/Player",
        "Assets/_Project/Prefabs/UI",
        "Assets/_Project/Prefabs/Effects",
        "Assets/_Project/Resources/Configs",
        "Assets/StreamingAssets/Levels",
        "Assets/StreamingAssets/Audio",
        "Assets/StreamingAssets/Configs",
        "ai-pipeline",
        "docs",
        "ProjectSettings",
        "Packages",
    ]
    
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)
    
    # Create symlink to shared
    create_symlinks(root, SHARED_DIR)
    
    # Write package manifest
    (root / "Packages" / "manifest.json").write_text(
        json.dumps(UNITY_MANIFEST, indent=2)
    )
    
    # Write project settings
    (root / "ProjectSettings" / "ProjectSettings.asset").write_text(
        PROJECT_SETTINGS.format(prog=prog)
    )
    
    # Write .gitignore
    (root / ".gitignore").write_text(GITIGNORE)
    
    # Write README
    readme = README_TEMPLATE.format(
        slug=slug,
        description=description or f"An original {kind} created with LoSoRe shared library",
        mechanic1="Chain-reaction physics system",
        mechanic2="Procedural level generation with solvability guarantee",
        mechanic3="AI-assisted asset creation with QA gates"
    )
    (root / "README.md").write_text(readme)
    
    # Write AI pipeline init script
    (root / "ai-pipeline" / "init_pipeline.py").write_text(
        AI_PIPELINE_INIT.format(slug=slug)
    )
    (root / "ai-pipeline" / "init_pipeline.py").chmod(0o755)
    
    # Create placeholder design docs
    (root / "docs" / "GAME_DESIGN.md").write_text(
        f"# {slug} Game Design Document\n\nTODO: Define core mechanics, progression, etc.\n"
    )
    (root / "docs" / "QA_CHECKLIST.md").write_text(
        f"# {slug} QA Checklist\n\n- [ ] Prototype gate\n- [ ] Mechanics gate\n- [ ] Visual QA gate\n- [ ] Audio QA gate\n- [ ] Performance gate\n- [ ] Accessibility gate\n"
    )
    
    # Initialize ai-memory project
    try:
        subprocess.run([
            "ai-memory", "init", 
            "--workspace", "robin", 
            "--project", f"losore-{slug}"
        ], check=True, capture_output=True)
        print(f"Initialized ai-memory for losore-{slug}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Note: ai-memory not available or not configured. Run manually later.")
    
    # Enable ai-memory capture
    try:
        subprocess.run(["ai-memory", "capture", "on"], check=False, capture_output=True)
    except FileNotFoundError:
        pass
    
    print(f"\n✅ Scaffolded original game: {root}")
    print(f"   Kind: {kind}")
    print(f"   Unity project: {root}/Assets")
    print(f"   Shared library: {SHARED_DIR} (symlinked)")
    print(f"\nNext steps:")
    print(f"  1. cd {root}")
    print(f"  2. python3 ai-pipeline/init_pipeline.py  # Download AI models")
    print(f"  3. Open in Unity Hub or: /opt/unity/Editor/Unity -projectPath .")
    print(f"  4. Edit docs/GAME_DESIGN.md to define your game")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Scaffold a new original game project")
    ap.add_argument("--slug", required=True, help="Project slug (e.g., 'cascade-zero')")
    ap.add_argument("--kind", default="game", choices=["game", "app", "tool"])
    ap.add_argument("--description", default="", help="Short description")
    args = ap.parse_args()
    
    setup_original_game(args.slug, args.kind, args.description)