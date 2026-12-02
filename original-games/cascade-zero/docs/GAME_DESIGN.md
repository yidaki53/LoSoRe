# Cascade Zero - Game Design Document

**Project Codename:** Cascade Zero  
**Genre:** Puzzle-Platformer with Mystery Narrative  
**Target Platforms:** Steam (PC), PS5 (Console)  
**Engine:** Unity 6 (6000.x LTS) - URP 2D  
**License:** MIT (All original content)

---

## 1. Core Concept

A red panda named **Ember** awakens in the **Verdant Spire** — an ancient, overgrown tower at the heart of a forgotten world. The tower's mechanisms run on **Cascade Energy**: chain reactions of toppling tiles that power forgotten machinery, open sealed pathways, and hold back the **Creeping Null** — a silent entropy consuming the world from below.

Each level is a **Cascade Chamber**: a puzzle room where Ember must arrange **Resonance Tiles** to trigger a perfect chain reaction. The cascade powers the chamber's Core, pushing back the Null and revealing fragments of the **Spire's Memory** — holographic echoes of the civilization that built this place.

**Elevator Pitch:** "A mysterious puzzle-platformer where a red panda triggers beautiful chain reactions to uncover why the world ended — and whether it can be restarted."

---

## 2. The Mystery (Narrative Hook)

### The World Before
The **Aelurans** (ancient red panda civilization) discovered **Resonance** — a physics principle where specific geometric patterns, when toppled in sequence, release clean energy. They built the **Verdant Spire** as a planetary stabilizer: 100 Cascade Chambers feeding energy into the **World Core**, maintaining the atmosphere, climate, and keeping the **Null** at bay.

### The Catastrophe
A **Zero-Day Cascade** — a theoretically perfect chain reaction — was attempted to reboot a dying Core. It failed. The cascade fractured, shattering the Resonance network. The Core flickered. The Null surged. The Aelurans vanished, leaving only automated guardians and fragmented memories.

### Ember's Awakening
Ember wakes in the **Antechamber** (Level 0) with no memory, guided by **Orio** — a damaged maintenance drone with a flickering personality core. Orio knows the truth but his memory banks are corrupted. Each completed chamber restores a fragment.

### The Central Questions
1. **What is the Null?** (Revealed: entropy given form, attracted to broken Resonance)
2. **Why did the Zero-Day Cascade fail?** (Revealed: sabotage by a faction fearing Core dependence)
3. **Where are the Aelurans?** (Revealed: they *became* the Resonance network — their consciousness distributed across the tiles)
4. **Can Cascade Zero be completed?** (The true perfect cascade, requiring all 100 chambers + the Antechamber)

---

## 3. Core Gameplay Loop

```
1. ENTER CHAMBER -> 2. ORIO BRIEFS (optional lore) -> 3. ANALYZE TILE LAYOUT
                                                      |
6. CORE ACTIVATES <- 5. MEMORY FRAGMENT REVEALED <- 4. TRIGGER CASCADE
```

**Key Pillars:**
- **Think First, Act Once**: Plan the chain, single push triggers cascade
- **Physics Toy Joy**: Watching satisfying, deterministic chain reactions
- **Progressive Mystery**: Each chamber = one memory fragment = one piece of truth
- **Atmospheric Tension**: The Null creeps closer between chambers (visual/audio)
- **Cute & Determined**: Ember is small but relentless; animations show effort, curiosity, hope

---

## 4. Character: Ember

### Visual Design
- **Species**: Red Panda (*Ailurus fulgens*) — russet fur, cream face mask, ringed tail
- **Size**: 32x48px sprite (tile = 32x32px)
- **Expression**: Large amber eyes (curiosity, determination), ear flicks, tail as mood indicator
- **Wearable**: **Resonance Gauntlet** (left forepaw) — glows when near tiles, pulses with cascade rhythm

### Abilities
| Ability | Input | Cost/Cooldown | Narrative Justification |
|---------|-------|---------------|------------------------|
| **Walk** | <-/-> | - | Natural movement |
| **Jump** | A/Space | - | Agile climber |
| **Climb** | ^ on vine | - | Claws + tail balance |
| **Push/Pull Tile** | Hold X + <-/-> | - | Gauntlet grips Resonance slots |
| **Resonance Sense** | Y/Triangle | 10s | Gauntlet scans tile properties (reveals hidden: delay, direction, mass) |
| **Phase Shift** | B/Circle | 3/chamber | Gauntlet briefly phases tile (rotates 90 / toggles phase state) |
| **Burst Dash** | L2/R2 + <-/-> | 5s | Gauntlet releases stored cascade energy |

### Animation States (All Original)
- Idle: Ear flick, tail sway, gauntlet pulse, occasional sniff
- Walk: 4-frame, tail counter-balance
- Jump: Anticipation -> rise -> fall -> land (tail poof)
- Climb: 2-frame, claws visible
- Push/Pull: 3-frame, gauntlet glows, strain in posture
- Resonance Sense: 2-frame + scanning particle ring
- Phase Shift: 4-frame + reality shimmer effect
- Burst Dash: Smear frame + energy trail
- Death: Dissolves into motes -> reforms at chamber entrance (Null reclaims, gauntlet rejects)


---

## 5. Resonance Tile Types (13 Original)

Each tile is 32x32px, sits in grid slots, topples on contact. **All original designs.**

| # | Type | Visual Signature | Physics Behavior | QA Test |
|---|------|------------------|------------------|---------|
| 1 | **Prime** | Clean lines, central pulse | Standard topple, triggers neighbors | Chain length = placed count |
| 2 | **Anchor** | Heavy base, dense hatch marks | Crushes tiles below, falls 0.5x speed | 3 Primes below = destroyed |
| 3 | **Nova** | Expanding ring motif | Radius-2 destruction on topple | No friendly fire on Ember |
| 4 | **Spring** | Coil spiral, compressed visual | Launches Ember/tiles upward (15 m/s) | Ember reaches 2x jump height |
| 5 | **Bridge** | Flat, interlocking edges | Becomes solid platform *after* topple | Walkable after fall, not before |
| 6 | **Echo** | Concentric rings, number visible | Falls after N seconds (1-5s, shown on tile) | Timer accuracy +-0.1s |
| 7 | **Vector** | Arrow glyph, directional glow | Only falls in faced direction | Rotation changes fall direction |
| 8 | **Polar** | +- poles, field lines faint | Attracts metal tiles (range 3, force=k/d^2) | No self-attraction |
| 9 | **Ghost** | Semi-transparent, phase shimmer | Passes through other Ghost tiles | Collision layer toggle works |
| 10 | **Fork** | Y-branch, dual pulses | Splits cascade into two perpendicular directions | Both branches trigger |
| 11 | **Gate** | Portal frame, linked partner glows | Links two positions (A<->B), momentum preserved | Bidirectional, no loops |
| 12 | **Seed** | Dormant sprout, grows on topple | Grows climbable vine over 3s | Climbable when fully grown |
| 13* | **Zero** | Ember's silhouette, unique pulse | **Unique**: Ember can *ride* it during cascade | Ember stays on during fall |

*Zero Tile introduced in final act -- the theoretical "perfect tile" from Aeluran legends.

### Tile Properties (ScriptableObject -- All Original Values)
```csharp
public class TilePhysics : ScriptableObject {
    public TileType type;
    public float mass = 1f;           // 0.5 - 5.0 range
    public float friction = 0.3f;     // 0.0 - 1.0
    public float bounciness = 0f;     // 0.0 - 1.0
    public bool crushesBelow = false;
    public float explodeRadius = 0f;
    public float delayMin = 0f, delayMax = 0f;
    public bool directional = false;
    public bool magnetic = false;
    public bool phaseShift = false;
    public bool splitsChain = false;
    public Vector2Int? gatePair = null;
    public float growTime = 0f;
    public bool ridable = false;
}
```

---

## 6. Chamber Structure (100 + Antechamber)

### 10 Sectors (10 chambers each = 100), each with distinct visual/physical theme

| Sector | Chambers | Theme | New Tile | Visual Palette | Null Threat |
|--------|----------|-------|----------|----------------|-------------|
| 0 | 0 (Antechamber) | **Awakening** | Tutorial (Prime, Anchor) | Warm amber, living moss | None (safe) |
| 1 | 1-10 | **Rootward** | Nova | Earth tones, bioluminescent roots | Faint static at edges |
| 2 | 11-20 | **Crystalvein** | Spring | Translucent blues, geometric crystals | Audio distortion |
| 3 | 21-30 | **Archivum** | Bridge | Parchment golds, floating glyphs | Text corruption in UI |
| 4 | 31-40 | **Canopy** | Echo | Verdant greens, dappled light | Delayed input lag |
| 5 | 41-50 | **Emberfall** | Vector | Ash greys, ember oranges | Screen shake near edges |
| 6 | 51-60 | **Frostcore** | Polar | Glacial blues, ice fractals | Color desaturation |
| 7 | 61-70 | **Phaseward** | Ghost | Ethereal violets, reality tears | Visual glitches |
| 8 | 81-90 | **Bifurcation** | Fork | Dual-tone (split chambers) | Split-second freezes |
| 9 | 91-100 | **Apex** | Gate, Seed, Zero | Prismatic, all colors | All threats combined |

### Memory Fragments (One per chamber)
Each chamber completion restores a **Memory Fragment** -- a 10-30 second holographic scene with voiceover (Aeluran, translated by Orio). Fragments are **non-linear** -- player pieces together the story.

| Fragment Type | Content |
|---------------|---------|
| **Personal** | Aeluran scientist's log, family moment, doubt |
| **Technical** | Resonance physics, Core design, Cascade Zero theory |
| **Historical** | The schism, the sabotage, the final day |
| **Philosophical** | What is memory? What is worth saving? |
| **Warning** | Null behavior, failed cascades, what happens if Core dies |

### Chamber Data Format (JSON)
```json
{
  "chamberId": "sector1_03",
  "sector": "rootward",
  "gridWidth": 20,
  "gridHeight": 15,
  "tiles": [
    {"x": 5, "y": 10, "type": "prime", "rotation": 0},
    {"x": 6, "y": 10, "type": "anchor", "rotation": 0}
  ],
  "emberStart": {"x": 2, "y": 12},
  "corePosition": {"x": 17, "y": 10},
  "startTile": {"x": 5, "y": 10},
  "endTile": {"x": 15, "y": 10},
  "memoryFragment": "fragment_13_rootward_geo_survey",
  "parTime": 45,
  "parMoves": 4,
  "nullLevel": 0.1
}
```


---

## 7. Physics: Cascade Simulation

### Deterministic Simulation (Xoshiro256**)
- **No Unity Physics**: Pure grid-based, same seed = identical cascade
- **Event Timeline**: Pre-computed, then visualized with Ember's reactions
- **Replay System**: Exact replay for sharing, speedrunning, debugging

```csharp
public struct CascadeEvent {
    public Vector2Int tilePosition;
    public Direction fallDirection;
    public float delay;
    public TileType triggerType;
    public List<Vector2Int> affectedTiles;
}

public static List<CascadeEvent> SimulateCascade(
    GridState grid, 
    Vector2Int pushPosition, 
    Direction pushDirection,
    uint seed,
    Dictionary<TileType, TilePhysics> physicsLookup)
```

### Win Condition
1. All non-permanent tiles toppled
2. Core reached (pathfinding from Ember's position)
3. Ember not crushed during cascade

### Visualizer
- Plays pre-computed events at configurable speed (0.5x - 4x)
- Ember reacts: flinches, tracks tiles, celebrates on success
- Camera follows cascade front with smooth interpolation
- Skip available after first viewing

---

## 8. Progression & Economy

### Resonance Fragments (Collectibles)
- **1 per chamber** (hidden, requires exploration/puzzle-solving)
- **10 per sector** = sector lore unlock (Orio's corrupted logs)
- **100 total** = true ending access (Cascade Zero chamber)

### Unlocks
| Fragments | Reward |
|-----------|--------|
| 10 | Sector 1 lore (The Schism) |
| 20 | Sector 2 lore (Crystalvein Purpose) |
| ... | ... |
| 90 | Sector 9 lore (The Saboteur) |
| 100 | **Cascade Zero** chamber access + True Ending |

### Cosmetics (Purely Visual, Earned)
- **Fur Patterns**: Albino, melanistic, seasonal (autumn, winter)
- **Gauntlet Skins**: Aeluran original, Null-corrupted, Prismatic
- **Tail Accessories**: Orio's memory core, vine, crystal, data stream
- **Cascade Trail**: Motes, leaves, crystals, code, Null-static

---

## 9. QA Gates (All Automated)

| Gate | Criteria | Tool |
|------|----------|------|
| **Palette** | Original 16-color palette per sector | `qa_gates.py` |
| **Seamless** | 32x32 edges match perfectly | `qa_gates.py` |
| **Readability** | Recognizable at 16px | `qa_gates.py` |
| **Loudness** | -18 LUFS +-1 (EBU R128) | `qa_gates.py` |
| **Loop Points** | Zero-crossing | `qa_gates.py` |
| **No Clipping** | Samples < 0.99 | `qa_gates.py` |
| **Determinism** | Same seed = identical cascade | Unit test |
| **Solvability** | A* solver finds solution | Level validator |
| **Performance** | <=16.67ms/frame (60 FPS) | Profiler |


---

## 10. Technical Architecture

### Unity Project Structure
```
Assets/
├── _Project/
│   ├── Scenes/
│   ├── Scripts/
│   │   ├── Core/           # GameManager, SaveManager, NullManager
│   │   ├── Gameplay/
│   │   │   ├── Grid/       # TileGrid, Tile, TileType, Direction
│   │   │   ├── Cascade/    # CascadeSystem, CascadeEvent, GridState
│   │   │   ├── Player/     # EmberController, EmberAbilities
│   │   │   └── Narrative/  # MemoryFragment, OrioDialogue
│   │   ├── Systems/        # AudioManager, InputManager, NullVisuals
│   │   └── Editor/         # BuildScript, ChamberValidator
│   ├── ScriptableObjects/
│   │   ├── TilePhysics/    # 13 tile configs
│   │   ├── ChamberData/    # 101 chamber configs
│   │   └── MemoryFragments/# 100 fragment configs
│   ├── Prefabs/
│   └── Resources/
├── Shared/                 # Symlink to ../shared/
└── StreamingAssets/
    ├── Chambers/           # JSON chamber data
    ├── MemoryFragments/    # JSON fragment data
    └── Audio/              # Compressed streams
```

### Addressables Groups
- `shared_graphics` (tilesets, UI, particles)
- `shared_audio` (SFX, music stems -- adaptive layers)
- `sector_*` (backgrounds, sector-specific tiles, Null shaders)
- `chambers` (JSON data)
- `ember` (character atlas, animations, gauntlet FX)

---

## 11. Platform-Specific

### Steam (PC)
- **Steamworks.NET**: 25 achievements (chamber milestones, fragment collection, speedrun), leaderboards (time, moves), cloud saves, workshop (chamber editor post-launch)
- **Input**: Keyboard, mouse, gamepad (full remapping)

### PS5
- **DualSense**: Haptic per tile type (Anchor = heavy thud, Spring = tension release, Ghost = subtle buzz), adaptive triggers for push force
- **Activity Cards**: "Complete Sector 3", "Find Fragment 47", "Speedrun Chamber 1-1"
- **Trophies**: Platinum for 100% + True Ending


---

## 12. Accessibility (Built-In, Not Afterthought)

- **Colorblind**: 4 modes (Protanope, Deuteranope, Tritanope, Monochrome) -- symbols + color
- **Game Speed**: 25%-200% (affects cascade sim speed, not Ember movement)
- **Remappable Controls**: Full keyboard/gamepad
- **Screen Reader**: Menu narration (TMP + accessibility plugin)
- **High Contrast**: UI mode
- **Reduced Motion**: Disable camera shake, particle trails, screen effects
- **Assist Mode**: Infinite phase shifts, no death, slow cascade (0.25x), tile hints
- **Text Size**: Scalable UI text (100%-200%)

---

## 13. Milestones

| Milestone | Target | Criteria |
|-----------|--------|----------|
| **M0: First Push** | **Week 2** | **1 playable chamber (Antechamber), Ember moves, pushes Prime tile, cascade triggers, Core activates, memory fragment plays** |
| **M1: Graybox** | Week 4 | 5 chambers playable, all 13 tiles coded, Ember abilities work |
| **M2: Vertical Slice** | Week 8 | Sector 0 + 1 polished (20 chambers), art, audio, narrative, Null visuals |
| **M3: Content Complete** | Week 16 | All 101 chambers, all sectors, all fragments, true ending |
| **M4: Steam Build** | Week 18 | Steam build passing, achievements, leaderboards, workshop ready |
| **M5: PS5 Cert** | Week 22 | Sony submission, TRC pass, DualSense features |
| **Launch** | Week 24 | Steam + PS5 simultaneous |

---

## 14. Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| AI asset inconsistency | High | Medium | Curate heavily, hand-polish hero assets (Ember, Zero Tile) |
| Narrative/puzzle dissonance | Medium | High | Playtest weekly: "Does this chamber teach the story?" |
| PS5 dev kit access | Medium | High | Target Steam first; PS5 stretch via W4 Games |
| Scope creep (101 chambers) | High | Medium | **Fixed scope**: 101 chambers = hard cap. Procedural validation, not procedural generation. |
| Cascade physics bugs | Medium | High | Deterministic sim = full replay debugging. Property-based testing. |
| Legal (Pushover similarity) | Low | Critical | **Zero shared mechanics**: Our tiles are physics objects with mass/friction/magnetism. Pushover's are dominoes with fixed behaviors. Different physics, different narrative, different everything. |


---

## 15. Title Finalized

**Cascade Zero** -- descriptive, mysterious, implies origin story, not trademarked (verified).

---

## 16. Asset Generation Prompts (All Original)

### Graphics (Flux.1-dev + ControlNet Tile/Canny)
```
# Tileset (per sector palette)
"pixel art 32x32 Resonance tile, [type] design, [sector] theme, 16-color palette, clean edges, seamless, top-down, glowing pulse animation frames"

# Ember
"red panda character sprite sheet, 32x48, 4-frame walk, 3-frame jump, 2-frame climb, 3-frame push/pull, 2-frame sense, 4-frame phase shift, 2-frame dash, cute determined expression, russet cream white palette, glowing gauntlet left paw"

# Backgrounds (parallax layers)
"parallax background layer 1/2/3, [sector] theme, 1920x1080, seamless horizontal tile, atmospheric depth, mysterious ancient technology overgrown with nature, subtle animation (dust, light shafts, energy pulses)"

# Null Visuals
"creeping entropy effect, silent corruption, desaturation shader, static noise overlay, reality tear particles, non-copyrightable abstract horror"
```

### Audio (MusicGen / AudioGen -- All Original)
```
# SFX
"cute determined game sound, [type], short, clean, no reverb, -18 LUFS, loopable where needed"
"Resonance tile topple: Prime=clean click, Anchor=heavy thud, Nova=expanding ring, Spring=boing, Bridge=lock, Echo=chime, Vector=whoosh, Polar=hum, Ghost=fade, Fork=split tone, Gate=warp, Seed=grow, Zero=harmonic chord"

# Music (Adaptive Layers per Sector)
"ambient puzzle game music, [sector] atmosphere, 4 stems (melody, bass, texture, rhythm), 120 BPM, seamless loops, dynamic mixing based on Null level"
"Antechamber: warm, curious, safe"
"Rootward: earthy, organic, growing tension"
"Crystalvein: geometric, crystalline, precise"
"Archivum: ancient, scholarly, melancholic"
"Canopy: dappled, peaceful, deceptive"
"Emberfall: ashen, urgent, fragile"
"Frostcore: glacial, still, inevitable"
"Phaseward: ethereal, wrong, beautiful"
"Bifurcation: dual, conflicting, resolving"
"Apex: all themes combined, transcendent, final"
```

### Mechanics (Qwen3-Coder)
```
"C# Unity 6 script for [TileType] physics behavior. Deterministic grid-based. No UnityEngine.Physics. Implements ITileBehavior interface. Mass, friction, bounciness, special rules (crush, explode, delay, direction, magnet, phase, split, gate, grow, ride). Includes property-based tests (determinism, invariants)."
```

### Levels (GLM-5.3 / Custom Validator)
```
"Design a [difficulty] puzzle chamber for Cascade Zero. Grid 20x15. Available tiles: [list]. Constraints: unique solution, teaches [mechanic], reveals [lore beat], Null level [0-1]. Output JSON. Validate with A* solver."
```

---

## 17. First Push Milestone (M0) -- **Week 2 Goal**

**One Playable Chamber: The Antechamber (Chamber 0)**

| Component | Status | Notes |
|-----------|--------|-------|
| Ember Controller | [ ] | Walk, jump, push/pull, sense, dash |
| Tile System | [ ] | Grid, Prime tile, Anchor tile |
| Cascade Sim | [ ] | Deterministic, 2-tile chain |
| Visualizer | [ ] | Plays cascade, Ember reacts |
| Core Activation | [ ] | Particle burst, screen flash, sound |
| Memory Fragment | [ ] | 10-sec hologram + Orio voice (TTS placeholder) |
| Null Ambience | [ ] | Faint static at edges (safe here) |
| Save/Load | [ ] | Chamber completion persists |
| Build & Run | [ ] | **Playable on this computer** |

**Acceptance Test**: Human plays Antechamber start-to-finish, understands push mechanic, sees cascade, gets fragment, feels "I want more."

---

*Document Version: 1.0*  
*Last Updated: 2026*  
*Author: LoSoRe Original Games Team*  
*All content original. Zero copyrighted material. MIT Licensed.
