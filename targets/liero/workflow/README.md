# Liero Recovery Workflow: Ruflo + MCPFS

Adapts the Cascade-Zero online↔offline agent handoff workflow
(`original-games/cascade-zero/workflow/`) to the Liero reverse-engineering
target (`targets/liero/`). Same orchestration pattern, different domain:
instead of generating sprites and C# mechanics, the agents recover Pascal
routines and verify them against the binary.

## Architecture

```
Online Agent (Claude/Cline)  --MCP-->  MCPFS Server  --filesystem-->  targets/liero (scoped)
Offline Agent (Ollama/Colibri) --MCP--> MCPFS Server  --filesystem-->  targets/liero (scoped)
```

## Cascade-Zero → Liero mapping

| Cascade-Zero concept          | Liero equivalent                                        |
|-------------------------------|---------------------------------------------------------|
| Project root                  | `targets/liero/` (MCP view rooted at the LoSoRe repo)   |
| `offline-generator` (sprites) | `offline-decompiler` (llm4decompile Pascal candidates)  |
| `offline-coder` (C#/Unity)    | `offline-coder` (Pascal reconstruction, ABI/call-graph) |
| `offline-coder-ergo`          | `offline-coder-ergo` (complex/dependency-group reasoning) |
| (none)                        | `offline-verifier` (compile + parity, deterministic)    |
| Milestone (M0/M1)             | Recovery status (295-function ledger)                   |
| Handoff = "generate sprites"  | Handoff = "recover `FUN_24dd_XXXX` and verify parity"   |

## Components

- **`mcpfs_server.py`** — MCP filesystem bridge with a Liero-specific access
  policy (write limited to `src/docs/tests/config/pascal/tools/workflow`;
  evidence and references read-only). Adds `get_project_status` and
  `get_recovery_status` tools backed by `recovery.json`.
- **`ruflo-config.json`** — agent definitions (online-researcher,
  offline-decompiler, offline-coder, offline-coder-ergo, offline-verifier),
  swarm topology, ai-memory (`robin` / `losore`), and the access policy.
- **`ruflo.py`** — polling orchestrator. Uses the MCP SDK HTTP client and
  stdlib `urllib` (no `httpx` dependency). Dispatches handoffs to Ollama models
  or the deterministic verifier.
- **`run_workflow.sh`** — CLI for start/stop/status, handoff lifecycle, and the
  existing `make` build/test targets.

## Quick start

```bash
cd targets/liero

# Sanity checks (no server, no model calls)
./workflow/run_workflow.sh test

# Start the MCPFS bridge (port 8766)
./workflow/run_workflow.sh start

# Current recovery state + server status
./workflow/run_workflow.sh status

# Create a recovery handoff (online -> offline)
./workflow/run_workflow.sh handoff create \
  "Recover FUN_24dd_1190 (buffer handler)" \
  "Propose a Pascal candidate preserving 16-bit TP7 ABI and memory effects" \
  "targets/liero/asm/FUN_24dd_1190.s,targets/liero/decomp/FUN_24dd_1190.c" \
  "Compile with FPC -Mtp and run routine-trace-parity"

# Poll and process pending handoffs once (offline)
python3 workflow/ruflo.py --once

# List / complete handoffs
./workflow/run_workflow.sh handoff list
./workflow/run_workflow.sh handoff complete <id> "<result>"

# List unreviewed proposals written by offline agents
./workflow/run_workflow.sh proposals

# Build / test the recovered Pascal
./workflow/run_workflow.sh build
./workflow/run_workflow.sh test-dat
./workflow/run_workflow.sh test-runtime

# Stop the server
./workflow/run_workflow.sh stop
```

## Handoff flow

1. Online researcher picks the next routine from `docs/RECOVERY_TODO.md` and
   `targets/liero/recovery.json`, and creates a handoff naming the routine,
   its `asm/`/`decomp/` references, and the acceptance check.
2. `ruflo.py` routes the handoff: decompile/candidate → `offline-decompiler`;
   Pascal/ABI/contract → `offline-coder`; complex/dependency → `offline-coder-ergo`;
   verify/parity/compile → `offline-verifier`.
3. LLM agents read the references via MCPFS and write an **unreviewed proposal**
   to `workflow/proposals/<id>.inc|pas` (never into `src/`).
4. The verifier runs `make test-runtime` (or a configured command) and reports
   return code + output.
5. The online researcher reviews the proposal and measured results, promotes
   only oracle-backed routines into `src/`, updates `recovery.json` /
   `knowledge.json`, and persists decisions to ai-memory.

## Guardrails (from `agents.md` and `targets/liero/AGENTS.md`)

- `extracted/liero/` and `vendor/` are read-only evidence; the server never
  writes there and `extracted/` is not in the writable set.
- `asm/` and `decomp/` are references, not acceptance evidence; they are
  read-only over MCPFS.
- LLM output is a *proposal*; compilation or a guessed callee contract is not
  resolution. Only oracle-backed `routine-trace-parity` promotes a routine.
- No disassembly dumps, traces, or candidate bodies are written to ai-memory;
  only artifact paths and scoped summary results.

## Security

- Write access is limited to the Liero working set; everything else is
  read-only or denied (`.ai-memory`, `.git`, `.venv`, caches, unrelated packs).
- Path resolution rejects any traversal outside the repository root.
- All operations are logged to `workflow/handoff_log.jsonl`; file hashes are
  tracked on write.
