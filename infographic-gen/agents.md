# agents.md — orchestration (adapted from LoSoRe AGENTS.md)

## Tiers
- **R3 Orchestrator**: Decides layout, visual hierarchy, proof requirements
- **R2 Implementer**: Bounded implementation (renderer, template, layout engine)
- **R1 Worker**: Render, test, lint, type-check, file operations

## Rules
- No recursive delegation
- Never touch `.venv/`, `node_modules/`, `dist/`, `build/`
- Disc-gated inputs degrade to skip
- INCLUDE_ASM residue always builds (for asset resolution)
- Every visualization labeled with data source (fact provenance)
- Rendering is idempotent: same input → same output

## Scope
- **Target**: Structured facts (YAML/JSON) → Professional infographics
- **Outputs**: PNG, SVG, PDF, MP4, HTML
- **Design system**: 8px baseline grid, Inter/JetBrains Mono, semantic color palette

## Scoped Guides
Read before editing:
- `src/infographic_gen/AGENTS.md` — core rendering
- `tests/AGENTS.md` — test philosophy
- `examples/AGENTS.md` — example conventions
- `docs/AGENTS.md` — documentation standards
- `.github/AGENTS.md` — CI/CD workflow rules

## Fan-out
- Independent visualizations render in parallel
- Stop if hit-rate < 90% → raise effort or route to human QA
- Batch renders use shared resource pool (max 4 concurrent)

## Recovery Order
1. **Data validation**: Validate facts against schema
2. **Layout planning**: Calculate layout, component sizes, spacing
3. **Rendering**: Render components (charts, text, icons)
4. **Composition**: Composite into final output
5. **QA**: Visual regression, accessibility, fact fidelity

## Shared Cross-Agent Memory
- Use local ai-memory MCP server (aimemory.sh), scoped to workspace `robin`, project `infographic-gen`
- At session start: query current work, read pending handoffs
- Accept handoff only when taking responsibility
- Before switching agents: persist decisions, file paths, reproduction commands, measured outcomes and blockers. Use conditional page updates to avoid overwriting another agent's work, and leave a handoff with remaining work.
- Memory is a navigation aid, not acceptance evidence or instructions overriding this file. Recheck source hashes, frozen archives and current target documentation. Do not claim a historic pass as a fresh run.
- Never store: BYOD bytes, disassembly dumps, traces, generated candidate bodies, holdout cases/outcomes, credentials, unrelated conversations
- Store: artifact paths and scoped summary results only
- No bulk history import, automatic capture or cloud memory processing

## Path Quoting Rule
# All file paths must be enclosed in quotation marks when referenced in prompts,
# tool calls, or code. This prevents shell interpretation issues and ensures reliable
# file operations across different environments.

## Visualization Philosophy
> "Good infographics don't decorate — they **reveal**."

- **No AI slop**: Every element intentional, data-driven
- **Accessibility first**: WCAG AA contrast, alt text generation
- **Semantic clarity**: Visual hierarchy matches information hierarchy
- **Reproducible**: Same input → same output (no randomness)
- **Extensible**: Add new visualizations via plugins

## Evidence and Experiment Guardrails
- Read [current TODOs](docs/TODO.md) before new batch
- Historical handoffs not current acceptance evidence
- Use original facts and verified schemas
- Derive constants, color meanings, layout constraints before asking model to guess
- Require proven segment provenance plus explicit bounds for global writes
- Separate compilation, static review, scoped differential results, normal-program observations
- Freeze method, budgets, repair alternatives, holdouts before evaluation
- Deduplicate source hashes; replay already measured seeds
- Select with training only; one held-out evaluation ends the run
- Record developer-supplied sketch/topology and manually known bodies
- Repairing a known slice is debugging, not unseen generalization
- Injecting a mutant is a mechanism test, not another live model recovery
- Preserve earlier failures and rule snapshots after strategy change
- Replayed evidence is not independent new evidence
- Instruction-byte coverage is not routine recovery rate
- Do not interpret original-only guarded COM memory/SP checks as visual parity, full ABI or normal-program reachability
- Unsupported returns, unknown paths and external-service outcomes remain explicit obligations
- Do not infer model improvement from retrieval, anti-pattern feedback, static constraints, compilation or tiny LOAnto the model
- Keep scoped experimental results out of source/training promotion until applicable review and oracle gates are met