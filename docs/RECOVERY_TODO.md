# Recovery TODOs

Checkpoint: 2026-12-11 — strict-oracle reconciliation complete; the ledger is
at 40 oracle-verified bodies (see
`targets/liero/docs/RECONSTRUCTION.md` § "Strict-oracle reconciliation"). This
is the persistent recovery backlog, not an
instruction to execute every future task. Session SQL tracks execution;
these IDs and acceptance gates make the next batch understandable without
that session. See [current handoff](../CONTINUATION_SUMMARY.md),
[method](RECOVERY_METHOD.md) and
[target measurements](../targets/liero/docs/RECONSTRUCTION.md).

## Completed evidence milestones

| Status | Milestone | Evidence and qualification |
| --- | --- | --- |
| Done | Retrieval and local adapter infrastructure | Cross-project/task labels and local training/inference smoke tests; no demonstrated real-project recovery gain |
| Done | Isolated, resumable candidate evaluation | Preserve raw output, sanitizer/build/oracle failures and hashes; baseline compilation is separate |
| Done | Binary census and alternate-entry accounting | Byte/relocation-bound streams and call provenance; coverage/decoded destinations are not source recovery |
| Done | Manual/composed file-input contracts | Original-byte probes, actual callees, dirty objects, callback/refill and stack checks; scoped, not full-program parity |
| Done | Automatic close/refill PoC | Close 8/8 training, 16/16 holdout; refill 64/64, 32/32; supplied sketches |
| Done | Constructor failure analysis | 17 compiled hypotheses, zero training passes; 0/1 slice yield stopped expansion |
| Done | Model list expansion for Ollama trials | Added Kimi K2 Thinking, Qwen3-Coder-480B-A35B-Instruct, Qwen3-Coder-Next to ACTION_MODEL in engine/rl_engine.py for future trial phases after existing 480B download completes |
| Done | Frozen transfer assessment | 4/18 bytes at 492c, no writes; historical failure preserved |
| Done | `global-transfer`, `global-measure`, `global-record` | Shared segment/global rules; explicit DS window; three 8192-byte original-only checks; 184 focused tests |
| Done | Routine-oracle RTL bridge | qwen classified `Move`; deterministic v3 renderer passed 56/56 training and 56/56 terminal cases; promoted only `FUN_24dd_48e1` under `routine-trace-parity` |
| Done | Packed-copy bridge | qwen1.5 classified `CopySkipHighCountLowForward`; deterministic v2 renderer passed compile, 56/56 training and 56/56 terminal cases; promoted only `FUN_24dd_4141`; v1 compile failure preserved |
| Done | Automatic verified-data bootstrap | `engine/bootstrap.py` searches frozen representations, selects on training only, runs terminal once per training pass, promotes only after routine parity and feeds verified same-target examples back into prompts |
| Done | Bootstrap-produced routine | `bootstrap-move-forward-v2` classified `Move` for `FUN_24dd_3d68`; the forward byte loop passed compile, 56/56 training and 56/56 terminal cases; promoted under `routine-trace-parity`, with v1's `14/56` failure preserved |
| Done | Binary-derived evidence packets | `engine/target_packet.py` binds binary/routine hashes, raw bytes, assembly safety and deterministic byte facts for a target subfolder; no source examples, decompiler output, arbitrary labels or online-agent seeds. The static gate is non-promoting and rejects tail jumps such as stickman `FUN_42b5_00e2` |
| Done | Normalization routine promotion | `FUN_24dd_455e` was promoted from local deterministic oracle lowering after compile and 56/56 training plus 56/56 terminal parity; three failed model representation arms are preserved and no terminal run followed a failed classification |
| Done | Arithmetic routine promotion | `bootstrap-arithmetic-v1` produced an unsupported classification; `trials/arithmetic-oracle-249c-20261122` promoted `FUN_249c_0013` from deterministic local rendering after compile and 56/56 training plus 56/56 terminal parity |
| Done | Initializer routine promotion | `FUN_24dd_40d6` was promoted from byte-derived `oracle-init-v1` lowering after compile and 56/56 training plus 56/56 terminal parity; the prior answer-shaped body was preserved |
| Done | Contract-derived autonomous recovery | `engine/contract_oracle.py` registers safe checked-contract leaves, the routine-agnostic synthesizer recognizes the register-shift-mask ASM shape, and `FUN_24dd_04dc` promoted after compile and 56/56 training plus 56/56 terminal original-trace parity |
| Done | Strict-oracle reconciliation (2026-12-11) | Re-attested the 15 routines promoted 2026-11-29 under the restored strict comparison (`trials/strict-sweep-20261211`, local/gitignored): 7 stay verified at 56/56, 8 demoted on register/flag mismatch or compile failure; ledger reconciled to 40 verified; `recovery_results.json` regenerated; the weakened AX-only `compare()` regression is not carried forward |

Most generated trials did not install source or demonstrate continual weight
learning. The exceptions are the routine-oracle and packed-copy bridges, the
bootstrap-produced forward-Move routine, the deterministic normalization,
arithmetic and initializer lowerings, and the contract-derived generic
register-shift-mask path, which promoted seven exact routines with terminal
evidence; they did not establish whole-game parity. The shared oracle
gate now automates source/RL/DL promotion for the autonomous loop and the
bootstrap path. Repeated replay is integrity validation, not additional
independent support.

### Implemented integration baseline: 2026-11-22

The single-loop integration is now wired: `"engine/matrix.py"` builds the
callee-first frontier, `"engine/target_packet.py"` supplies binary-derived
evidence, `"engine/generic_synthesizer.py"` renders routine-agnostic Pascal,
`"engine/recovery_loop.py"` orchestrates, and `"engine/oracle_gate.py"` shares
one verdict with source promotion, RL replay and DL eligibility.
`"verify.verify_status()"` reports `verified`, `failed`, `skipped` or
`not_verified` without turning skips into passes. `"run_verification.py"`
regenerates `"recovery_results.json"`; the current truthful status is 7
oracle-verified Pascal bodies, 28 reviewed bodies, 4 partial and 256
unrecovered. DAT round-trip is a scoped format check and cannot promote source.
CI now runs lint, typecheck, tests and the false-status assertion.
`"graphify/codebase.json"` is regenerated by
`"tools/build_codebase_graph.py"`; the installed `graphify` CLI is
job-search-specific and must not be used here.

### 22B-vs-1.5B benchmark: 2026-11-22

`python3 "tools/benchmark_matrix_models.py" --output "trials/matrix-benchmark-20261122-22b-vs-15b"` froze Matrix leaf `FUN_24dd_48e1`, prompt `468f5ea16cf01171d82e86a93bd36c128a08f65d21438732d970efc92323f833`, the same training/terminal corpora and pinned Ollama digests for `losore-llm4decompile-22b-v2:Q4_K_M` and `qwen2.5-coder:1.5b`. Each arm made one accepted request: the 22B response was empty and the 1.5B response was non-JSON. The conservative context guard refused the second repair request in both arms. Result: `0` compiled candidates, `0` terminal evaluations, `0` source promotions, `blocked-inference-not-semantic-yield`. This is an inference-format blocker, not evidence that either model is semantically correct or incorrect. Both archives replayed without re-execution. Preserve `trials/matrix-benchmark-20261122-22b-vs-15b/comparison.json`; do not reuse the terminal outcome as repair feedback.

### Raw-source representation gate: 2026-11-22

`python3 "tools/benchmark_matrix_models.py" --output "trials/matrix-representation-20261122-raw-source" --profile raw-source --representation-only` froze a plain-Pascal prompt `0fd0dc4ba58c6c0c92c31d9d81dd404f02d6116103697d6b1d7a22a0cece8c4c` with `raw-source` normalization, 4096 max tokens, 16384 context tokens and one request per pinned model. The 22B response was non-empty but C/asm-like and failed the required Pascal routine gate; the 1.5B response ended with `done_reason: length`. Result: `0` valid sources, `0` oracle calls, `0` promotions, representation-format blocker. Preserve `trials/matrix-representation-20261122-raw-source/comparison.json`; do not retry or tune from either response.

### Routine-oracle RTL bridge: 2026-11-22

`qwen3.8:27b` filled the near-token-exhaustion fallback: raw-source emitted
Pascal with inline `asm`/`REP MOVSB` and was rejected as forbidden directives;
`pascal-no-asm` then timed out at 600s. Colibri's endpoint refused connections,
and its current import path does not support the 22B Llama architecture.

The classification-only RTL bridge froze prompt
`43f993d3b8dccf1abaad4c0cd2a45674e8a097982668e4e3dd472b5851478977`. qwen1.5
classified `Move`. `rtl-template` failed compilation, `rtl-template-v2` compiled
but failed training `0/56` with terminal skipped. That training-only failure
exposed reversed copy direction and missing ABI residue. A new frozen
`rtl-template-v3` renderer passed compile, training `56/56` and terminal
`56/56`; source `sha256 7c9d354c46eff48d2ef2a84d053ea9e2eeba1dc735022fb88ae567a293e207ae`.
Only `FUN_24dd_48e1` was promoted under `routine-trace-parity`. Preserve
`trials/matrix-representation-20261122-qwen38/comparison.json`,
`trials/matrix-representation-20261122-pascal-no-asm-qwen38/comparison.json`,
`trials/matrix-representation-20261122-rtl-template-15b/comparison.json`,
`trials/matrix-representation-20261122-rtl-template-v2-15b/comparison.json`,
`trials/rtl-template-v2-15b-eval/result.json`,
`trials/matrix-representation-20261122-rtl-template-v3-15b/comparison.json` and
`trials/rtl-template-v3-15b-eval/result.json`. Do not retune from terminal
feedback or claim full-game parity from this routine-level result.

### Packed-copy bridge: 2026-11-22

`packed-copy-v1` froze a byte-packed-copy classification prompt for
`FUN_24dd_4141`. qwen2.5-coder:1.5b named `CopySkipHighCountLowForward`, but the
renderer used a stale skeleton declaration with `param_3: Longint` and failed
compilation; the archive `trials/packed-copy-20261122-4141-15b/comparison.json`
is preserved with no terminal run.

`packed-copy-v2` froze the byte-backed `Pointer` declaration as a distinct
method. `trials/packed-copy-20261122-4141-15b-v2/comparison.json` records prompt
`sha256 f3303a4aef30459e50b0ac7e79edc8524bdf6b28e80f7688d670d44c6d2fd984`,
classification `CopySkipHighCountLowForward`, compile success and source
`sha256 da405e3b7a95421804bfaea25e717869a03aad8150ada8ea011771107cef301c`.
`trials/packed-copy-v2-4141-15b-eval/result.json` records compile success with
original and candidate matching 56/56 training and 56/56 terminal cases. Only
`FUN_24dd_4141` was promoted under `routine-trace-parity`. Preserve both
archives; do not retry v1, reuse terminal feedback or claim general
pointer-copy/full-game parity.

Next batches in dependency order:

1. Preserve all measured gates and run a fresh `tools/run_bootstrap.py` archive
   for one new routine; propagate the verified `48e1`, `4141` and `3d68` contracts only
   through checked caller/callee or shared-data edges.
2. Choose one unimplemented callee-free routine with no prior answer-shaped
   knowledge; freeze a distinct method id, budgets and terminal holdout.
3. Use Colibri only for supported architectures once `http://127.0.0.1:8000/v1`
   actually serves; `qwen3.8:27b` remains the near-token-exhaustion fallback.
4. Add skeleton/skin prompting and solved-neighbor contracts from the promoted
   routines; keep training-only selection and one terminal evaluation.
5. Fine-tune only on oracle-verified pairs; audit base/delta before LoRA merge.
6. Only after Liero reaches 100%, transfer the Matrix to Stickman and other
   abandonware Pascal targets using sealed binary-derived evidence packets and
   a target-specific routine oracle. No stickman routine oracle exists yet;
   static packets cannot promote source.

## Suggested next batches, in dependency order

### Approved local capacity comparison, pending downloads (2026-11-16)

The explicit user-approved seven-arm48e1 comparison is separate from the
callback/device recovery frontier below. CUDA/Vulkan Colibri engines are built;
the GPU backend math test passes. The new opt-in local transport retains
existing source-trial gates and legacy defaults;66 focused tests and Ruff pass.

Three installed baselines and the verified/imported22B-v2 completed their
frozen two-request budgets with no eligible candidates and no terminal
evaluation. The6.7B model is the older release, not v2. Three pinned arms
remain unevaluated:33B,DeepSeekV4Flash0731,Qwen3-Coder480B.
Model downloads are running on `/mnt/ollama`.
Use the common freeze, method snapshots and shared12h budget under
`/mnt/ollama/experiments/colibri-48e1-20261116`; preserve its six consumed
requests for initial baselines plus two22B requests (eight total,
~382seconds), failures and all existing user work.

After each download verifies, bind exact local runtime identity and check
resource/context limits before its bounded trial. Do not reuse terminal
outcomes, retune from baseline failures, change representation/output gates,
substitute quants or expand the panel. The full comparison is not complete.
See the latest comparison subsection in
`targets/liero/docs/RECONSTRUCTION.md` for evidence paths, reproduction helpers,
disclosed specialist output limits and existing regression failures.

### Open-output cleanup and connected text errors: latest measured scope

The callee-first3711/374d/37b3/37d3 milestone and its0037 error integration are
delivered for checked default objects and empty descriptor/callback chains:

- **40/40 open-cleanup cases:**direct010f and nonzero04f4, used0/1/7/128;
  actual file success and invalid-handle6 are distinct from injected write5/
  close6 combinations. Output flush failure never suppresses close; close
  still marksD7b0, and a later error replaces the sticky status.
- **3/3 whole text-error cases:**actual original0037 follows3930, failing
  output, nonzero04f4,010f, second flush, close, diagnostics and real termination.
  One actual invalid-handle6 case; two injected mechanism cases. Full5299-byte
  endpoints agree with installed Pascal, including the first-write video/input
  snapshot (before diagnostics, not final diagnostic screen).
- **Corrected caller pair:**the unchanged original reports0155:textCS, not the
  earlier unmeasured0157 assumption. Preserve failed
  `files/text-error-integration-debug1-20261104`; compiled source mutants catch
  the wrong0157 and skipping close after a flush error.
- **Final validation:**1192 connected tests pass,3 existing xfail; Ruff and
  runner Pylance clean; full range-checked target builds with40 warnings.
  Final40/3-case archives are `files/open-error-final-20261104` and
  `text-error-integration-final-20261104`; both replay without execution.
  All six older text panels, scrolling, closed termination and original startup
  return also replay. One liveQwen3 request passes56training+56terminal with
  identical replay at `files/open-cleanup-model-regression-20261104`.
  Same known assisted corpus, no weight gain, source/example promotion or
  changed whole-review28/295/cleanpanel2/3.

**Next blocking question:**can the real descriptor/callback chains be bound to
writable, nonaliasing state and reviewed callee contracts? Actual callback
relative135c:1345 first depends on045d/032e; send0000 and receive001a busy-loop
without software timeouts. Existing ready-port mechanism evidence does not
establish real device progress. Resolve those leaves under justified hardware
conditions before their callers; otherwise keep the callback edge unresolved.
Do not substitute a success-returning port or general hardware emulator.

Pascal0000 startup remains a stub: original-only startup return does not recover
CPU/vector/constructor/opening bodies or establish later lifetimes. NativeTP7
ABI, redirected378e, arbitrary devices and normal-game reachability remain
separate gates. The checked host method resolver is an explicit port, not
universal method recovery. Stop this milestone here; no broad frontier
expansion, framework or model sweep is justified.

### Previous: scrolling, closed errors and original startup return

The latest batch addresses all three requested areas without claiming universal
recovery:

- **Scrolling delivered for the supported console path:**88/88 original/Pascal
  full0037 cases at row23/24, eleven bodies and capacities1/2/7/128. Every4000
  video byte, object/input byte, cursor/status and service byte/count sequence
  agrees. Bottom row is spaces/attribute07. Installed runtime
  `WriteConsoleCRLFByte` supports only mode3/page0 CR/LF.
- **Terminating error subset delivered:**010f and nonzero04f4 execute with empty
  descriptor/callback chains, closedD7b0 objects and owned vector/termination
  ports.28 direct/check cases compare58 global bytes,588 object/saved-vector
  bytes, all19 restored vector IDs/targets, diagnostic bytes and declared
  DS/SS/BP/SP/exit request. Actual DOS AH25/06/4c is observed/chained; host
  termination status is separately checked. SavedINT21 intentionally points
  at the observing fixture hook. Closed3711 sets sticky67, not success.
  Corrected0218's missing low-byte fall-through;01fe now restores its declared
  remainder result after the final output port. Real010f does not return.
- **Original startup provenance delivered:**unchanged entire MZ startup and
  its real00b0 RETF execute before a disclosed main-continuation collector.
  Captures8192 DS bytes and checks loader/return stack, PSP and exact default
  object/buffer/method bindings. Output handle1,DS79f0/bufferDS7a70 and both
  device37b3 slots are now observed, not just conditionally deduced.
  No Pascal startup body or normal unmodified game execution is accepted.

Sealed `files/text-scroll-final-20261104`,
`text-error-exit-final-20261104` and `text-startup-return-final-20261104`
replay without execution. All six earlier text archives also replay.
1190 connected tests pass,3 existing xfail; full target builds,40 warnings.
Bounded liveQwen3 arithmetic regression remains56/56 training+56/56 terminal
with one request; repeated known corpus, not new text recovery or weight gain.
Whole-review28/295 and cleanpanel2/3 are unchanged.

**Historical blocking question (resolved in the latest scoped batch):**can output3711 cleanup compose actual checked37b3
flush and37d3 close through a proven374d resolver, including flush failures?
Resolve/review that callee group before connecting0037's nonzero04f4 edge.
The installed0037 output object is openD7b2, so the closed-object010f result
does not discharge that edge or bind its native far-return pair. Keep the
explicit rejection outside the separately measured open-cleanup scope above.

Then establish actual descriptor/callback provenance and writable/nonaliasing
bounds; existing address/cleanup dispatch probes remain partial/synthetic,
not full010f acceptance. Pascal startup still depends on source contracts for
CPU classification, vector services, constructors/opening and their lifetimes.
Original-only startup observations must not be used to call the startup stub
recovered. Arbitrary devices/redirected378e, normal game reachability and native
ABI remain separate. No broad frontier expansion or new framework is justified
by these known-body results.

### Previous milestone: supported full text execution

Installed3899 buffered output,3930 CRLF, zero-only04f4 and the complete supported
249c0037 returning body. The caller now composes actual0013 attribute updates,
both0000 cursor calls, original control-byte state machine and B800 glyph/
attribute writes, followed by3930/3899/396c/37b3/397a and04f4. No partial
prefix replaces the remaining body. Existing signature remains row then column
bytes; host shortstring pointer explicitly resolves the fixture source.

Original whole0037..0158 and actual MZ fixups014e/0153 are authenticated.
Runtime leaves stay at original offsets; text routines occupy a separate
segment, with only the two actual relocated far-call segment operands fixed
to fixture runtimeCS. DS globals/CRLF, object79f0/internal buffer7a70,
input8200 and SS stack bounds are explicit, not normal startup assumptions.

Final original/installed-source observations:

| Panel | Cases | Qualification |
| --- | --- | --- |
| Buffered3899/file |75/75 | Includes invalidhandle6, sticky/mode errors, capacities1/2/7/128 and repeated fills |
| Buffered3899/injected |78/78 | Scripted shortwrite/CF/AX mechanisms, not actual DOS shortwrites |
| CRLF3930/file |27/27 | Optional slot absent/present, zero-count optional writes and actual error6 |
| CRLF3930/injected |28/28 | Scripted errors; optional invocation follows ZF, not sticky error |
| Full0037/file |44/44 | Complete body and return; actual DOS file output |
| Full0037/console |44/44 | Actual handle1, BIOS/BDAmode3 and console CRLF cursor effects |

Each compares4000video+256object/buffer+256input bytes, sticky/cursor and exact
attempted service byte/count sequence. Original DS/SS/BP/SP/ZF/guards are
independently checked; host native frame/register effects are not generalized.
Source segment alternates for the internal buffer, preserving physical origin.
File-only output would miss a key service effect: console CRLF moves cursor
to nextrow,column0 after the caller's final BIOS position. Console panel starts
with empty buffer and valid non-scrolling rows; host console adapter supports
only CR/LF, explicitly rejecting other bytes/scroll rather than guessing.

3899 continues copying after flush errors because saved remainingAX controls
the loop. Full buffers flush even for initialcount0.3930 may still invoke its
optional method after a flush error because3899 ends with AX0/ZFtrue.
Compiled source mutants reject wrong state transitions, final cursor, CRLF
count and premature error exit. Nil/alias/wrap/identity/mode/capacity/coordinate
and unsupported010f paths reject explicitly. Do not repair these original
policies into a redesigned writer.

Run/replay: `tools.liero_text_probe --entry text --service console`, or
`--entry writer|crlf --service file|injected`, with fresh private output.
Six sealed final archives are `files/text-{writer,writer-injected,crlf,
crlf-injected,full-file,full-console}-final-20261104`; no-execution replay passes.
Earlier initial files remain narrower method snapshots, not upgraded console/
exact-service-log evidence. No model selection or held-out evaluation occurred
in these human known-byte panels.

567 connected tests pass,3 existing xfail; full target builds,40warnings.
Ruff and new runner Pylance/syntax pass. Frozen liveQwen3 arithmetic regression
one request56/56training+56/56terminal and replay under
`files/text-full-model-regression-20261104`. Same assisted measured corpus,
not independent support, text-model generation or weight improvement.
Whole-review28/295, clean panel2/3 and training promotion unchanged.

Remaining blocker for an all-path text claim is the nonzero04f4 tail transfer
to010f and its cleanup/error services. Pascal explicitly RunError211 there;
the original harness traps unsupported010f instead of returning fabricated
success. Also unresolved: scrolling/invalid coordinates, generic BIOS/DOS
effects, redirected378e, native TP7 ABI and normal LIERO.EXE startup.
The next batch should resolve one applicable010f error/cleanup dependency
under its own bounds, not rerun this known panel or claim full-program parity.

### Earlier output dispatch milestone

The scoped396c/397a output branches now invoke checked37b3 through slots20/24.
Both14-byte original streams and absence of actual MZ relocations are checked.
PUSH ES/BX supplies the far argument; the leaf consumes it; dispatcher OR AX
sets ZF and stores DS6410 only on nonzero status. Success preserves an existing
sticky error. Neither original dispatcher restores BX: with the checked DOS
service premise, the leaf leaves BX=handle and DI=object offset.

One shared installed output resolver checks exact logical37b3, code/object/
source far-pointer bindings, count<=128 and required adapters. Object segment
is a separate binding from code/source segments. Input375e and the isolated
0400 synthetic optional resolver remain their prior, separately tested scopes.
Unknown/null methods, missing adapters and mismatched bindings explicitly abort.
The host driver maps original37b3 to the relocated fixture method offset only
when encoding observations, after checking unchanged method words; no host
address/native pointer-bit parity is claimed.

Each dispatcher passes8 actual DOS file,8 NUL,8 invalid-handle cases and32
separately labeled injected CF/AX mechanism cases. Same owned4096arena,
alternating buffer segment and count panel as the leaf;360 file bytes per
dispatcher, not independent new corpus support. Original stickyDS6410/ZF/
BX/DI/segments/stack/guards checked alongside host memory/status. A deliberately
broken Pascal sticky-error implementation and trace mutations are rejected.

Run `tools.liero_write_handler_probe --dispatch flush` or `--dispatch optional`;
use `--replay` on an existing output for no-execution integrity/comparison.
Private sealed archives: `files/output-dispatch-flush-20261104` and
`files/output-dispatch-optional-20261104`. Historical leaf-v2 replay still
passes.558 connected tests pass,3 existing xfail; input/optional compatibility
included. Full FPC target builds; unrelated prior runtime97 is not resolved.
Pylance runner diagnostics/syntax and Ruff pass.

Frozen liveQwen3 arithmetic regression: one request,56/56 training and56/56
terminal, replayed under `files/output-dispatch-model-regression-20261104`.
Known assisted method/corpus, no model-generated dispatch, changed weights,
source-ledger/training promotion or full routine/ABI/program acceptance.

Next bounded recovery:3899 buffered output under exact37b3 dispatch, including
partial/full buffers, repeated flush/progress and sticky/error paths. Establish
proven sourceDS, buffer/global/stack ownership and nonaliasing before copying;
then compose3930's DS6424 CRLF and optional slot24. Redirected378e and
010f/nonzero04f4 remain separate unresolved dependencies; full0037 stays blocked.
Scoped dependency facts now reach3899/3930 prompts without promoting callers.

### Earlier device-output leaf milestone

`FUN_24dd_37b3` is installed in the existing Pascal target as an explicit
resolved-object/buffer/DOS-service projection. All32 original bytes and absence
of actual MZ relocations are checked. The used word atobject+8 is cleared
before the single AH40 call, including count0 and error paths; successful
short writes return0 regardless of returned count. Failure preserves the
service error without restoring used. This is not378e's short-write101 policy.

The original-byte COM probe and actual installed include agree on8 real file,
8 NUL and8 invalid-handle cases.32 additional injected CF/AX cases test the
mechanism only. Counts0,1,2,7,31,64,127,128; alternate serviceDS=CS/CS+100
with equivalent physical source. Full4096arena, service inputs/reset timing,
AX status and360 emitted file bytes checked; original DS/ES/SS/SP/BP/guards
checked separately, not as host/native ABI parity.

Run/replay: `tools.liero_write_handler_probe`; final private archive
`files/text-write-leaf-v2-20261104` freezes methods, source, corpora and images.
Replay consumes immutable bytes without DOS, compiler or assembler execution.
Earlier same-segment `text-write-leaf-20261104` remains historical. The initial
mutation test wrongly expected a failed row when fixture identity changed;
it now requires the existing explicit binding rejection instead.

551 connected tests pass,3 existing xfail; Ruff and new-runner Pylance clean.
Full Pascal target builds; unrelated baseline runtime97 remains unresolved.
Frozen liveQwen3 arithmetic regression: one request,56/56 training and56/56
terminal, replayed under `files/text-write-model-regression-20261104`.
Same assisted known corpus, not independent recovery, weight improvement or
model generation of37b3. No source-ledger/training promotion or census increase.

Next bounded recovery is396c/397a output dispatch under the proven device
slot identity37b3. Keep input375e support intact; do not silently reuse the
input-only396c projection for output. Compose3899/3930 only after dispatch
contracts and original comparisons pass. Redirected378e,010f/nonzero04f4,
full0037/native ABI/normal reachability remain unresolved.

### Architecture request: deepen one archive boundary, then resume recovery

The [completion plan](PROJECT_COMPLETION_PLAN.md) defines the selected shared
evidence-archive boundary, ownership map and concrete delivery gates. Refactor
duplicated integrity handling, not the original per-routine Pascal mapping or
target-specific semantic checks. Preserve historical archive formats, exact
original/host evidence and no-execution replay. Mutable run restoration stays
separate from immutable evidence consumption.

After this bounded architecture implementation and live regression, recovery
resumed with37b3's scoped DOS-write contract above. Do not start another framework, provider
rewrite or graph rebuild. Native recovery, clean panel acceptance and continual
weight learning remain independent measured gates.

Implemented: shared `seal_archive/read_archive` with immutable mapping reads,
caller/source/calibration integrity migration and shared-method freezes preserving
historical sets.49 boundary tests;548 connected passes,3existingxfail. Historical
arithmetic/cursor/packed caller/source-success/source-failure/export replayed;
full target builds and baseline runtime97 remains. Frozen liveQwen3 one request,
56/56training+56/56terminal; no source/gold/weight promotion. Export formats and
separate review/predecessor checks remain unchanged. Private evidence:
`files/architecture-final-model-regression-20261104`, `architecture-build-20261104`
and `architecture-historical-*-20261104.log`.
Final Mapping.get type-contract correction preserves runtime behavior;227direct
tests and historical replays rerun, final live56+56 and corePylance clean.
The preceding architecture-model-regression archive remains historical.

### Earlier cursor and conditional output-linkage milestone

`FUN_249c_0000` now exposes `(columnWord,rowWord: Word)` in source and forward.
Original19bytes and actual0037:0077..0083 authenticate column-first push,
row-last push, low-byte DH/DL, page0 AH02 BIOS call and RETF4. Logical runtime
BIOSCursorColumn/Row plus declaredSP are modeled; BIOS/BDA memory and external
register/flag/device effects are not. Original DOSBox AH03 query and BDA40:50
position agree16/16 valid coordinates with differing upper argument bytes.
BDA40:49/4a confirms textmode3/80columns for every case; original returnSP,
BP, guards and4096arena outside8observation bytes independently checked.
Installed logical position/SP agrees16/16;65536hostword/high-byte/SP-wrap
checks pass. These are separate original-service and host-projection evidence,
not whole BIOS/native ABI parity, whole0037 or normal reachability.

Run/replay with `tools.liero_nibble_caller --cursor`; archive
`files/text-cursor-projection-20261104` freezes inputs, original harness,
source/runtime snapshots and traces. Earlier original-only16case archive
`files/text-cursor-observation-20261104` remains historical. Full target and
runtime tests compile; runtime retains pre-existing3f86 Halt97 before new tests.
499connected pytest passes,3xfail; liveQwen3 arithmetic regression one request,
56/56training+56/56terminal under previous assisted method, no weights/blind
recovery credit. Archive `files/text-cursor-model-regression-20261104`.

Published byte-bound conditional/dependency contracts for04f4,3899,3930:
04f4zero stickyerror returns, nonzero tailJMP010f remains unknown;
3899modeD7B2 writes into output buffer, not input refill;3930 writes2bytes
fromprovenDS6424 and may call optional397a. Missing396c/397a/010f scopes stay
explicit unresolved callees, not fake checked callee contracts. Their source
stubs and full0037 are deliberately not promoted or replaced with partial
success fallbacks.

The subsequent bounded provenance trace established conditional target linkage.
Startup MOVDS uses actual relocated1971 => logical2971. Helpers492c/00b1
preserveDS statically; DOS segment-preservation remains a service premise.
Startup009c passes DS79f0 and CS0263 empty shortstring to3639, then calls36bc:
bufferDS7a70, capacity128, openmethodCS420c. ImmutableDS6424 is CRLF0d0a.
420c skips fileopen on emptyname, selects outputhandle1, queries DOS4400:
deviceinfoDLbit80 sets slot20and24 toCS37b3; nondevice sets slot20CS378e and
zeros slot24. Eleven original byte streams and every actual MZ relocation are
checked by the focused tests and published under3899's output_linkage.
This is static conditional linkage, not observed normal-program DOS outcomes.
These also authenticate the secondcursor CALL0143 (column+length thenrow,
both lowbytes used), actualDS79f0 push/farCALL3930, andnextfarCALL04f4 at0150.
No whole late-caller execution or out-of-bounds BIOS cursor behavior inferred.

Both output entries use DOS21/AH40, resetused+8 viaXCHG before service,
restoreDS/RETF4;378e maps successful shortwrite to101,37b3 ignoresreturnedcount.
The subsequent37b3 milestone above validates the selected leaf; next396c/
397a dispatch and3899/3930, before whole0037. Also test redirected378e's
different shortwrite behavior when widening that scope. Current396c supports
only375e inputread; reusing it as outputflush would be wrong. Keep sourceDS,
ownership/nonaliasing, callback/error/progress and010f obligations.
Final same-method live regression after publishing all caller/linkage facts uses oneQwen3
request56/56training+56/56terminal, replayed under
files/text-final-model-regression-20261104; preceding cursor/output regression
archives retained. Repeated measuredseeds are not new
independent support, blind recovery or weight improvement.

### Installed arithmetic and actual caller prefix: integrated milestone

The next-step request now replaces0013's no-op skeleton with the complete
SS-relative arithmetic body in `targets/liero/src/FUN_249c_0013.inc`.
Existing one-word Integer declaration/forward preserved, argument bits masked;
no fake extra hostPointer argument. Reuses ReadStackByte and existing20-bit
RealModeMemory, with16-bit offset wrap before segment resolution. One-byte write,
AX/DX/DI/CF/ZF/SP effects and preserved mirrors reviewed. Explicit nonaliasing
active return/argument/saved-BP/code premises; native type/ABI still unknown.
Original assembly retained, whole-source ledger/training not promoted.

New bounded `tools.liero_nibble_caller` executes actual249c:0037..0060 and
near0013 bytes: ENTER10a,ES=SS, far-source shortstring copy, restored DS, cells
7/0, PUSH BP nearcall. Installed Pascal is invoked through the same byte-bound
frame. Original/host all-state arena/stack/capture/register comparison
256/256training+256/256terminal (all shortstring lengths); exhaustive host65536
byte pairs and6 segment/offset-wrap boundaries pass. These are scoped complete
body/runtime checks, not whole caller/native program acceptance.
Instrumented exit appendedLEAVE/RETF8 at0060; no unresolved remainder executed.

Two training failures preserved: omitted PUSHF capture overwrite at847e, then
255/256 pass with asynchronous interrupt stack scratch changing owned arena.
No terminal evaluated on those methods. Final sequential fixture explicitly
disables interrupts through capture and reenables before DOS, accounts0002 at
847e, passes both corpora. Do not claim real interrupt safety or treat capture
memory/SP as native Pascal ABI. Prefix call/segment facts use original bytes,
not the incorrect exported MOV directions.

Full Liero FPC-Mtp mixed-source target compiles. Existing runtime executable
fails at unrelated3f86 Halt97 before the new arithmetic assertion; exact baseline
with only the new include/test removed also returns97. No unrelated fix attempted.
498connected tests pass,3xfail. Live Qwen3 regression after integration:
one request,56/56training+56/56terminal in the earlier hostPointer projection;
no new recovery/weight credit. Source snapshots/known-behavior attribution frozen.
Source review `files/integrated-nibble-source-review-20261103.json`,
caller archive `files/integrated-nibble-caller-v3-20261103`,
build/baseline evidence `files/integrated-nibble-build-20261103`.

Next blocker for an entire text/attribute subsystem: establish existing0037
callees0000,3930,04f4 contracts first; defer full0037 until those are resolved.
Other0013 call sites0107/011e, video/global/service behavior, native type and
reachability remain obligations. Do not replace full0037 with a prefix-shaped
success or count installed0013 as new blind model source. Prototype clean2/3
remains; cross-project learning/fullLiero not completed by this milestone.

### Narrow prototype delivered; clean three-pass acceptance remains unmet

The latest request implemented the four-step supported workflow, not the full
six-stage roadmap. Existing source runner now has checked arithmetic alternatives,
deterministic typed lowering, a safe `--prototype` preset, explicit reviewable
export and export replay. No second framework, target source installation,
ledger/gold promotion or weight update.

New model-chosen actions:249c:0013 byte arithmetic and24dd:455e signed32-bit
register normalization. Each first live Qwen3 request passes byte/training checks;
mechanical Pascal passes56/56 full-state training and56/56 terminal once.
Original initializer40d6/packed caller1000:92d5..92f2/copier4141 executes with
actual MZ relocations92df/92eb. RETF2 leaves the source SS:[BP-50] pointer4bytes;
destination SS:[BP-30], packed32. Original/host composition12/12 training and12/12
terminal, wrong incoming-SI binding rejected. Native source type identity
(Longint versus far Pointer) remains unknown, even though stack widths agree.
The entire caller/prologue/reachability is not accepted.

Three distinct earlier reviewed scoped candidates now exist across memory copy
and two arithmetic behaviors. Reviews explicitly identify assistant review,
human facts/interface/checker/renderer assistance and pending user/native gates.
Exports bind exact candidate hashes and preserve original/host records, budgets,
model identity, interpretation alternatives, prior knowledge, reviews and residue.
Export/replay never generates source or retries terminal and excludes full BYOD
executable/compiled binaries. No installed source/ledger/training labels change.

Clean frozen panel results are **2/3**, not3/3: fresh copier interpretations
repeat nonzero destination starts (7/56,7/56,17/56); no source/terminal for it.
Arithmetic and normalization each pass56/56 training and56/56 terminal with
one model request. Total four generation requests. Earlier copier pass cannot
substitute for this failed clean trial; already measured seeds are reproducibility,
not independent unseen evidence. Stop widening the panel; clean three-success/
two-family gate and user review signoff remain open.
Before that panel, the first preset integration attempt accidentally inherited
the legacy Qwen2.5 default: six HTTP requests rejected unsupported thinking,
no generation/terminal. Fixed only preset default to Qwen3, preserved failures.
Another earlier455e freeze attempt stopped on unsupported near-return metadata
before inference; preserved and fixed the near projection, no held-out feedback.

Evidence under session `files/`: `prototype-arithmetic-structured-20261103`,
`prototype-normalization-v2-20261103`, `prototype-packed-caller-20261103`,
`prototype-clean-v2-{packed,arithmetic,normalization}-20261103`,
`prototype-export-{packed,arithmetic,normalization}-20261103`.
Current whole source-review count stays28/295. Broad weights/second-projectMVP/
full-Liero roadmap stages remain blocked, not completed by this prototype.
Validation:494connected pytest passes,3expected failures; four touched Python
files Ruff check/format clean, source syntax clean, caller type diagnostics empty.
New lowering optional-state diagnostic fixed; unrelated pre-existing source-runner
save/list and proposal diagnostics remain. Three reviewed exports and clean copier
failure export replay successfully; real existing-output preset resumes with
no model requests/terminal reexecution. Controls/tests/replay are not new model
performance measurements.

### Scoped packed-copy pass, different-behavior transfer fails

Runtime inspection found installed Qwen3 thinking capability but no separate
reasoning trace in archived structured requests. Added opt-in `--thinking`,
transmitted as Ollama `think:true`,8192token cap, unchanged old defaults.
v14 freezes the runtime setting and supplied original-byte bindings; two Qwen3
interpretation requests:7/56,7/56,4/56 then56/56,12/56,10/56. First fully
checked hypothesis mechanically lowers into Pascal, passes56/56 full-state
training and56/56 terminal once. Exact source reviewed as owned scoped
composition, NOT whole routine/native ABI, blind discovery or model-written
Pascal. This is actual hybrid progress, not a supplied-control pass.
No separate thinking field was returned: do not claim reasoning activation
caused the gain or that weights improved. Model options and token budget changed
together; replayed training support is not independent new evidence.

Accepted source hash28cc36b11fb4b3bd067e0637f39097bb4415b8f0ec4bfb7b97b76c700916cd43.
Evidence session `files/frontier-packed-thinking-v14-20261103/source-review.json`.
Actual caller segment/argument provenance, native param3 type, reachability,
arbitrary alias/wrap remain obligations. Installed skeleton/ledger/training
untouched;28/295 whole current source-review count unchanged.

Prepared a different-behavior implementation-unresolved leaf249c:0013 using
the existing source harness, not another framework. Original36bytes near-call
SS projection loads cells(arg-260)/(arg-261), shifts the latter by4, adds,
writes low result byte atarg-259. Owned host pointer maps these three cells;
interface is assistance, not original ABI recovery. Original56/56 training
checks full arena/register/flags/nearRET2 and BP restoration. Supplied correct
control passes; shift8 mutant fails. Frozen Qwen3 direct-source transfer with
think:true/two requests emits inline assembly/services, rejected before
compilation. No terminal evaluated, no stripping/repair by us.
Archive `files/frontier-nibble-transfer-thinking-20261103/`.

Transfer batch0/1 accepted yield stops expansion. These two scoped behaviors
are not a diverse-panel benchmark under equal methods and cannot establish
generalization. The first stage has a scoped reviewed pass; transfer exit remains
unmet, and no new caller/source-label/weight/MVP/full reconstruction claims follow.
473connected tests,3xfail; Ruff/Pylance syntax, historical packed and current
near arithmetic archive replay pass. Stop this recovery batch; later roadmap
stages stay blocked by transfer/source-label/caller evidence, not silently done.

### Full delivery roadmap execution: blocked, not completed

Final bounded format intervention v13 added opt-in `--supplied-bindings`:
human-derived original instruction fact strings are frozen as JSON-schema
constants. All six behavioral fields retain their competing alternatives;
the byte and original-memory checks are unchanged. Citations are supplied
assistance, not claimed model discovery; wrong actions still fail.
Qwen3 used2 requests and returned binding-complete hypotheses with training
memory7/56,7/56,17/56; repair repeated those wrong alternatives. Destination
start remained high/low packed byte instead of zero. Thus this new trial has
actual semantic conflicts, not the prior citation-only blocker. No hypothesis
selected, Pascal/terminal execution or promotions. Preserve both findings:
prior v11 actions were correct under scope; fresh v13 actions were not.
Archive `files/frontier-packed-supplied-bindings-v13-20261103/`.
No further same-slice strategy changes or requests in this batch.

Implemented4141 competing memory interpretations in the existing source runner,
original-training checker, typed renderer and immutable evidence-only completion.
Six action fields cover packed source/destination starts, count, step, ordering,
zero count. Exact32 original bytes plus original memory independently constrain
acceptance; all action/citation mutants and a positive orchestration control pass
the expected tests. Controlled positive path compiles, selects on training,
evaluates terminal once and counts only the interpretation request; it is a
supplied-hypothesis mechanism test, not another live recovery.

Frozen v11 Qwen3:14b hypotheses initially match4/56,7/56,5/56 memory records;
repair matches56/56,12/56,56/56. The first56/56 alternative has all six actions
correct but omits explicit4152/4154/4156 and4141 citations. One v12 completion
keeps those actions immutable and repeats incomplete evidence: no acceptance.
A single installed capacity escalation Qwen2.5-Coder14B uses the same schema/
training/budget:4/56,7/56,7/56 then56/56,10/56,17/56; one evidence completion
also repeats incomplete citations. Both methods use2+1 requests, zero model
Pascal requests, zero selected/executed candidates/terminal/recoveries.
Do not attribute the citation-only rejection to wrong memory semantics.
Replayed56training records are not independent new support. No source/examples/
weights changed;28/295 reviewed count remains. Stop expansion at0/1 yield.

| Roadmap stage | Actual state | Blocking acceptance prerequisite |
| --- | --- | --- |
| Interpretation-first recovery | Mechanism implemented and live-measured; exit unmet | Complete instruction bindings under frozen policy, then compiled/full-state scoped review |
| Diverse unresolved PoC panel | Not run | First strategy fails its declared gate; do not widen below yield floor |
| Real caller/dependency recovery | Existing earlier scopes retained; no new composition | New accepted candidate and applicable caller premises |
| Cross-project weight improvement | Not trained/promoted | Readiness0/64 eligible Pascal pairs,0/2 projects; no reviewed training labels or disjoint behavioral gain |
| Repeatable second-project MVP | Not delivered | Demonstrated recovery method and safe source/ABI oracles on a second project |
| Whole Liero reconstruction | Not delivered | Remaining callee/service/shared-state/nativeABI/normal-program obligations |

These blockers are explicit, not completed stages or tasks silently dropped.
Existing second project metadata detects Stickman as Pascal, but metadata and
DAT parity do not supply a safe routine-source oracle. Do not claim generalization,
train on scoped projection labels or package a successful-looking stub workflow.
Next decision concerns model-authored citation completeness versus independently
derived instruction bindings; any new observation policy must be frozen and
disclosed separately, with older failures preserved, not silently relabeled.

Session archives `files/frontier-packed-interpretation-v11-20261103/`,
`frontier-packed-binding-v12-20261103/`,
`frontier-packed-coder14-v11-20261103/`,
`frontier-packed-coder14-binding-v12-20261103/`.
471connected tests,3xfail, Ruff/Pylance syntax and historical evidence replay
pass. This is partial roadmap execution with concrete blockers, not delivery of
the full plan. No more same-strategy requests or frontier expansion in this run.

### Deterministic ABI partition implemented and measured (v10)

Extended existing `--residual` support to single4141. Human wrapper supplies
byte-proven declared ABI effects; model emits only MemoryBody(argument,source,
destination), optional local declarations and memory logic. No supplied copy
body, no stripping unit wrappers, no full-model source credit. Owned original
pointer-offset/entryDS assumptions remain scoped; native caller ABI is not proven.
4141 rejects48e1-only interpretation/binding/lowering/local adapter modes.

Qwen3:14b, two requests,4096token limit, same training replay and unchanged
complete-state gates: first compiles unsuccessfully at inline `for i: LongInt`
(unsupported Pascal syntax); repair repeats identical hash and is deduplicated.
Static review also finds invented fixed bounds0..10 and skip10 instead of
packed argument-derived behavior. Wrapper cannot repair incorrect model logic.
Zero executed candidates/terminal/accepted recovery, yield0/1; stop expansion.
No source/example/weight promotion or behavioral recall estimate.

Supplied correct residual control passes full-state training; wrong-skip mutant
fails.461connected tests,3xfail; Ruff clean, frozen historical replay passes.
Evidence session `files/frontier-packed-copy-residual-v10-20261103/`.
This implements/tests the first roadmap mechanism but does NOT meet its recovery
exit criterion. Transfer panel, fine-tuning efficacy, MVP and whole Liero remain
blocked on faithful model memory synthesis. Next capacity/strategy escalation
must target argument-derived Pascal logic, not another infrastructure milestone.

### Typed-memory improvement measured against the same model baseline

Added the live-model-after-improvement rule to [agents.md](../agents.md):
one bounded trial per coherent milestone, preserved baseline/assistance/budgets,
exact outcomes including failures; no replay/control substituted for generation.

The previous4141 first request stopped at2048tokens (`done_reason=length`).
New opt-in `--typed-memory-guidance` gives4096tokens and explicit PByte/local
indexing, signed loop bounds, packed-byte extraction and separation of numeric
register mirrors from memory data. No target body supplied, no gate weakened.
Legacy requests/default panels retain2048tokens. Request payload and frozen
prompt/budget tests cover the actual interface.

Same Qwen3:14b digest, same frozen56training/56terminal input hashes; original
training authenticated/replayed, not independent new support. Two livev9
requests both stopped normally (260/249tokens) and produced valid JSON with
typed copy loops, but emitted forbidden `unit/interface/implementation`
wrappers and omitted all required register/flag outputs. Gate correctly blocks
both before compilation; raw responses retained, not stripped/repaired by us.
Static presence of a loop is not execution agreement or weight improvement.
No selection/terminal/recovery/examples/weights; yield remains0/1 and expansion
stops. Probability, sensitivity and evaluated-case recall remain null.

Evidence session `files/frontier-packed-copy-typed-v9-20261103/`, measured
comparison/negative review and frozen methods; baseline failure remains intact.
459connected tests,3xfail, Ruff/Pylance syntax pass. Signature review found a
kwargs expansion made ambiguous by the added token parameter; explicit
`schema=schema` preserves behavior and fixes that new diagnostic. Existing
unrelated Pylance diagnostics remain. Historical replay validates the pre-cleanup
method snapshot. Next unresolved capability is producing a complete routine
include with memory plus ABI outputs, not another unbounded request or sweep.

### Whole-census triage and first unresolved-leaf trial completed

Original-byte/actual-relocation triage now covers all295 inventory entries,
including non-file-backed pseudo-entries as explicit residue, not fabricated
instructions. Final v3 counts:28 current reviewed-source scopes,46 manual
bodies needing review,130 callee-contract blockers,82 control/external
blockers,9 implementation-unresolved leaves needing oracle preparation.
FWAIT/FPU effects block3117; scoped review/compilation does not make callers
executable. Mutually recursive entries stay dependency groups. Every record
remains execution-ineligible until a specific owned oracle is frozen.
Known48e1 remains in the inventory but must not count as new model recovery.

Selected smallest eligible leaf4141: original32bytes encode packed high-byte
source skip, low-byte count, always-forward REP copy. Human supplied exact
typed host signature and register obligations; installed skeleton untouched.
Original training56/56 confirms the scoped fixture. One Qwen3:14b request
emitted malformed JSON; one repair was representation-rejected. Static review
also finds no memory-copy body, pointer-content/segment confusion and omitted
CF/ZF. Two requests, no compiled/evaluated model candidate, no terminal
evaluation, no source/ledger/training/weight promotion. 0/1 yield stops
expansion under the existing25percent floor; do not run the other leaves with
the same failed source strategy. Next distinct question is faithful typed
memory synthesis, not broader calibration or a model sweep. No correctness
probability/recall is inferred for unevaluated proposals.

Evidence: session `files/liero-frontier-v3-20261103/` and
`files/frontier-packed-copy-4141-20261103/`, with frozen methods, original
bytes, raw proposals and negative review. v2 census/earlier pseudo-entry
failure remain historical evidence.457 connected tests,3xfail, Ruff and
Pylance syntax pass; frozen trial historical replay and census replay pass.
Post-freeze tests added seven behavioral mutants; ordinary replay correctly
rejects changed test identity, historical mode authenticates frozen snapshots.
This closes the authorized census/one-leaf batch, not whole295 recovery.

### Deferred dependency frontier: allocator recovery, not individual startup services

Resolved05eb prologue/0530 stack-check **success-path** premises in the existing
caller probe. Actual bytes and MZ relocation prove request6 and minimum from
entryDS:[640e]; success iff request+512 has no carry, is below check-entrySP
and remainingSP >= minimum. Failure setsAX202 and jumps010f, still unresolved.
Original caller tail095d confirms LEAVE/nearRET2. First far-entry prologue probe
failed0/12 because BP+4 read far returnCS, not argument; preserve that harness
failure. Corrected near bridge enters original05eb with actual near frame,
callee checkSPefe6, remainingede0, copySPefd6. Minimum0/e6/ede0 all pass.
12/12 training and12/12 terminal original/full-host composition; no model,
weights or whole-routine source promotion. Scoped success composition reviewed
in session `files/move-caller-near-prologue-20261103/`; old failed archive
`move-caller-prologue-20261103/` remains. Do not re-calibrate copy/stack success.
Next unresolved callee group is failure dispatch010f or caller remainder's
direct callees; establish contracts before promoting whole0530/05eb. Normal
entry bounds/minimum initialization and reachability remain explicit obligations.

Completed the next actual-caller gap for1000:0629: original bytes and actual
MZ relocation establish sourceDS:(66d8+3*argument), destinationDS:(5826+
3*lookup[68+argument]), count3. New bounded caller probe reuses the existing
source-trial harness/runtime/helpers; original caller/callee code runs with
actual relocated far CALL. EntrySI1111/DI2222 and actual pre-calleeSI2*lookup
show the previous source-offset mirror assumption is invalid in a real slice.
Caller-specific composition derives offsets from arguments instead.
12/12 full-state training and12/12 terminal pass, one candidate, no inference.
Scoped composition reviewed/accepted under explicit owned frame/DS/stack bounds;
not installed as a whole routine or promoted to training. Evidence in session
`files/move-caller-0629-20261103/`. Whole05eb remains deferred: preceding
stack-check/prologue contract and normal reachability are unresolved. Reuse this
contract, not another copy-loop calibration. Next dependency question is the
original05f1 stack-check callee and post-prologue stack/frame premises.
Fine-tuning stays a separate experiment: relevant reviewed supervision and
frozen disjoint transfer/retention precede any new weight job; known slices
cannot count as unseen recovery.

Typed mechanical48e1 lowering now resolves the code-generation blocker for
the owned fixture:56/56 complete-state training and56/56 terminal cases pass
with one candidate and zero model requests. The checked interpretation came
from Qwen3; Pascal emitter and ABI wrapper are human-authored. Review preserves
the exact source in session `files/move-typed-lowering-v8-20261103/`, with
explicit caller/segment/native-ABI obligations. No target source installed,
ledger attestation or training promotion;28/295 source-reviewed count unchanged.
This is a useful hybrid scoped pass, not improved model weights or full recovery.
Stop widening this method batch. Next recovery question is actual caller
far-pointer origins and whether fixture-only entrySI/DI/DS assumptions can be
removed from the composed contract. Do not repeat the now-solved typed-loop
mechanism. Fine-tuning remains plausible for Pascal lowering, but the earlier
byte-transform adapter lacks matching supervision: review directional-copy
examples, freeze disjoint transfer/retention first, and do not treat this known
slice as a blind held-out recovery.

Latest bounded continuation completed the prior48e1 hypothesis's citations
without changing its eight memory actions. New `--binding-from` mode
authenticates the old archive, makes one evidence-only request and preserves
the old failure. Qwen3 supplied the required explicit addresses; unchanged
checker passes and prior training memory remains56/56. Two ensuing Pascal
requests both fail FPC: dereferencing an untyped Pointer at `source^ :=
destination^`. Static review additionally finds pre-copy decrements and wrong
source origins/assignment direction. No candidate executes, no terminal
evaluation, installation, training promotion or weights. The blocker has moved
from citation completeness to faithful Pascal lowering of a checked
interpretation. Stop this batch; do not count a hypothesis pass as routine
recovery or retry the same source prompt. Next distinct strategy should constrain
typed memory operations/ordering rather than perform another model sweep or
weight job without relevant accepted supervision. Evidence and negative review:
session `files/move-binding-completion-v7-20261103/`;420 connected tests,3xfail.

Interpretation-first48e1 milestone now implemented and live-tested in the
existing runner. Qwen3:14b supplied three hypotheses per request, two frozen
requests total. First request memory matches16/56,44/56,16/56; repaired
request56/56,16/56,32/56. The56/56 hypothesis has all enumerated memory actions
right, but cites only48f2 and the range48f6-48fb, omitting required48f4/48fc
bindings. Frozen gate rejects it; no Pascal request, execution, terminal
evaluation, source acceptance or weight change. Evidence retained in session
`files/move-interpretation-first-20261103/`. This is not another pure model
semantic failure: address-binding completeness is now the concrete blocker.
Do not repeat this trial or retroactively relax its gate. A subsequent bounded
batch can separate citation completion from action discovery; keep56/56 scoped
training memory agreement distinct from full ABI and correctness probability.

Latest continuation fixed a concrete residual-prompt producer bug: old prompts
simultaneously requested full includes/register effects and body-only output;
local models were asked for JSON despite raw-body synthetic supervision.
Standalone backend-specific contract and correct byte-derived JNC48fd now
regression-tested. One immediate7Bbasev6trial still dereferences numericSI/DI;
repair also shifts pointers before copy (off-by-one). Two requests,0executed
candidates/terminal/recovery; no new original runs or weights.405 connected
passes,3expected failures; all11histories+calibration replay. Negative review
and hashes in reconstruction. Producer bug resolved, model semantics remain
blocked; stop this batch, no additional calibration or prompt-only retry.

Latest approved milestone executed, not only planned: static48e1 ABI wrapper
plus model memory residual; immediate Qwen3 trial still rejected. Then one
actual7B NF4 QLoRA job on32 compiler-backed synthetic pairs (24train/8ORdev)
completed on12GBVRAM,3epochs, no training OOM. Development loss0.8936->0.0389.
Base/adapter48e1 both yield no admissible executable body; no source recovery.
Synthetic OR development: base0/8 admissible, adapter8/8 executable and7/8
full-byte matches,1920/2048 agreement. Development used for checkpoint selection,
not untouched transfer. No suitable untouched routine in current trial panel;
do not invent a holdout or claim Liero generalization.
Fixed local-weight finalization and double-model cache OOM without regenerating
completed proposals; all failures retained. Per-proposal required-case recall
is reported where actually measured; correctness probability remains unknown.
No automatic adapter activation, target source/ledger or gold corpus change.
Full evidence and scope in reconstruction. Stop this bounded experiment;
next work must address directional-memory inference/valid body output, not
another calibration, broad model comparison or training-loss-only milestone.

User-authorized comparison of DeepSeek-Coder-V2 16B, Qwen3 14B and Phi-4 14B
on the same48e1 prompt/training traces is complete: two requests each, zero
executable candidates or terminal evaluations. DeepSeek truncates repetitive
output then copies obligation JSON; Qwen3 emits unit/assembler; Phi-4 emits
invalid Pascal then duplicates. Review also finds semantic errors, so format
repair alone would not establish recovery. All three freezes replay; no new
original execution, source/corpus/weights change. Full results in reconstruction.
Do not extend this comparison or restart calibration. Fine-tuning was assessed,
not executed:0 marked-verified Pascal pairs,81 unverified C pairs; existing
64-pair/two-project readiness threshold is policy, not a universal minimum.
An adapter experiment needs scoped lawful/revalidated examples, compatible
training weights and an untouched behavioral test, not training on failures
or claiming token-loss improvement is recovery gain.

Latest bounded continuation reused manual acceptance rather than re-solving it:
28 current source bodies,10 modeled-behavior passes,18 explicit limits;
24dd:3f86 has a separate stale review. Reuse applicable checked contracts,
not universal native-ABI claims; none of this is automated unseen recovery.
The first genuinely unimplemented include in this source-trial method is
callee-free48e1. Added exact declaration gate, whole-byte-bound output/return
obligations, named training state feedback and single-routine selection.
One frozen assessment:56/56 original training observations pass fixture contract;
two model requests, one distinct invalid numeric-address body, duplicate repair,
0/1 recovered and no terminal evaluation. Review also finds wrong backward-copy
behavior, finalDF and flags. No source/ledger/corpus/weights changed;377 connected
tests pass, three expected failures. Full evidence/identities in reconstruction.

Expansion remains stopped below25%. Next reopening condition: independently
check a separation/composition of mechanically derived ABI effects and the
memory behavior left for inference, not another prompt-only retry, hand-fixed
model proposal or repeat validation of all old manual pieces. Preserve supplied
controls/sketches as disclosed assistance, never unknown-inference evidence.
Priorities remain actual unresolved source recovery before MVP or weight work.
The following paragraphs retain earlier methods and their failures.

Latest continuation completed the known-source representation gate: two
developer-supplied body/adapter tasks pass all65536 scalar inputs each under
frozen dirty-memory/register patterns, plus complete straight-line review.
Not Liero binary evidence or unseen recovery. `--calibrate` and bound
`--calibration-from` now reuse the existing source-trial runner.
One reviewed-example-assisted v3 ran on the same panel using v1 training
traces: copy memory56/56 but complete state0/56 (CX/SI/DI/SP missing/wrong);
repair duplicates. Initializer invents wrong signature/algorithm, fails.
Four requests, no terminal evaluation, no new original run or accepted source.
0/2 yield stops expansion again. The opening representation calibration is
necessary but insufficient for full signature/clobber/RETF reconstruction.
Persisted calibration/v3 freezes and reviews, replay commands/hashes in target
reconstruction.189 connected passes, two expected failures in unchanged
unreviewed source; source acceptance remains28/295, weights/corpus unchanged.
Do not retry unchanged or hand-fix model bodies and credit recovery. Further
generation needs enforceable exact signature and full byte-backed output/
return obligations, not more pointer-only prompt advice or a larger panel.

Latest whole-source batch: `tools/liero_source_trial.py` runs exact-byte,
callee-free40d6/3d68 proposals against actual runtime and complete owned arena/
register observations. Both have disclosed pre-existing unreviewed bodies;
those bodies/decompiler are withheld from prompts, not an unseen benchmark.
Frozen v1 and one host-pointer-constrained v2 both yield0/2 eligible routines.
Eight requests, four distinct parsed bodies, four duplicate repairs. Original
training112 calls pass; v2 reuses these traces. No training candidate passes,
no terminal evaluation, no installed source/attestation/corpus/weight change.
The25% floor stops expansion. Preserve both freezes/failures; no third model
strategy was evaluated. Exact identities and replay commands in reconstruction.

Next reopening condition is a demonstrated parameter/ABI representation
calibration on disclosed known-source tasks, not another unchanged prompt retry,
larger fixture panel, device investigation or model sweep. Model proposals still
dereference numeric DOS registers as host pointers despite explicit constraints.
Source acceptance remains28/295.186 connected tests pass, two expected failures
retain missing register effects in the unreviewed old includes; proxy35 warnings.
Weight readiness remains0 marked-verified Pascal pairs; existing training
behavior is unchanged. Do not train on rejected proposals or scoped controls.

Source milestone: `FUN_24dd_04ed` complete seven-byte pending-error exchange
reviewed under existing logical DS6410/register model. Actual target include
now also models AX/CF/ZF, which were stale before the focused repro. Full
static review establishes no hidden calls/paths; ZFalways1 despite nonzero
return. All65536 old words and immediate repeated calls match original
(131072 calls);32 global bytes plus declared flags/registers/stack checked.
No native atomicity, arbitrary aliasing/callerDS or full ABI claim; ledger's
native binary status remains blocked. No corpus/weight promotion.
Exact hashes/limits and session evidence are in target reconstruction.
Audit now28/295 source,4 partial,35 host,0 full-native,1 stale.618 connected
tests pass,11 excluded; the new exhaustive original test passed separately.
All six older freezes replay; target proxy35 existing warnings. No training
corpus or adapter activation changed.

Next source work should retain this distinction: close one actual source body,
not another projection; do not unlock202c:0843 or sound/error-handler callers
until their own callee and data/DS contracts are established. Weight-readiness
requirements below remain unchanged.

Latest closure milestone: exact sound initialization prefix/caller establishes
DS65d2 -> first argument -> DS67d0/2/4/6 = base+6/10/12/14 modulo65536.
Actual caller far relocation checked. Base value/DS/device/reset success and
installation lifetime stay unknown; no new probe or sound configuration change.
Existing graph17 nodes/38 facts/19 edges has no conflicts.

The existing **actual target source**04dc test passes all65536 AX inputs against
original instructions. This is stronger source-linked corroboration for an
already reviewed routine, not another recovered function or full native ABI.
605 connected tests pass,10 excluded; six frozen scopes replay. See target
reconstruction for exact source/freeze/output identities and session evidence.

#### Finish routines and prepare genuine weight improvement

- Stop expanding fixture-only milestones for their own sake. Complete a
  routine by closing its bytes, signature/ABI, all paths, memory and callee/
  external-effect contracts, then validate **actual installed source/helpers**
  and bind review evidence. Unknown device/nonreturn paths must remain unknown.
- Current sound chain's exact blocker is configured base/entryDS plus real
  read/write/busy/reset protocol. Then resolve BIOS15 wait/DOS21 vector effects,
  before stop/finalizer/callback composition. If blocked, prefer a supported
  pure callee-free source milestone rather than a peripheral framework.
- New read-only command:
  `uv run python -m engine.model_training --target liero --readiness`.
  Current selector:0 marked-verified Pascal pairs,81 noisy C pairs;0/2 Pascal
  projects and0/64 new Pascal pairs.64 is the configurable infrastructure
  threshold, not a sufficient-sample proof. Advisory only; existing mixed-
  corpus training/activation behavior is unchanged.
- Do not bulk-promote the28 reviewed routines or current projections. Review
  full-routine corpus candidates with exact source/binary/helper identities,
  oracle coverage/unknowns and manual/developer-known provenance. Lawful
  known-source Pascal projects are another possible supervised-data source,
  not permission to import unreviewed decompiler guesses as gold.
- Before weights: freeze family-deduplicated project train/development/
  terminal sets and equal proposal/repair budgets. Compare base, retrieval-
  only and adapted models on binary-backed accepted-recovery/retention metrics.
  The current adapter gate is token-loss improvement only and cannot establish
  behavioral improvement. No local weight training or adapter change this run.

Previous port-leaf milestone follows with its historical gate:

Latest milestone: real135c:1345 callback dependencies now have nine exact-byte/
relocation-bound regions and ten direct call sites, including the first port
write leaf135c:0000. Its original26 bytes match a Pascal ready-only projection
on512 fixed cases: all256 command bytes, two emulated PIC ready masks, full64
globals plus declared registers/stack/flags and port readback. No I/O shim.

- This is an owned PIC mechanism, **not actual sound-device verification**,
  busy-path execution, callback recovery or training/heldout generalization.
- Next: original sound-port initialization/provenance and applicable device
  protocol, then reset/read and BIOS15/DOS21 outcomes before callback reentry.
  Existing runner has Sound Blaster disabled; do not infer a device contract
  from PIC mask behavior or silently change historical probe configuration.
- All six freezes replay; existing graph/audit preserve device/callback
  unknowns.574 connected tests pass,10 historical cases excluded; target
  proxy builds with35 existing warnings. Source remains27/295.
- Evidence: `targets/liero/build/cleanup-port/pic-ready-v1/` (ignored);
  exact hashes/dependency table/limitations in target reconstruction.
  Zero model calls/repairs; no source/example/weight promotion.

Previous dispatch milestone follows with its historical gate:

Latest milestone: original016e..018a dispatch + disclosed synthetic RETF
callback passes8/8 fixed original/Pascal state cases. Full58-byte global
snapshots verify clear-before-transfer, null vs zero-offset/nonzero-segment,
real016e:CS return pair, SP balance and null reentry. This is a mechanism
corpus, not another model recovery or training/heldout result.

- Exact write-site prefixes identify real relative target135c:1345:
  installer saves old6402/6404 into67f6/67f8; target prefix restores them.
  Actual segment relocation checked. Other writers/actual DS/lifetime and
  target's subsequent callees remain unknown.
- Next dependency: direct callees of real135c:1345, then full callback
  restore/cleanup/reentry. Preserve null018b cleanup/service obligations.
- Requested REA / Craft Anything research is recorded in RECOVERY_METHOD:
  primary pinned sources, useful evidence/unknown tracking, recreation-vs-
  recovery distinction. No packages/imports/toolchain migration.
-545 connected tests pass,10 historical cases excluded; target proxy build
  passes35 existing warnings. All five freezes replay; existing graph/audit
  explicitly label synthetic callback and reject actual-callback promotion.
- Evidence: `targets/liero/build/cleanup-dispatch/mechanism-v1/` (ignored);
  exact hashes/scope in target reconstruction. No source/ledger/weight promotion.

Previous error-address milestone follows with its historical gate:

Latest bounded milestone: error-address translation011a..016d passes61/61
training and37/37 terminal original/Pascal cases, one candidate, zero model
calls/repairs, one terminal evaluation. All512 supplied descriptor bytes and
58 global bytes per case are checked, along with DS/SP/IF. First/second match,
fallback, zero input, exclusive size/paragraph boundaries and carry semantics
are reviewed. This is a controlled descriptor fixture, not actual failure
execution or arbitrary-chain proof.

- Done for owned zero/one/two-descriptor fixture: DS63e4 traversal and result
  normalization, with original bytes/DS relocation, complete captures and
  saved source/method/image/output replay. Existing graph/audit discover the
  conditional98-case scope without source promotion.
- Next dependency:016e..018a cleanup callback dispatch/reentry through DS6402,
  actual callback targets/provenance, then callees. Actual63e4 lifetime,
  arbitrary topology and010f failure/termination remain unresolved.
- Validation:521 connected tests pass,10 historical original/frozen cases
  excluded; Ruff/Pylance syntax and target proxy build pass,35 existing warnings.
  Earlier allocator freezes replay; no source/ledger/example/weight promotion.
- Evidence: `targets/liero/build/error-address/owned-descriptors-v1/` (ignored);
  exact identities, source review and limitations in target reconstruction.

Previous actual-caller milestone follows with its historical next-work gate:

Latest continuation measures the real64000-byte caller rather than another
supplied heap fixture. Original startup reaches the unmodified e50e CALL028a;
entry snapshots observe empty head/frontier0000:32c7, limit0000:9fff and
default callback00d6:167e. Original result stores6684/6686=0000:32c7,
frontier/head0000:4267, CF0 and SP+6 match the unchanged frozen Pascal model.
All6010 protected global bytes are accounted for. One original run, one
Pascal execution, no model/repair/retry or heldout evaluation.

- Done for this measured context: actual DS/SS:SP/request/list/limit/callback
  provenance, successful64000-byte allocation, far-return cleanup and store.
  Graph/audit replay preserves this point-specific origin, not universal entry.
- Still unknown: later buffer lifetime/aliasing, arbitrary list contexts,
  nondefault callbacks/retry, failure cleanup and full ABI. Do not unlock94c5
  or whole028a/0353 source acceptance from one endpoint.
- Static error-path correction:010f jumps011a, bypassing0116's CX/BX clears;
  popped caller IP/CS are retained. Actual relocated MOV at011d loads DS
  from DX, contrary to exported listing direction. DS6406 gets errorAX.
- Next error-path dependency:63e4-dependent ES traversal after0129, then
  cleanup callbacks/external services. Resolve callees before full028a review.
- Validation:494 connected tests pass,10 historical original/frozen cases
  excluded; all three allocator freezes replay, current graph has no conflicts.
  Source audit remains27/295,4 partial,34 host,0 full-binary,1 stale.
- Evidence: `targets/liero/build/allocator-entry/actual-64000-v1/` (ignored);
  measured bounds, patch inventory and hashes are persisted in target docs.

The previous nonempty-list tranche follows with its historical next-work gate:

Continuation: the bounded nonempty-list dependency now has a declared owned
one/two-node context and exact original branch/field evidence. One deterministic
Pascal memory model passes72/72 training and48/48 terminal cases, zero model
calls/repairs, one terminal evaluation. Exact-fit unlink, split headers,
first/second-node traversal and fallthrough growth are checked across all256
heap words per case. Sixteen-case internal batches keep584-byte capture records
below globals. Source/method/case/COM/output replay and tamper gates pass.
The old empty-list freeze also still replays unchanged. The existing conditional
graph/audit now discover both scopes; source/ledger/example/weights remain unchanged.

- Done for the declared fixture only: node fields, writable/nonaliasing
  [8000,8200) bounds, split-header placement and first-fit predecessor updates.
- Still unresolved: arbitrary list topology/aliasing and real-program lifetime;
  nondefault callback targets/effects/retry; full register/flag ABI.
- Next dependency investigation: actual028a entry list/frontier/limit/callback
  provenance and applicable handler contracts.010f error-transfer remains
  callee-first work. Do not equate fixture success with a complete0353 contract.
- Validation:451 connected regressions pass,10 historical original/frozen cases
  excluded; focused lint and isolated target proxy build pass with35 warnings.
- Evidence: `targets/liero/build/allocator-list/owned-two-node-v1/` (ignored);
  exact identities/scope in the target reconstruction document.

The preceding empty-list tranche's historical details follow:

Latest research-roadmap implementation supersedes the immediate changed-strategy
gate below. A deterministic, byte-derived empty-list/default-callback candidate
now passes64/64 original-backed training and48/48 terminal validation, one
terminal evaluation, zero model requests/repairs. Exact source/trace/method
replay passes; earlier generated failure remains preserved. This is a known-slice
mechanism, not an automatic new recovery or learned improvement.

- Done: exact203/17/5-byte obligation derivation and deterministic checked Pascal.
- Done: existing puzzle scheduler/fact graph/scoped audit integration, with
  changed-premise invalidation and complete-trace gates; no second framework.
- Done: bounded runtime-recognition investigation. DCC collector supports TP4/5
  and warns about uncertain system-unit names; no validated lawful TP7 reference.
  Five named entries deferred before matching, not five measured negative matches.
  No signature import/compiler migration.
- Done:424 connected regressions,10 historical original/frozen cases excluded;
  focused lint/format and actual target proxy compilation pass. Direct legacy
  build output was protected; isolated writable output succeeded without changing
  permissions. No source/ledger/example/weight promotion.
- Superseded bounded next gate:0353 nonempty list writable/nonaliasing node bounds and
  nondefault callback targets/effects/retry. These are not established by the
  current controlled empty-list runner. Keep original residue.
- Dependent blocker:028a needs a complete or proven applicable0353 scope,
  actual allocator-entry DS/list/frontier/limit/callback provenance, and
  unreviewed010f error-transfer/far-call ABI. Do not infer successful64000-byte
  allocation or propagate a pointer lifetime from the isolated comparison.
- Automatic panel/expansion and cross-project weight evaluation remain gated
  behind those dependencies and independent qualified examples. A known-body
  mechanism pass does not satisfy the automatic-yield floor.

Evidence: targets/liero/build/allocator-deduction/deductive-v1/ (ignored local
artifacts); persistent hashes/scope in
[target reconstruction](../targets/liero/docs/RECONSTRUCTION.md).
The following rejected run and earlier setup outcomes remain historical.

Latest bounded run (23:07 request) completed through its training-failure
stop gate. Corrected schema produced a complete Pascal candidate; exact
candidate compilation passed but execution failed runtime201 at training
case60 (65535+8 assigned to Word). Saved partial output:60 complete records,
8 zero-request matches and52 mismatches; no full training pass. Original
training64 completed. No heldout execution, repair or retry.
Static review rejects saved-request, rounding, segment-limit, return and
frontier behavior; no source installation/promotion. Evidence is session
files/allocator-corrected-schema-20261102/ including review.json.
15 focused allocator tests pass (control excluded); audit unchanged27/295.
**Immediate next gate is now a changed, explicitly frozen training-driven
strategy addressing these semantic failures, not schema repair or simply
repeating the same proposal.**0/1 yield stops frontier expansion.
Historical setup outcomes below remain preserved.

The historical per-query next gates below are superseded. Do not execute
one bridge/service milestone per interrupt.

- `startup-batch`: done. Existing observer `--vector-batch` executes all19
  original query/save iterations once and stops0064 before installation.
  One frozen12238-byte trace: all76 pointer bytes match pre-loop IVT,
  other5934 protected bytes unchanged, tracked segments/stack/PSP/IVT and
  loop endpoint checked. This is endpoint evidence, not universal DOS ABI
  or allocator-entry lifetime.
- `allocator-slice`: experiment implemented in the existing pilot with
  `--allocator-trial`. Scope0353 zero request and empty-free-list frontier
  allocation/default-callback failure; helper04dc is resolved. Controlled
  COM tests supply explicit writable disjoint globals/stack/heap and the
  original default callback. No later startup assumption is needed for
  this experiment; real allocator-entry list/heap/callback lifetime remains
  unresolved. Nonempty free lists and nondefault callbacks stay out of scope.
- Budget: one proposal, zero semantic repairs,64 training cases then one
  48-case heldout only after a training pass. A format-only changed-strategy
  attempt is allowed only after declaration rejection with no evaluated
  candidate/holdout, preserves prior hashes, and cannot chain another retry.
- Measured outcome: first model proposal was only `"pascal"` and was rejected.
  Format-constrained attempt failed HTTP400 before generation (schema lacked
  final `$` anchor). Both failures/frozen methods preserved. Backend
  compatibility fixed and checked with one diagnostic token, not another
  candidate. No candidate compiled or reached training/heldout. Stop expansion;
  no source/ledger/example promotion or model-improvement claim.
- Developer-known four-case original/Pascal preflight passes. It uncovered
  failure DX residue: default callback clearsAX but leaves computedDX;
  CMP AL,1 / JB03cd returnsCF1, not through zero-request CWD03ce.
  This control is not a generated-candidate pass.
- Final880 connected regressions pass,8 original/frozen tests excluded.
  Source audit remains27/295,4 partial,34 host,0 full-binary,1 stale.
- Next exact gate: obtain one valid Pascal proposal under the corrected
  schema, then use the existing training/heldout/review gates. Do not claim
  that successful compilation, supplied topology or a finite slice pass
  recovers all203 allocator bytes. No additional startup-loop milestones.

Evidence: session files/startup-vector-batch-original-20261102/,
allocator-empty-frozen-20261102/, allocator-empty-format-frozen-20261102/.

### Latest third-service measurement (2026-11-02)

- `dos35-third-probe`: done. Existing `--third` captures IVT1B and
  third pre/post state; first two calls/stores are setup. Exact12110-byte
  record, original AH35/INT21/ADD/LOOP intact, displaced prefix/stores
  and flags-restoring dispatch disclosed.
- `dos35-third-run`: done. One frozen case, no retries. ReturnsF000:1060
  matching IVT1B; loop-required registers, PSP/IVT words and6010 bytes
  including both saved slots unchanged. Stop third005a before stores.
- `dos35-third-close`: done.703 connected regressions pass,6 frozen
  cases excluded; new original case passed separately once.553 corrected
  preflight checks; initial regression failure retained. Scoped engine
  context only; audit remains27/295,4 partial,34 host,0 full-binary,1 stale.
  Evidence: session files/liero-dos35-third-original-20261102/.
- Next exact gate: third pointer-save/fourth-input bridge,
  AL21/CX16/SI023d/DI7afc; stop before fourth service. No extrapolation
  to remaining16 queries, universal ABI, Pascal or allocator lifetime.

### Latest second pointer-save bridge (2026-11-02)

- `second-bridge-probe`: done. Existing `--bridge --second` combination
  now explicitly means second-return/third-input bridge (previously
  rejected); older modes unchanged. Exact stores relocated unchanged,
  original ADD/LOOP intact, flags-restoring dispatch; conditional static
  contract publishes second-slot/third-input obligations.
- `second-bridge-run`: done. One distinct frozen case, no retries.
  Stores0070:0008 atDS7af4..7af7; first slot intact, other6006 protected
  bytes unchanged, all6010 checked. NextAX351b/CX17/SI023c/DI7af8/DF0,
  required segment/stack/PSP/IVT bindings unchanged. Stops before third
  service; first two calls are setup, not repeated independent acceptance.
- `second-bridge-close`: done.638 connected regressions pass,5 frozen
  cases excluded; new bridge passed separately once.488 startup/probe
  preflight checks plus113 focused pre-evaluation checks. Engine context
  carries finite startup-only evidence; source audit unchanged27/295,
  4 partial,34 host,0 full-binary,1 stale. Frozen evidence in session
  files/liero-second-bridge-original-20261102/; final regression reports
  in liero-second-bridge-final-20261102/.
- Next exact gate: thirdAH35/AL1b effects with both saved slots intact,
  stop before third pointer save. No whole-loop, universal DOS ABI,
  normal-program/Pascal parity or allocator-lifetime inference.

### Latest second-service measurement (2026-11-02)

- `dos35-second-probe`: done. Existing observer now has `--second`;
  first call/save establish context, only secondAH35/AL2 measured pre/post.
  Adds IVT2 to snapshots, exact12102-byte trace; original AH35/INT21 and
  ADD/LOOP intact, same-CS displaced prefix/first stores and flags-restoring
  dispatch disclosed. Reject incompatible bridge/second modes explicitly.
- `dos35-second-run`: done. One distinct frozen case, no retries.
  Returns0070:0008 matching preIVT2; required loop registers, all6010
  protected bytes including first slot1060:F000, PSP:2/IVT0/2/21 unchanged.
  Stops second005a before its stores/remaining17 queries.
- `dos35-second-close`: done.585 final connected regressions pass,
  4 frozen observations excluded; single new case passed separately.
 435 startup/probe checks before evaluation; engine context carries finite
  startup-only facts/hashes. No Pascal/ledger/promotion/model changes;
  audit27/295 source,4 partial,34 host,0 full-binary,1 stale unchanged.
  Session files/liero-dos35-second-original-20261102/ holds frozen evidence;
  liero-dos35-second-final-20261102/ holds connected reports.
- Next exact gate: second pointer storeDS7af4..7af7 and third-input bridge
  AL1b/CX17/SI023c/DI7af8; stop before third query. AL0/AL2 finite
  evidence is not universal service ABI, later memory lifetime, other/
  transient memory/code/table/live-return integrity or allocator acceptance.

### Latest first pointer-save bridge (2026-11-02)

- `vector-bridge-probe`: done. Extended existing observer with `--bridge`;
  exact original store bytes relocated unchanged in same CS, ADD/LOOP
  intact, disclosed flags-preserving two-iteration dispatch. Static
  contract publishes first-slot and next-input premises.
- `vector-bridge-run`: done. One distinct frozen case, no retries,
  first-service return to next-input snapshots, stop before second query.
  Stores offset1060/segmentF000 atDS7af0..7af3; all6010 bytes checked,
  other6006 unchanged. NextAX3502/CX18/SI023b/DI7af4/DF0; tracked segment/
  stack registers, PSP:2/IVT0/IVT21 unchanged. Not service pre/post proof.
- `vector-bridge-close`: done.528 connected regressions pass,3 frozen
  observations excluded; one new bridge case passed separately.
  Existing allocator context carries finite startup-only outputs/hashes.
  No Pascal/ledger/promotion/model changes; audit stays27/295 source,
  4 partial,34 host,0 full original-binary,1 stale. Frozen evidence in
  session files/liero-vector-bridge-original-20261102/; final regression
  reports in liero-vector-bridge-final-20261102/.
- Next exact gate: secondAH35/AL2 service at0058, with first saved pointer
  already present. Check scoped pre/post registers/protected state and
  stop before second pointer save; no inference for remaining calls,
  installation, heap lifetime or allocator entry.

### Latest first-service measurement (2026-11-02)

- `dos35-probe`: done. Existing startup probe now supports `--service`;
  discloses same-CS relocation of CLD/CS:LODSB, unchanged original
 0056..0059 AH35/INT21, pre/post snapshots, stop005a before pointer saves.
- `dos35-validate`: done. One frozen original-only case, no retries.
  ReturnedES:BX F000:1060 agrees with IVT0; measuredIVT21 F000:14a0.
  RequiredDS/SI/DI/CX/SS/SP, PSP:2/IVT0/IVT21 and all6010 protected
  DS[63d8,7b52) bytes unchanged. Exact12094-byte trace. Not a universal
  service ABI, unobserved/transient memory or handler-stack/return-content
  proof; remaining18 queries unmeasured.
- `dos35-close`: done.492 final connected regressions pass,2 frozen
  executions excluded; the single new service test passed separately.
  Engine prompt carries scoped facts/hashes without changing acceptance.
  Frozen historical bootstrap disclosure says ten bytes; independent
  decoding shows four (snapshots14), corrected in current reporting only.
  Initial CF mutant assumption/pre-AX provenance corrected before the run.
  Source audit unchanged27/295,4 partial,34 host,0 full-binary,1 stale.
  Session files/liero-dos35-original-20261102/ holds frozen methods and
  evidence; liero-dos35-final-20261102/ holds connected regression reports.
- Next exact gate: original005a..0063 pointer-save/next-iteration bridge,
  under measured first-call premises. Check the first slot7af0..7af3,
  heap/stack preservation and next vector2 input; stop at its external
  service boundary. AL0 evidence does not establish AL2 effects, all19
  calls, vector installation or allocator state lifetime.

### Latest first-service boundary (2026-11-02)

- `startup-vector-trace`: done. All27 original0049..0063 bytes and19
  vector IDs authenticated with real relocation exclusions. FirstINT21
  at0058 requests vector0: AX3500,CX19,SI023a,DI7af0,DF0. ActualIVT21
  handler/return/side effects are the first unresolved external dependency.
- `startup-vector-wire`: done. Existing contract and allocator prompt carry
  required DS/SI/DI/CX/SS/SP preservation and protected-state obligations.
  Conditional pointer-save footprint[DS7af0,DS7b3c) ends just before
  saved-request7b3c, disjoint from heap/callback/code/return stack. CLD
  each iteration removes a DF-preservation requirement; no pointer
  dereference. RBIL confirms ES:BX result, not service preservation.
- `startup-vector-close`: done.436 connected tests pass,1 frozen heap
  execution deliberately deselected.54 new byte/table/relocation tests;
  retained fixture failure before fixing relocation-offset arithmetic.
  Session files/liero-startup-vector-final-20261102/ and
  liero-startup-vector-review-20261102/ preserve proof. Audit unchanged
  27/295 source,4 partial,34 host,0 full-binary,1 stale. No new model,
  vector-service execution, Pascal body or acceptance promotion; existing
  original probes are regression replays.
- Next exact gate: scoped installedINT21/AH35 return/register/protected-
  memory contract at0058, using existing boundary-probe machinery. Do not
  widen to0064/vector installation until applicable service effects are
  established. No guessed DOS behavior, allocator success or whole-startup
  preservation from the initial447360-byte capacity observation.

### Latest original heap/PSP observation (2026-11-02)

- `heap-observe-probe`: done. Extended existing startup probe with `--heap`,
  retaining original measured entry/clear/CPU/heap bytes, relocations and
  initial data. No dirty-memory bootstrap. Stops before0049; collector
  records PSP:2 before its own DOS interrupts. Header/stop/bootstrap patches
  disclosed; total minimum/maximum allocation preserved.
- `heap-observe-run`: done. One frozen DOSBox original-only case observes
  heap32c7h, PSP limit9fffh,447360 spare bytes; free-list=sentinel0:32c7h,
  callback167eh:00d6, CPU class2. Checks5932 cleared bytes plus14 words
  and class byte (5961 memory bytes), exact8210-byte trace. Not a normal
  run, allocator success, Pascal/full-ABI parity or later lifetime proof.
  Existing engine prompt carries measurements and scoped hash identities.
- `heap-observe-close`: done.383 connected tests across disjoint145/238
  selectors plus Ruff/format/syntax/whitespace checks. Preserved initial
  missing-mode and later malformed-JSON failures separately. Audit stays
  27/295 source,4 partial,34 host,0 full-binary,1 stale. Frozen evidence in
  session files/liero-heap-observe-final-20261102/; connected-final/current/
  and liero-heap-observe-review-20261102/ contain final reports/hashes.
- Next exact question: from original0049 toward first allocator use, what
  is the first unresolved external/direct call that can invalidate startup
  DS/PSP/heap/callback state? Stop there; establish that callee/service
  contract before extending the observation. Initial extra capacity is
  not successful64000-byte allocation or parent5e66 buffer lifetime.
  No guessed allocator, framework expansion, source-count promotion or
  long model run.

### Latest CPU/startup continuation (2026-11-02)

- `cpu-startup-review`: done. All37 original00b1 bytes, nearCALL000e and
  actual relocation exclusions reviewed; independent objdump confirms both
  branches join at00d2/store6420/RET. All three path shapes balance stack,
  preserve DS/ES/SS and DX/SI/DI/BP under explicit real-mode TF=0/no-trap/
  no-fault/no-asynchronous-mutation and valid disjoint memory premises.
- `cpu-startup-wire`: done. Existing startup contract now exposes that
  return/segment/write projection. CPU class0/1/2 is hardware-dependent;
  unchanged Pascal constant2 body remains unreviewed. Engine and existing
  heap checks compose the projection, removing only the00b1-return blocker.
  No new direct allocator callee edge, acceptance or CPU-family parity.
- `cpu-startup-close`: done.280 connected tests, Ruff/format and Pylance
  syntax pass. Byte mutants/call target/relocation/stack-alias guards pass.
  Audit unchanged27/295 recovered,4 partial,34 host,0 full-binary,1 stale.
  Persistent evidence in session files/liero-cpu-startup-final-20261102/
  and liero-cpu-startup-review-20261102/. Zero new execution/model requests.
- Next exact slice: reuse existing instrumented-MZ probe through original
  heap initialization, stop before0049. Observe PSP:2 and initial cursor/
  limit/callback under disclosed instrumentation, with original call/clear/
  CPU/heap bytes intact. Do not equate instrumented capacity with normal-
  run allocation success or later heap/callback lifetime. No allocator
  rewrite, new probe framework or long model run.

### Latest heap-initialization continuation (2026-11-02)

- `heap-init-trace`: done. All56 startup0011..0048 bytes and five callback
  bytes authenticated with real relocation exclusions. Corrected0003
  segment direction from original8eda: MOV DS,DX. Existing loader/clear
  establishes writable disjoint initial cells, not allocator-entry DS.
- `heap-init-check`: done. Conditional on unresolved00b1 return/segment
  effects, initial free-list0:H equals sentinel0:H.63d8/63ee/63f2/63f6
  are file-backed zero; clear covers7b3c. Startup installsCS:00d6:
  XOR AX,AX; RETF2, with no heap access under valid far-return stack.
  Handler lifetime remains unproved. MZ minimum ends at H, guaranteeing
  no spare heap; actual PSP:2/capacity is unknown. Three load-base static
  checks are not execution cases. Existing engine contract/prompt updated.
- `heap-init-close`: done.240 connected tests plus focused Ruff/format pass.
  No new Pascal/source/ledger promotion, model request or execution case.
  Audit unchanged27/295 recovered,4 partial,34 host,0 full-binary,1 stale.
  Session files/liero-heap-init-final-20261102/ and
  liero-heap-init-review-20261102/ preserve reports/snapshots/original slices.
- Next exact prerequisite: resolve00b1 CPU/FLAGS-sensitive return/segment
  contract before treating0011 heap arithmetic as reached with established
  DS/SS/SP. Stop if hardware assumptions remain unknown; publish them
  explicitly. Then check startup/callback preservation and actual DOS
  allocation bounds. No inferred64000-byte allocation, guessed caller body,
  long model run, framework addition or acceptance-count inflation.

### Latest allocator prerequisite continuation (2026-11-02)

- `allocator-leaf-review`: done.04dc already source-recovered. Original17
  bytes and65536 actual-source/original unsigned inputs corroborate paragraph/
  offset rounding, CF/ZF/DF.64000 -> offset0/4000 paragraphs. Packed host
  Longint is not physical bytes. Existing unchecked-Mtp contract, no-Cr claim.
- `allocator-contract-verify`: done. All203 original0353 bytes/real relocation
  exclusions checked. Corrected three exported MOV directions at0362/03ac/
  03ef against original8ec1/8ec2/8ec3. ES=entryDS before first list read
  does not establish heap bounds or later handler effects. Published scoped
  helper and blocked0353/028a contracts through existing engine context.
- `allocator-closeout`: done.285 focused tests plus new-test lint/format/
  syntax/whitespace pass. No allocator/caller source or ledger acceptance,
  model request or promotion. Audit unchanged27/295(9.15%) source,4 partial,
  34 host passes,0 full original-binary passes. Session
  files/liero-allocator-final-20261102/ and liero-allocator-review-20261102/
  preserve proof; before-run listing failure remains separate.
- Next bounded prerequisite: establish original initializer provenance and
  bounds for DS7b3c saved request, DS63f6 free-list, DS63ee/63f0 cursor/
  sentinel and DS63f2/63f4 limit; identify DS63fe/6400 handler from actual
  stores/relocations. Stop at unresolved initializer/callback dependencies,
  reuse startup evidence.0353/028a allocation/ABI and0895 DS/seed/buffer/
  lifetime/loop obligations remain blocked. No inferred successful allocation,
  guessed parent/caller rewrite or long model run.

### Latest caller-provenance/engine continuation (2026-11-02)

- `caller-provenance-trace`: done. Two actual0895 incoming calls7e7d/8456
  inside unresolved5e66 use DS6684 far pointer, second view offset+160
  modulo16. Exact70/74-byte setups and real MZ relocations authenticated.
  Startup requests unsigned64000 from028a then stores post-call DS6684/6686.
  Exact028a near-call0353 checked; unresolved producer contracts stop recovery.
- `caller-provenance-wire`: done. Published static caller constraints in
  existing config. Engine now validates explicit callee_contracts and injects
  one hop of their full scoped context into caller prompts, independent of
  decompiler C. No recursive expansion, guessed relation or source acceptance.
  Actual scheduler still blocks0895 on partial4654/0dc8.
- `caller-provenance-verify`: done. Common nonwrap base<=14978 established
  by exhaustive65536-offset arithmetic; base15000 right-view wrap21 remains
  excluded. Required footprint50558 would fit a valid64000 allocation, but
  requested size is not proof of allocation/DS continuity/lifetime/nonaliasing.
  283 focused tests pass, Python/Pylance syntax and focused lint pass.
  Drafting's10 pre-existing Ruff diagnostics unchanged. Audit unchanged:
  27/295 recovered(9.15%),4 partial,34 host passes,0 full-binary.
- Next bounded prerequisite:028a allocation via direct callee0353, in
  callee-first order. Stop at its first unresolved heap/handler dependency.
  Do not assume returned pointer normalization or DS preservation. Parent
  5e66 continuity/lifetime, seed mapping,0895 loop/overflow and full ABI remain
  separate obligations. No caller installation/model request/promotion or
  expansion-yield claim from these static constraints.
- Evidence: session files/liero-caller-provenance-checked-20261102/ and
  files/liero-caller-engine-context-checked-20261102/. Previous milestones below
  preserve their own counts and method identities.

### Current bounded source continuation (2026-11-02)

- `random-callee-review`: done. Original54-byte46b1 plus CS46e7 constant8405
  and real relocation exclusions reviewed. Derived recurrence
  `(state*08088405h+1) mod2^32`; corrected historical Pascal low-product
  increment/carry. Before source fails-Cr; archived unguarded source
  mismatches1681/1753 state/return cases. Preserve failures, not just fixed run.
- `random-scale-contract`: done. Original29-byte4654 calls46b1, then returns
  high32(nextState*unsignedBound). Bound0 still advances state. Final1754
  finite original/actual-source cases pass with range checks, including292
  direct generator,1462 scaling and explicit32-bit rollover. Existing scoped
  contracts propagate actual0895 PUSH5/PUSH2/zero guard/color83/84 and stack
  arguments. Initial new caller assertion's equivalent ADD encoding was
  corrected to original055300; failed evidence remains archived.
- `random-review-close`: done. Both routines partial, not recovered: fixture DS is
  proven allocated/writable/nonaliasing, but real caller DS/seed initialization
  and full host CPU ABI remain unproved. Current audit27/295 source(9.15%),
  4 partial,34 host passes,0 full original-binary passes.238 focused tests,
  Ruff/format/syntax/whitespace and full actual target compilation pass.
  No new model run/training promotion or claimed learning.
- Next bounded slice: actual0895 DS/seed and BP+6/+8 buffer producer
  provenance. Trace original callers/initialization and checked dependencies
  without assuming entry DS is source DS. Acceptance requires supported
  origin plus writable/nonaliasing bounds and drawing offset premises; stop
  at the concrete unresolved producer/callee. Keep caller loop/overflow and
  full ABI obligations explicit. No guessed0895 rewrite, model sweep or
  overnight retry. Scoped known-body repair does not meet expansion yield.
- Evidence and earlier milestones below are historical snapshots, not current
  counts/acceptance. Detailed current results are in
  [target reconstruction](../targets/liero/docs/RECONSTRUCTION.md).

### Active incremental puzzle continuation (2026-11-01)

- `liero-inc-evidence`: done. Live stale/invalid reports reproduced without
  renewal or promotion; current 8.47% reviewed coverage remains unchanged.
- `liero-inc-partial`: bounded 492c Pascal memory projection implemented and
  compared with original traces on three dirty-memory seeds. The original
  entry allocation and full return/ABI contract remain unresolved. See
  [current evidence](../targets/liero/docs/RECONSTRUCTION.md#2026-11-01-partial-memory-projection-and-evidence-reconciliation).
- `liero-inc-freeze` / `liero-inc-trials`: bounded evaluation completed.
  Original-byte controls for callee-free 4905/3b22 pass 514/512 training cases.
  The raw-assembly model strategy yielded **0/2**, and a separately frozen
  byte-constrained strategy on the same panel also yielded **0/2** after
  request-preserving runtime-failure recovery. Neither reached held-out
  evaluation. Do not count controls, replay or compiling placeholders as
  automatic success. Existing manual target bodies were not prompt seeds.
- `liero-inc-record`: measured failures, method snapshots, runtime handling,
  request/held-out gates and repeated-pass distinctions persisted and tested.
  Latest validation is **237 focused tests**. No verified neighbor/caller
  resolution or source/training promotion occurred.
- `liero-fill-sketch` / `liero-fill-evaluate` / `liero-fill-record`: bounded
  restricted 4905 syntax milestone completed. Typed JSON, a shared Pascal
  renderer and an exact byte-contract gate replace model source text.
  First live request passes **514/514 training and 257/257 terminal holdout**;
  replay binds the sketch to source and original-memory artifacts.
  Latest validation is **254 focused tests**. This is known-slice syntax
  mechanism evidence: zero new routine recoveries, installations or promotions.
- `liero-string-contract` / `liero-string-validate`: bounded composition
  prerequisite completed. Exact original 3b22 shape establishes initialization,
  unsigned length clamp, NUL termination and ordered writes under disjoint
  pointer/allocation assumptions. Predictions match all 544 bytes in **584
  training cases**, including 72 added dirty/NUL boundary cases. **314 focused
  tests** pass. Frozen proposal constraints now include the composition;
  revalidation rejects a changed contract. No model request or holdout used.
- Expansion remains stopped below the new-routine 25% yield floor; these
  developer-authored known-slice mechanisms are not eligible expansion yield.
  Next bounded prerequisite: extend the existing typed-sketch vocabulary to
  initialization plus bounded string copy, with exact contract conflict gates.
  Freeze supplied topology and method before a fresh 3b22 synthesis run; use
  training-only selection and one terminal holdout, not a supplied manual body.
  Stop at that syntax mechanism or its concrete blocker. No larger batch,
  model sweep or new framework. Caller/ABI/aliasing evidence remains open.
- After each checked piece, propagate scoped constraints and reconsider
  leftovers. Use deduction, then independent pattern induction, then bounded
  abductive alternatives. Repeat while changed evidence unlocks work.
- Record saturation only after no-progress frontier reconsideration under the
  current evidence/method. Low yield, budget limits, missing tools and a
  completed milestone have separate stop reasons. Preserve each blocker and
  what would reopen it; do not retry unchanged candidates indefinitely.

### Unattended known-slice search setup (2026-11-01)

- Typed 3b22 prefix/string sketches and a supplied `for`/`while` loop-flip
  operator now reuse the existing pilot/probes. Model requests remain capped
  at four; at most two unique byte-compatible loop candidates are compared.
- The overnight protocol is frozen before evaluation: serial matched seeded
  training, 512 cases per batch, at most 4096 batches (2,097,152 distinct inputs),
  up to eight stress hours, 16 GiB artifact cap and 2 GiB free-space floor.
  All 544 bytes are checked against original execution and the independent
  memory specification. Exact mismatches/runtime failures eliminate candidates.
- Only fully passing candidates are eligible; shortest source, then SHA256,
  breaks ties without claiming historical source fidelity. Exactly one selected
  candidate may reach the terminal holdout; failure cannot reopen alternatives.
- Completion can occur before morning through coverage, time/resource limits
  or loss of eligible candidates. This is mechanism evidence, not automatic
  new-routine yield; no installation/promotion/frontier expansion.
- `progress.json` is atomically updated; `search.json` retains candidate status,
  measured counts and selection; completed comparisons retain replayable
  corpus descriptors and input/output/source hashes. Infrastructure failures
  record `failure.json` and fail visibly. A fresh run cannot overwrite history.
- Pre-launch validation: **337 focused tests** pass, plus Ruff/formatting/
  syntax/whitespace checks. A separately labeled scripted five-second run
  exercised both real compiled candidates over three matched batches
  (3072 candidate-case comparisons), then one 264-case terminal holdout.
  That is a workflow smoke test, not a live model pass or new recovery.
- The launch task is preparing/verifying a persistent process; the overnight
  measurement is not complete merely because it has started. Inspect its final
  `result.json` and traces before proposing the next batch. Do not edit its
  bound pilot/rules/scheduler/tools or remove artifacts while it is active.
- Launch verified: detached handle `liero-overnight-optimisation`, session
  files `liero-overnight-optimisation-20261101` plus sibling `.log`. The first
  matched batch checked 512 distinct inputs / 1024 candidate-case comparisons;
  both candidates were eligible. Setup/launch is done; overnight evaluation
  remains running and is not a final pass or new recovery.

### Overnight interruption and bounded continuation (2026-11-02)

- The original process exited **139**, about 36 stress minutes in, leaving
  stale running state. It did not complete its budget. Cause of native failure
  is unknown; disk was not exhausted. Preserve all history and original method.
- Old progress is now explicitly interrupted with a pre-correction snapshot
  and `interruption.json`; no original trace/source/freeze/search rewrite.
- The new narrow supervisor replays completed comparisons against the frozen
  method and executes further comparisons in short-lived fault-reporting
  subprocesses. No automatic crash retry, candidate/model change, budget reset,
  silent incomplete-batch refund, source promotion or frontier expansion.
- Keep original coverage/time/disk bounds; account for already consumed stress
  time plus a conservative in-flight-worker reserve. Any attempted heldout is
  terminal; an exclusive permanent continuation claim prevents duplicates.
- **346 focused tests** pass; a real isolated worker checked 16 cases without
  a model request/holdout. Output for the continuation is session files
  `liero-overnight-optimisation-resumed-20261102` and sibling `.log`.
  Inspect its status/final result rather than the old interrupted progress.
- Continuation verified running: handle `liero-overnight-supervised`; both
  candidates' 1106 completed batches replayed (1,132,544 historical comparisons,
  not new evidence), then a fresh matched batch added 1024 comparisons.
  Remaining stress ceiling is 26,458.6 seconds, not a reset eight hours.
  No new model requests or holdout yet. Root cause of exit139 remains unknown;
  the change isolates lifecycle failures rather than claiming that cause fixed.

### Overnight closure and frozen transfer assessment (2026-11-02)

- `night-close-diagnose`: bounded diagnosis complete, **cause unresolved**.
  Exactly four diagnostic workers reran batch 1990's 512-case descriptor and
  fixed candidate: three original-runtime probes plus one installed-system-
  Python control all passed. Failed original worker has no comparison result.
  Keep the native SIGSEGV/unknown outcome; diagnostics cannot replace it.
- `night-close-reconcile`: full frozen replay complete. Both candidates pass
  all **2,037,760 completed stress comparisons** through batch 1989; the
  unknown batch-1990 attempt blocks original selection and heldout.
  **Closed incomplete**, not accepted or silently resumed. Reports, traces,
  failure history and method snapshots are retained. No source promotion.
- `night-close-transfer`: unchanged-vocabulary eligibility assessed across
  **294 exported routine files**, excluding startup `entry.s`. Only already
  tested 4905/3b22 match; **zero new supported entries**. Six explicit mapping/
  relocation blockers remain unsupported, not speculative instruction facts.
  No new model requests, trial expansion or whole-puzzle saturation claim.
- **350 focused tests** pass, including fail-closed unknown-outcome closure,
  changed-history rejection, heldout protection and fixed-vocabulary assessment.
- Next bounded work: establish one new scoped contract from original evidence,
  or address the remaining 492c caller/return/aliasing obligations. Freeze any
  changed rule separately before measuring transfer; developer-authored new
  semantics cannot count as untouched-by-method recovery. No more unchanged
  overnight testing on the same two equivalent loop forms.

The older IDs below describe remaining contract/full-parity work. The new
memory projection does not close their normal-program/ABI obligations.
Independent eligible leaves need not wait for complete 492c return recovery.

### 1. `next-global-contract` — resolve the 492c contract gap

**Status:** complete for the exact initial DOS-loader path (2026-11-02);
normal-program execution and full Pascal ABI parity remain unmeasured.
**Slice:** `FUN_24dd_492c` and the direct call sites
needed to establish its entry/return conditions.

- `tools/liero_startup_clear_contract.py` binds the actual first MZ instruction
  at file offset 64535, relocated far call to startup, startup DS relocation
  at 91457, exact near call at startup +11 and all 18 clear bytes.
- Minimum module allocation: 201312 bytes; module-relative clear
  `[129846,135778)`, active stack `[201304,201312)`. All scoped writes and
  code ranges are disjoint. Stack reaches initial SP minus eight bytes;
  balanced push/pop and near RET restore startup SP and IP=000Eh.
- This is a checked static path under successful ordinary DOS-loader/RAM
  semantics, not an observed unmodified main-program run. The old COM
  DS=CS layout has not become original-program evidence. Generic C3 residue,
  ledger acceptance counts and frozen overnight methods remain unchanged.
- Hash-bound report and method snapshots:
  session `files/liero-startup-clear-contract-20261102/`. **398 focused tests**
  pass (48 new contract tests plus the previous 350).

- Blocking question: which caller segment, writable/nonaliasing range and
  near-return/stack obligations are actually supported by original evidence?
- Reuse original-byte/MZ binding, existing call inventory, ledger and probe.
  Distinguish the probe's DS=CS layout from original-program entry DS.
  A caller window is a precondition until evidenced, not an allocation fact.
- Acceptance: publish a hash-bound scoped contract with exact supporting
  call/instruction references and explicit unknown ABI effects. If support
  is insufficient, record the concrete blocker instead of enabling `RET`
  as a blanket success.
- Stop: after that one contract question is settled or a missing original
  observation prevents it. No model calls or larger frontier.

### 2. `next-global-parity` — compare Pascal under the checked contract

**Status:** complete for the frozen three-case instrumented caller layout
(2026-11-02). **Prerequisite:** `next-global-contract`.

- `tools/liero_startup_clear_probe.py` freezes A5h/5Ah/FFh before execution;
  one DOSBox execution and one compiled host-Pascal execution per seed, no
  retries. Instrumentation is appended outside the measured window/stack.
  Header entry/size/allocation fields and startup +14 continuation are patched
  in a disposable copy; unchanged original entry/startup/clear bytes and actual
  relocation table execute. Original BYOD remains read-only.
- All **8192 bytes per case / 24576 total** agree with the checked clear
  projection plus the separate startup ES store. Per case: 5932 zero bytes,
  2258 unchanged guards, two checked startup-store bytes. Pascal's two
  untouched dirty bytes are verified before explicit ES-store composition;
  no blanket pointer masking.
- Observed load base **01A1h**, CS **167Eh**, DS=ES **1B12h**, SS **22C8h**;
  SP **FFF0h** before original entry, **FFECh** after near RET. These are
  original-only measurements, not translated Pascal ABI assertions.
- Session `files/liero-startup-clear-parity-20261102/` retains freeze, method
  snapshots, exact patch inventories, traces, generated Pascal and per-artifact
  hashes. **440 focused tests** pass, including failure/no-retry, mutation and
  artifact-identity checks. Test replays are not new independent cases.
- No source attestation/promotion, new recovery or unmodified-program execution
  claim. The earlier conditional COM result is retained separately.

- Blocking question: does Pascal reproduce the supported 492c memory
  contract in the loader/caller layout, rather than merely agree with another
  hand-written expectation? The earlier DS=CS memory projection already passed;
  do not count a replay of it as this new layout measurement.
- Reuse the archived original-byte harness and existing Pascal comparison
  patterns. Check dirty memory, the full guarded window and stated effects;
  preserve original-only, host-Pascal and ABI measurements separately.
- Freeze one bounded caller-layout experiment first. Any instrumented MZ
  execution must disclose every patch and preserve original entry/startup/clear
  bytes in scope; it is not an unmodified normal-program observation.
- Acceptance: replayable original/Pascal comparisons with all 8192 bytes
  checked per applicable case, unchanged outside-range guards, source/rule/
  input hashes and any ABI limitations. Review existing manual source
  independently; do not feed it as a hidden model answer.
- Stop: fixed cases under the established contract; unknown layouts remain
  unknown. A finite pass is not whole-routine attestation or corpus promotion.

### 3. `next-frozen-transfer` — measure portability before expansion

**Status:** pending. **Prerequisite:** `next-global-parity`.

- That prerequisite is now satisfied only at its explicitly scoped
  instrumented-memory level, not full ABI acceptance. The old frozen vocabulary
  still has zero new eligible entries. First identify one bounded unresolved
  callee contract from existing bytes/call inventory; any new recognizer is
  developer-authored rule development, not untouched-by-method transfer.
- Bounded prerequisite development completed (2026-11-02):
  `tools/liero_dword_copy_contract.py` establishes the exact 24-byte
  `FUN_1ec2_0000` memory contract, separately from the frozen two-shape rules.
  Original bytes at file 66448 have no overlapping MZ relocation.
  Entry DF=0 is required: **no CLD occurs in the routine**. It copies
  `4*(unsigned count div 4)` bytes, not a byte-count-rounded-up copy or memmove.
  Source/destination/stack must be valid, disjoint and nonwrapping.
- Frozen counts 0..257 and seeds A5h/5Ah/FFh pass **774 original/Pascal cases**,
  **421056 checked arena bytes**. SP balance and DS preservation are original-only
  observations; the manually existing body was not read/used and remains
  unreviewed. This developer-authored projection is not model/transfer success.
  No heldout, source acceptance or example promotion.
- Evidence: session `files/liero-dword-copy-contract-20261102/`, with pre-run
  freeze, method snapshots, original bytes, full traces and artifact hashes.
  **492 focused tests** pass; old frozen pilot/rule identities are unchanged.
- **Next bounded blocker:** trace one actual direct caller's bytes and
  relocations to establish entry DF=0 and pointer/count/stack bounds for this
  contract. If a necessary premise is unknown, record it; do not extend the
  contract to DF=1/aliasing or infer normal-program reachability from the COM
  fixture. No larger routine census, model sweep or automatic promotion.
- Caller assessment complete, **premises blocked** (2026-11-02):
  `tools/liero_dword_copy_caller.py` binds the original 23-byte slice
  `1000:94C5..94DC` at file 44085 and the far-call segment relocation at 44106.
  At `94D7`, source comes from post-predecessor DS:6684h, destination from
  DS:65D7h, unsigned count **50000**. RETF10 would balance the ten argument
  bytes; valid stack must support 18 bytes below preargument SP including
  far return and saved BP/DS. Each initial buffer offset must be <=15536
  for a nonwrapping 50000-byte span, but physical bounds/disjointness are unknown.
- Immediate predecessor `94C5` calls **FUN_1000_5e66**, ledger unreviewed.
  Its post-call DF/DS/SS:SP/global-cell contract is unknown. No caller
  eligibility or normal-program reachability follows from the static setup.
  The existing 0..257-count leaf corpus does not exercise this 50000-byte call.
- Stop condition reached: preserved blocked report/method/input hashes in
  session `files/liero-dword-copy-caller-20261102/`. **85 focused caller/leaf
  tests** pass, including 33 new caller checks. No new oracle execution cases,
  model calls or ledger/source promotions; frozen leaf methods remain intact.
- **Next:** resolve/review `FUN_1000_5e66` in direct-callee-first order, or record
  its own concrete dependencies before returning to this caller. Do not start
  a 50000-byte oracle sweep as a substitute for DF/allocation provenance.
- Scope correction/source milestone (2026-11-02): the predecessor's exported
  routine is **11677 bytes** and begins with unresolved helper calls, so it
  remains deferred rather than launching a broad caller recovery. Independently
  reviewed the already implemented `FUN_1ec2_0000.inc` and
  `LieroRuntime.CopyDWordsForward`, clarified parameter names and oracle scope,
  and compiled the **actual target source/helper** against the same 774 original
  cases in the existing test. All 421056 bytes agree. No new probe tool added.
- Ledger now records **partially_recoverable**, with source/assembly/helper
  identities and evidence in every category. Source recoveries remain
  **25/295**, partial entries **1**, host passes **29**. Full original ABI
  status stays blocked; DF=1/caller allocation provenance is not translated.
  Earlier all-unreviewed snapshots remain historical, not current ledger truth.
- Evidence: session `files/liero-actual-copy-source-20261102/`,
  `test_original_bytes_vs_develop0/copy/target-source/` contains the exact
  target/helper snapshots, precompile freeze, compiler/runtime logs, Pascal
  output and source-bound result. Original bytes/cases were reused from the
  existing harness; this is not 774 independent new oracle cases.
- Validation: **133 focused source/caller/ledger tests pass**, full target
  compiles. Broad runtime suite stops before this leaf at `Halt(97)`; `-Cr`
  stops earlier in `FUN_24dd_4161.inc:62`. The unrelated failures were not
  changed. Do not claim a whole-runtime pass.
- Next deliverable: a single independent callee-free Pascal body using existing
  helpers/tests, or resolve a small direct dependency of the deferred chain.
  Require actual target-source validation, not another projection-only probe;
  no new frameworks, broad audit, model sweep or automatic source promotion.
- Completed the next source milestone: **FUN_1ec2_086b**, a 42-byte near leaf
  with no calls/globals, now has explicit **source_recovered** review. Original
  bytes at file68603 and actual relocation exclusions establish every branch:
  negative -> FFFFh, zero ->0, positive ->1; all paths join frame-local
  result load/LEAVE/RET4. BP+4 is unread, BP+6 is signed value.
- `tests/test_liero_sign_source.py` compiles the actual target body/helper
  and checks all **65536 signed-word patterns** against original COM execution
  and independent expected returns. Ignored word varies, entry DF alternates;
  original-only BP/SP/DF/DS/SS observations pass. Valid nonaliasing SS frame/
  argument preconditions and host/DOS ABI differences remain explicit.
  Complete static/source review, not the finite run alone, supports acceptance.
- Current audit: **26 source recovered (8.81%), 1 partial, 30 host passes**,
  0 full original-binary ledger passes. Other sign leaves/callers remain
  unreviewed; no automatic sibling or caller acceptance, no training promotion.
- **134 focused source/recovery/copy tests** pass; full target compiles.
  Persistent freeze, actual source/helper, original bytes and trace:
  session `files/liero-sign-source-review-20261102/test_actual_signed_word_leaf_a0/`.
  The earlier broad-runtime failures remain outside this milestone.
- Next: apply the reviewed sign-return contract to one evidenced caller or
  independently review one matching sibling from its own original bytes.
  Keep the 11677-byte blocked predecessor deferred; no graph/model expansion.
- Implemented that bounded connection (2026-11-02): original
  `FUN_1ec2_0895` is 296 bytes. Exact first54 bytes and both near calls at
  08BBh/08C5h independently checked against original image; both target086Bh.
  Published step constraints: BP-12 = sign16(wrap16([BP+12]-[BP+16])),
  BP-14 = sign16(wrap16([BP+10]-[BP+14])). PUSH BP is the unread argument,
  not an output pointer. These assume a valid nonaliasing caller frame.
- Caller remains blocked: original far-call relocations bind four random
  calls to `FUN_24dd_4654`; PUSH CS/near-call pairs bind two draw calls to
  `FUN_1ec2_0dc8`. Both remain unreviewed. Wrapped absolute -32768 arithmetic,
  loop termination and buffer/state effects also require caller review.
  No caller source body or guessed service adapters were installed.
- Planned fallback completed: `FUN_1ec2_09bd` independently reviewed at
  original file68941 (42 bytes, no overlapping relocations), actual source/
  helper and all three paths checked; all65536 return inputs pass. Existing
  test parameterized, not a new framework. Ledger source_recovered entry is
  explicit independent review, not automatic sibling propagation.
- Current audit **27 source recovered/295 (9.15%),1 partial,31 host passes**,
  0 full original-binary ledger passes. **136 focused tests** pass; full target
  compiles. Persistent caller/sibling evidence in session
  `files/liero-sign-connected-20261102/`. Earlier snapshots retained unchanged.
- Next bounded target: inspect/review `FUN_1ec2_0dc8` and its own direct
  callees first, then the random-state dependency; return to0895 only when
  both contracts support it. No acceptance from step propagation alone.
- Completed that drawing review and engine retry (2026-11-02). Original
  0dc8 is callee-free62 bytes, all five exits/stack slots and actual relocation
  exclusions checked. Published scoped nonwrapping linear-memory facts in
  existing routine_contracts.json; fixed its declaration matcher rejecting
  semicolon-separated parameter groups and added positive/negative regressions.
- Actual historical Pascal/helper passes53 scoped cases/3474256 full-arena
  bytes, including74892 grid writes. Valid writable nonaliasing bounds,
  offset<=15138 and physical base+50397<1MiB required. Excluded wrap control
  writes original offset0 versus Pascal65536. Ledger stays partial; no caller
  provenance, CPU/stack-write ABI or normal-program reachability acceptance.
- Current audit **27/295 recovered(9.15%),2 partial,32 host passes,0 full
  original-binary passes**. **194 focused tests** and full target build pass.
- Frozen paired existing-engine drafts: signature-only candidate compiles
  but misuses host Pointer; execution withheld for safety. Checked-contract
  candidate uses RealModeMemory but fails Char-to-Byte compilation.0/2
  eligible candidates, no holdout/repair/source or training promotion. Safety
  intervention was post-capture; runtime comparison explicitly not completed.
  No verified engine-performance or learned-model gain. Stop below25% yield.
- Evidence: session files/liero-draw-reviewed-20261102/ and
  files/liero-draw-engine-paired-20261102/, including terminal result and raw
  failures. Next engine trial must freeze modeled-memory safety checks and
  a type-safe store vocabulary in existing machinery before evaluation.
  Next connected source work:4654 callee-first and0895 buffer/offset premises;
  do not install guessed adapters or repair the terminal measured candidates.
- Completed the next typed drawing mechanism (2026-11-02): closed schema/
  renderer/exact-source gate in existing pilot. Both syntax alternatives
  compile, type-safe Byte store/Longint widening supplied; all62 original-byte
  mutants and unsafe/conflicting/missing/extra fields reject. No arbitrary
  model Pascal executes and no target body/ledger changes.
- Fresh one-request frozen trial passes46/46 training and7/7 terminal
  withheld-from-feedback development cases; excluded wrap still mismatches.
  Model renders identically to pre-run control, so compilation/output reused,
  not independent evidence. All semantics/topology supplied and developer/
  control already saw whole corpus. No unseen recovery/model improvement,
  source/knowledge promotion or retrospective change to earlier0/2 failures.
- Evidence session files/liero-draw-typed-trial-20261102/ includes freeze,
  method snapshots, response/proposal/source and terminal result.
  399 focused tests, Ruff/syntax/whitespace and full target build pass.
  Current source counts unchanged27/295(9.15%),2 partial,32 host passes.
  Next is4654 callee-first plus0895 pointer provenance, not another syntax
  search/overnight run. Mechanism success does not meet new-routine yield.
- Choose one callee-free slice untouched by the evaluated method. If it was
  manually reconstructed earlier, label that fact; it is not blind source.
- Freeze rule/source hashes, input contract, oracle cases, developer-supplied
  topology, repair operators and budget before the result. Do not add an
  answer-shaped sketch after seeing it.
- Acceptance: report static coverage, candidate compilation, training
  selection and one held-out outcome separately. Compare concrete
  discrepancies with original bytes, not just CFG similarity.
- Stop: the existing bounded runner budget (at most four model requests
  where applicable), no held-out feedback, no duplicate oracle work.
  If slice yield is below 25%, stop expansion and report the shared blocker.
  Static coverage alone is not the yield denominator or a recovery pass.

### 4. `next-assisted-package` — package only the measured path

**Status:** pending. **Prerequisite:** `next-frozen-transfer`.

- Reuse the current runner; document a reproducible entry point for the
  measured slices, explicit dependencies, skip/failure states, provenance,
  fixed budgets, controls and replay.
- Acceptance: another invocation reproduces the stated bounded workflow
  without operator semantic intervention; unknowns and developer-supplied
  hypotheses remain visible. A failed portability test may still be
  packaged honestly, but cannot justify a larger recovery run.
- Stop: no second orchestration/graph/probe framework, playable rewrite,
  broad model sweep or automatic source installation.

### 5. `next-contract-propagation` — unlock one connected neighbor

**Status:** pending. **Prerequisite:** `next-frozen-transfer`.

- Publish an established field/ABI/effect constraint through an evidenced
  caller/callee or shared-data relationship using the existing fact graph.
- Acceptance: name one downstream ambiguity removed or one contradiction
  exposed, retaining dependencies, scope and stale-evidence invalidation.
  Compose actual checked callees; a guessed callee cannot unblock a caller.
- Stop: one connected neighbor/dependency group, not a whole-program solver
  or graph rebuild. Consistency is not independent correctness evidence.

## Deferred: `later-model-improvement`

Do not start a new training/model sweep from the current scoped probes.
First obtain independently reviewable, eligible Pascal examples across
projects and fix a held-out-project binary-backed benchmark. Keep legacy
decompiler-C supervision separate from verified Pascal, deduplicate evidence
and retain compiler/platform/contract provenance.

Measure retrieval/constraint benefits separately from adapter gains against
the same base model, tasks and budgets. Report language-model validation
loss separately from accepted recovery outcomes. Only the applicable corpus,
oracle and review gates permit promotion; a tiny training smoke test or a
successful known-slice repair does not establish the requested continual
model improvement.
