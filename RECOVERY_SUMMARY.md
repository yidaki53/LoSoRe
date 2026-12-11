# LoSoRe Liero Source Recovery Summary

## Project Status (2026-12-11)

### Recovery Goal
Recover Liero's lost Pascal source code through learning-based decompilation and oracle-verified Pascal body reconstruction.

### Current Recovery Metrics
| Metric | Value | Meaning |
|--------|-------|---------|
| Total functions inventoried | 295 | `targets/liero/functions.json` |
| Oracle-verified Pascal bodies | 40 | `routine-trace-parity` oracle |
| Blocked (no fixture) | 17 | `blockers` in knowledge store |
| Candidates (skipped) | 93 | `candidates` in knowledge store |
| Unreviewed remaining | 254 | `recovery.json: unreviewed` |

### Recovery Progress
- **40/295 functions verified** = 13.6% recovery
- Verified functions listed in: `knowledge.store.targets.liero.verified.routine-trace-parity`
- 2026-12-11 strict-oracle reconciliation: the 15 routines promoted 2026-11-29
  were re-attested under the restored strict comparison; 7 stay verified, 8 are
  demoted (register/flag mismatch or compile failure). The ledger went 48 → 40.
  See `targets/liero/docs/RECONSTRUCTION.md` § "Strict-oracle reconciliation".

### Verified Functions (40)
Key verified functions include:
- FUN_1ea2_01f0, FUN_1ec2_0000, FUN_1ec2_086b, FUN_1ec2_09bd
- FUN_235c_04f3, FUN_235c_06d7, FUN_235c_0aeb, FUN_235c_135f
- FUN_249c_0013, FUN_24dd_00b1, FUN_24dd_02b9, FUN_24dd_04dc
- FUN_24dd_0582, FUN_24dd_05e8, FUN_24dd_05fd (were `in_progress`)
- FUN_24dd_4141 (was `compiled_candidate`)
- FUN_24dd_455e, FUN_24dd_462e, FUN_24dd_46b1 (were `partially_recoverable`)
- FUN_24dd_48e1, FUN_24dd_4905, FUN_24dd_4919

### Blocked Functions (17 - cannot verify with current oracle)
All blocked by: "no routine-trace fixture for target routine"
- FUN_1000_05a4, FUN_1000_9e7a, FUN_1000_a816, FUN_1000_b3fe
- FUN_1ea2_01a8, FUN_1ec2_00a5, FUN_1ec2_13a4, FUN_1ec2_13c5
- FUN_235c_1380, FUN_2494_001e, FUN_24dd_1ee4, FUN_24dd_36b7
- FUN_24dd_36bc, FUN_24dd_3b5d, FUN_24dd_3c48, FUN_24dd_4161, FUN_24dd_46e9

### Candidates (93 - skipped status)
Functions currently marked as candidates but not yet processed.

### Remaining Unreviewed (254 functions)
Functions that haven't been processed by the recovery loop yet.

### Oracle and Promotion
- **Oracle**: `routine-trace-parity` - verifies via training/terminal case matching
- **Promotion policy**: `only matching oracle relpaths promote source`
- **Verified functions** have: training compile passed (returncode 0), terminal suites match 56/56 cases

### Files Tracking Recovery State
- `recovery_results.json` - authoritative status (40 oracle_verified, 10 reviewed_unattested, 245 unrecovered)
- `recovery.json` - function status tracking (source_recovered: 29, in_progress: 2, partially_recoverable: 10, unreviewed: 254)
- `knowledge/` - RL knowledge store with per-function verification records
- `targets/liero/src/` - 304 `.inc` files (some functions have multiple versions)

### Next Steps Toward 100%
1. **Generate routine-trace fixtures** for the 17 blocked functions
2. **Continue recovery_loop** for the 254 unreviewed functions
3. **Try alternative oracles** or verification methods for blocked functions
4. **Process the 93 candidates** functions
5. **Record each promoted function** in ai-memory for persistent state

### How to Continue
- Run: `python3 engine/recovery_loop.py --target liero --oracle routine-trace-parity`
- Generate fixtures for blocked functions by compiling and creating test suites
- Use `python3 run_verification.py --target liero --oracle routine-trace-parity` to regenerate status
- Record progress in ai-memory using the configured `AiMemoryClient`

### Ai-Memory Configuration
- Project: `losore`
- Workspace: `robin`
- Data dir: `~/.local/share/ai-memory`
- Server: `http://127.0.0.1:49374`
- Config: `~/.ai-memory.toml`
