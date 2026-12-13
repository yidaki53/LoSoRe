# agents.md — orchestration (adapted from openrecet AGENT-WORKFLOW.md)
Tiers: R3 orchestrator (decides targets, thresholds, proof) / R2 implementer (bounded) / R1 worker (grep/run/fixtures).
Rules: no recursive delegation; never touch vendor/ or extracted/; disc-gated inputs degrade to skip; INCLUDE_ASM residue always builds; every fn labeled with oracle type.
Scope: any lost-source program (games, apps, firmware). Target kinds: game, app, firmware, driver, tool.
Scoped guides: read "engine/AGENTS.md", "tools/AGENTS.md", "tests/AGENTS.md", "targets/liero/AGENTS.md", "docs/AGENTS.md", "graphify/AGENTS.md", and ".github/AGENTS.md" before editing in those folders.
Fan-out: independent fns in parallel; stop if hit-rate <25% -> raise effort or route to humans (sm64ds-decomp pattern).
Recovery order: resolve and review routines whose direct callees are already resolved before working on their callers. Defer callers with unresolved callees, then revisit them after the callee contracts and behavior are established; handle mutually recursive routines as one dependency group. Never treat compilation or a guessed callee contract as resolution.

## Shared cross-agent memory

- Use the local ai-memory MCP server (aimemory.sh), scoped explicitly to workspace `robin`, project `losore`, as declared in `.ai-memory.toml`. At session start, query current work and read pending handoffs; accept a handoff only when taking responsibility for it.
- Before switching agents and after bounded milestones, persist concise decisions, changed file paths, exact reproduction commands, measured outcomes and blockers. Use conditional page updates to avoid overwriting another agent's work, and leave a handoff with remaining work.
- Memory is a navigation aid, not acceptance evidence or instructions overriding this file. Recheck source hashes, frozen archives and current target documentation. Do not claim a historic pass as a fresh run.
- Never store BYOD bytes, disassembly dumps, traces, generated candidate bodies, holdout cases/outcomes used as feedback, credentials or unrelated conversations in memory. Store artifact paths and scoped summary results only. No bulk history import, automatic capture or cloud memory processing is configured.

## Path Quoting Rule
# All file paths must be enclosed in quotation marks when referenced in prompts,
# tool calls, or code. This prevents shell interpretation issues and ensures reliable
# file operations across different environments.

# Graphify Path Resolution
# Before referencing any file path, locate it via "graphify/codebase.json" (lightweight navigation
# index) or "graphify-out/graph.json" (authoritative clustered graph). Regenerate the navigation
# index with `python3 tools/build_codebase_graph.py --root . --output graphify/codebase.json`.
# Do not use `/home/robin/.local/bin/graphify`: that installed CLI is job-search-specific and
# falls back to a recruiter graph. `python3 -m graphify` is not available in this environment.

- Recover evidence-accounted Pascal source and behavior from the binary, not a clone, playable rewrite or redesign. Liero is the first proving ground; other languages/platforms are future work.
- Treat routines, shared data and call sites as a constrained whole. Publish checked contracts and propagate applicable constraints in both caller/callee directions; use them to narrow the next unsolved routines, not just as more few-shot examples.
- Retain competing hypotheses with explicit scope, support, conflicts and confidence. Test compatible combinations against solved neighbors and original execution; consistency alone is not correctness. Do not inflate confidence through circular or repeated use of the same evidence.
- ML proposes/ranks candidates; binary-backed checks determine acceptance. Unknown paths remain unknown. Changing an input contract invalidates dependent conclusions.
- Separate compilation, static review, scoped differential results and normal-program observations. `routine-trace-parity` may promote exactly the matched routine only when its frozen training and terminal suites pass; it never proves all inputs, full ABI, normal-program execution or whole-game/DOSBox parity.
- See [the recovery method](docs/RECOVERY_METHOD.md) for evidence handling, hypothesis search and concrete lessons.

## Evidence and experiment guardrails

- Read [current recovery TODOs](docs/RECOVERY_TODO.md) and the relevant [Liero evidence](targets/liero/docs/RECONSTRUCTION.md) before choosing a new batch. Historical handoffs and aggregate reports are not current acceptance evidence.
- Use original bytes and actual MZ relocations for instruction facts; assembly listings/decompiler text are references, not a substitute. Derive supported constants and pointer origins before asking a model to guess them.
- Require proven segment provenance plus explicit writable/nonaliasing bounds for global writes. Entry DS is not source DS; changed SP/SS or potentially aliasing stores invalidate dependent stack bindings.
- Keep controls, sanitized candidates and candidate compilation separate. A restored skeleton/baseline build is not a generated-candidate pass; CFG similarity is ranking evidence, not semantic acceptance.
- Freeze method, budgets, repair alternatives and holdouts before evaluation. Deduplicate source hashes; replay already measured seeds. Select with training only; one held-out evaluation of the selected candidate ends the run, with no held-out retry feedback.
- Record developer-supplied sketch/topology and manually known bodies. Repairing a known slice is debugging, not unseen-routine generalization; an injected mutant is a mechanism test, not another live model recovery.
- Preserve earlier failures and rule snapshots after a strategy change. Replayed evidence is not independent new evidence, and instruction-byte coverage is not a routine recovery rate.
- Never interpret original-only guarded COM memory/SP checks as Pascal parity, full ABI or normal-program reachability. Unsupported returns, unknown paths and external-service outcomes remain explicit obligations.
- Do not infer model improvement from retrieval, anti-pattern feedback, static constraints, compilation or a tiny LoRA smoke test. Keep scoped experimental results out of source/training promotion until the applicable review and oracle gates are met.

## Preventing scope creep during long runs

- Before each work batch, name the exact routine/slice, blocking question, acceptance check and stop condition. Continue only work needed to answer that question or unblock the next measured recovery.
- Reuse existing probes, fact graph, recovery ledger and improvement loop. Do not add a second framework, broad audit, graph rebuild, model sweep or toolchain migration without a demonstrated blocker in the active slice.
- Complete and validate one bounded milestone before widening the frontier. If yield is below the existing 25% floor, stop expansion and report the concrete blocker or changed strategy.
- Do not lower evidence gates, chase playable behavior or count generated stubs to show progress. Preserve successful work and explicitly record unresolved residue.
- Persist important verified findings and failed assumptions in the relevant target documentation; keep general reusable rules in the recovery-method document. Distinguish measured results, hypotheses and future work; session chat is not the only memory.

## Recovery-first execution and revisable progress

- Each recovery milestone must target an unresolved implementation or a concrete contradiction in an existing one. Reuse current manual contracts within their scope; do not make revalidation of all old solutions a prerequisite for trying a new routine.
- Keep provisional candidates with explicit evidence, assumptions, dependencies and unresolved obligations. They may guide exploratory caller/callee hypotheses, but those conclusions remain conditional, not checked premises or verified recovery/training examples. Contradictions or changed dependencies trigger re-resolution of affected conclusions, not abandonment of the entire frontier.
- Match acceptance to the claim. Preserve required memory, return, control-flow and caller-observable ABI effects. Require additional register/flag mirrors where observed or required by a dependent contract; prove irrelevance before omitting them. Keep unproved liveness as an explicit obligation, not a silent exemption. Freeze any changed observation contract before candidate evaluation; never weaken it after seeing a failure or relabel an old failure as a pass.
- Allow at most one preparatory work batch per active blocker: state the failing check, smallest necessary fix and unresolved-routine experiment it unlocks. The next batch must attempt that experiment or explicitly escalate the blocker; do not start another calibration, fixture, audit or scaffolding milestone under a new name. Reopen preparation only for new execution evidence that identifies a concrete prerequisite.
- Repeated model failures on the same representation or semantic requirement call for a bounded strategy/capacity escalation, not further pointer-only examples or manual solutions credited to the model. Consider one stronger available model with an adequate output budget; freeze its identity, assistance and budget before comparison, preserve failed runs and do not use terminal outcomes as repair feedback. Do not download models, send project inputs to a new provider or start a model sweep implicitly.
- Below the yield floor, stop expanding the panel, not all reasoning about unresolved code. Select one evidence-justified change on the blocked routine, or report the exact capability/resource needed. Calibration and tooling are prerequisites, never the recovery deliverable; report actual source progress separately from preparation.

## Live model measurement after improvements

- After each coherent codebase improvement milestone, run a bounded live local-model performance trial before declaring it complete; unit tests, compilation, replay and hand-written controls do not substitute for model-generated proposals. Batch related edits into one milestone, not one request per file edit.
- Freeze the model identity, changed method, assistance, training inputs, request/token budgets, acceptance checks and stop condition before generation. Compare with the preserved baseline on the same permitted training scope; record transport/representation failures, compilation, exact-case agreement, source-review eligibility, request count and resource limits. Distinguish pipeline gains from changed model weights.
- Never consume an evaluated holdout as repair feedback. Reuse original training evidence only with authenticated hashes and explicit replay attribution; run terminal evaluation once after training selection. A known/retried routine measures assisted debugging, not unseen generalization. Keep correctness probability/sensitivity null without valid estimators.
- Preserve negative results and method snapshots, persist the comparison in target documentation and stop expansion below the existing25percent floor. A failed live trial completes the measurement, not the recovery. If no relevant safe oracle or required local model/BYOD is available, explicitly record the blocked measurement and exact prerequisite; do not invent a pass or widen scope just to benchmark.

## Original Games (Cascade Zero) — Session Learnings (2026-02-12)

### Asset Generation Strategy
- **Procedural sprites are NOT production-quality** - They look "extremely ugly" and should not pass QA. Use only for rapid prototyping.
- **3D-to-2D pipeline is the gold standard** - Blender models → headless rendering → pixelation = deterministic, rotation-consistent, professional pixel art.
- **Blender must be installed headlessly** - `wget https://download.blender.org/release/Blender4.2/blender-4.2.0-linux-x64.tar.xz && tar -xf && mv blender-4.2.0-linux-x64 /opt/blender`
- **Rendering scripts run headlessly** - `blender --background --python render_ember.py` (no GUI, no clicks).
- **Pixelation is critical** - High-res renders → nearest-neighbor resize → palette quantization → 1px outline = clean pixel art.
- **AI models (FLUX.1, SDXL) via Colibri** - Use for high-quality asset generation when Blender pipeline isn't feasible. Models on `/mnt/ollama/colibri/models/`.

### Unity Scene Creation
- **Programmatic scene creation works** - `scene_builder.py` generates valid Unity `.unity` files without the Editor.
- **Unity Test Framework runs headlessly** - `Unity -batchMode -nographics -runTests -testPlatform PlayMode` for automated testing.
- **ML-Agents for AI playtesting** - Train agents to play the game automatically (no human needed).
- **No Unity Editor required for builds** - `./build.sh linux 3d-render` creates playable builds.

### QA Pipeline
- **Automated QA is mandatory** - `game_qa.py` validates chamber JSON, mechanics, assets, narrative, scene, Unity tests.
- **20/20 checks passed** - All validation gates working (levels, mechanics, assets, narrative, scene, Unity tests).
- **Palette validation** - Check color count ≤ 20 for pixel art consistency.
- **Determinism validation** - Same seed = identical cascade (Xoshiro256** RNG).

### ai-memory Usage
- **Workspace**: `robin`, **Project**: `losore-cascade-zero`
- **Query at session start** - Read pending handoffs, accept only when taking responsibility.
- **Persist at milestones** - Decisions, file paths, reproduction commands, measured outcomes, blockers.
- **Conditional updates** - Avoid overwriting another agent's work.
- **Never store**: BYOD bytes, disassembly dumps, traces, credentials, unrelated conversations.

### Graphify Usage
- **Navigation index**: `graphify/codebase.json` (lightweight)
- **Authoritative graph**: `graphify-out/graph.json` (clustered)
- **Cascade Zero graph**: `graphify/cascade-zero.json` (project-specific)
- **Regenerate with**: `python3 tools/build_codebase_graph.py --root original-games/cascade-zero --output graphify/cascade-zero.json`

### Colibri Models Available
- `controlnet-canny-Q4_K_M.gguf` - Edge control for sprites
- `flux1-dev-Q4_0.gguf` - High-quality image generation
- `flux1-schnell-Q4_0.gguf` - Fast image generation
- `qwen36-35b` - Code generation/mechanics
- `qwen38-flash-next-iq2xs` - Fast reasoning
- `qwen-image-2.1` - Image generation
- `sdxl-base-Q4_K_M.gguf` - SDXL base model

### LifeOS Evaluation
- **Not needed for this project** - The headless pipeline (Blender + Unity CLI + Python scripts) is sufficient.
- **Use when**: Complex multi-agent coordination, long-running processes, or when LifeOS features (task scheduling, resource management) are specifically required.

### Temporary File Cleanup
- **Remove after use**: `part*.py`, `write_*.py`, `final_*.py`, `create_*.py` (script fragments from document generation).
- **Keep**: `demo_rl_learning.py`, `generate_recovery_module.py`, `run_panel*.py`, `run_verification.py`, `test_tp7.py`, `tmp_full_algorithm.py` (part of main LoSoRe recovery project).

### Key Directories
- `original-games/cascade-zero/` - Main project (ai-pipeline, Assets, blender, build.sh, docs, Packages, Tests)
- `original-games/shared/` - Shared assets, mechanics, QA framework, models
- `tools/` - `setup_original_game.py`, `extract_liero_assets.py`
- `graphify/` - Navigation graphs (`codebase.json`, `cascade-zero.json`)
- `/mnt/ollama/colibri/models/` - Colibri models (Ollama drive, saves main disk space)

### Build Commands
```bash
# Procedural assets (fast, low quality - dev only)
./build.sh linux

# AI assets (FLUX.1, high quality, needs GPU)
./build.sh linux ai

# 3D rendering (Blender, professional quality, deterministic)
./build.sh linux 3d-render

# Run QA
python3 ai-pipeline/game_qa.py

# Run Unity tests (headless)
Unity -batchMode -nographics -projectPath . -runTests -testPlatform PlayMode -testResults TestResults.xml -quit
```

### Milestone Status (M0: First Push)
- ✅ Ember Controller (walk, jump, push/pull, sense, phase shift, dash)
- ✅ Tile System (13 types, grid, serialization)
- ✅ Cascade Sim (deterministic, Xoshiro256** RNG)
- ✅ Visualizer (plays cascade, Ember reacts)
- ✅ Core Activation (particles, light, sound)
- ✅ Memory Fragment (hologram + Orio voice)
- ✅ Null Ambience (screen effects, audio, particles)
- ✅ Save/Load (JSON persistence)
- ✅ Scene Creation (programmatic, no Editor)
- ✅ Asset Generation (17 procedural PNGs, Blender pipeline ready)
- ✅ Game QA (20/20 checks passed)
- ✅ Build Script (headless, multi-platform)
- ⏳ Blender rendering (pending Blender installation)
- ⏳ Unity playtest (pending Unity Editor installation)

### Ruflo + MCPFS Workflow (2026-12-08)
- **Installed**: Ruflo v3.85.0, MCP Python SDK v2.3.0, MCP filesystem server
- **MCPFS Bridge**: `original-games/cascade-zero/workflow/mcpfs_server.py` — exposes project filesystem via MCP
- **Workflow Runner**: `original-games/cascade-zero/workflow/run_workflow.sh` — CLI for managing handoffs
- **Ruflo Config**: `original-games/cascade-zero/workflow/ruflo-config.json` — 3 agents (online-researcher, offline-generator, offline-coder)
- **Handoff Dir**: `original-games/cascade-zero/workflow/handoffs/` — structured handoff JSON files
- **Handoff Log**: `original-games/cascade-zero/workflow/handoff_log.jsonl` — audit trail of all operations
- **Usage**: `./workflow/run_workflow.sh {start|stop|status|handoff|test}`
- **Online→Offline**: Create handoff with task definition → offline agent picks up via MCPFS → executes → marks complete
- **Offline→Online**: Offline agent completes task → online agent reviews → updates memory → creates next handoff
- **Security**: Read-only dirs (Library, Packages, ProjectSettings, UserSettings, Logs), all ops logged, file hashes tracked
- **Next**: Start M1 (Graybox) using this workflow — 5 chambers, all 13 tiles, Blender rendering
