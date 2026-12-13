# Original Games Folder

This folder contains original game projects created using mechanics and insights from recovered lost-source games (like Liero).

## Structure

```
original-games/
├── shared/                    # Shared assets & mechanics across all games
│   ├── assets/               # Reusable graphics, audio, prompts
│   ├── mechanics/            # Reusable C# mechanics (physics, AI, PCG)
│   ├── editor-tools/         # Unity Editor extensions
│   └── qa-framework/         # Automated QA pipeline
│
├── cascade-zero/              # First project: Cascade Zero
│   ├── Assets/               # Unity project
│   ├── ai-pipeline/          # AI asset generation scripts
│   └── docs/                 # Game design documents
│
└── [future-games]/           # Future original game projects
```

## Shared Library Philosophy

- **Assets**: Graphics, audio, shaders generated once, reused across games
- **Mechanics**: Physics systems, AI frameworks, procedural generation - written once, configured per game
- **QA**: Automated quality gates run on every asset/mechanic addition
- **Prompts**: Versioned prompts for reproducible AI generation

## Creating a New Original Game

```bash
python3 tools/setup_original_game.py --slug "my-game" --kind game
```

This scaffolds a new Unity project with:
- Shared library symlinked
- AI pipeline configured
- QA gates integrated
- Addressables setup for cross-platform builds
- Steam/console build pipelines ready

## Current Projects

### Cascade Zero (Active)
- **Genre**: Puzzle-platformer with mystery narrative
- **Core Mechanic**: Resonance cascade chain reactions
- **Character**: Ember the red panda (original)
- **Target Platforms**: Steam (PC), PS5 (console)
- **Engine**: Unity 6 URP 2D
- **Status**: Early development (M0: First Push milestone)

## Asset Extraction from Recovered Games

We extract **generic, non-copyrightable** assets from recovered games:
- Color palettes (functional)
- Terrain tiles (dirt, rock, steel - generic)
- Particle effects (explosions, dust)
- Sound effects (clicks, booms, thuds)
- Physics constants (gravity, friction)
- Mechanical principles (not specific implementations)

See `tools/extract_liero_assets.py` for Liero extraction.