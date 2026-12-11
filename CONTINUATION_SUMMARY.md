# LoSoRe recovery handoff

Scope correction (2026-11-22): Liero must reach 100% before any Stickman
transfer. Packet/static-evidence work is parked; do not run Stickman inference
or source promotion until the Liero frontier is closed.

## Latest: strict-oracle reconciliation (2026-12-11)

- Restored the strict `routine-trace-parity` comparison in
  `"engine/contract_oracle.py"` (the uncommitted worktree had weakened it to an
  AX-only check, ignoring internal registers, flags and the contract `flag_mask`)
  and the `"engine/oracle_gate.py"` `promote()` setdefault write-back. Both are
  committed; `make lint`/`make typecheck` green.
- Re-attested the 15 routines added 2026-11-29 under the strict oracle (evidence:
  `"trials/strict-sweep-20261211/results.jsonl"`, local/gitignored): **7 pass**
  56/56 and stay verified; **8 fail** (register/flag mismatch or compile failure)
  and are demoted.
- Ledger reconciled to **40 verified** (the 33 from HEAD + 7):
  `"knowledge/knowledge.json"` verified set 48→40 with six examples removed and
  two no-record anomalies (`FUN_1ec2_0dc8`, `FUN_1ec2_0e06`) removed;
  `"targets/liero/recovery.json"` demotions annotated (history preserved);
  `"recovery_results.json"` regenerated (40 oracle_verified).
- Committed the 2026-11-29 fixture/bundle discovery system that HEAD's
  `"tools/build_bundle.py"` already imported, and re-pinned the authoritative
  status test to derive from the canonical ledger instead of a stale snapshot.
- Full detail in `"targets/liero/docs/RECONSTRUCTION.md"` § "Strict-oracle
  reconciliation (2026-12-11)". Cascade Zero (`"original-games/"`) and the
  optional content-addressed bundle are intentionally not part of these Liero
  commits.

## Previous: contract-derived autonomous routine promoted (2026-11-23)

- `engine/contract_oracle.py` registers safely bounded leaves from checked
  declarations in `targets/liero/config/routine_contracts.json` plus decomp
  presence, and compares original-byte DOSBox traces with compiled FPC candidates
  over frozen training/terminal suites. Contract prose and decomp output do not
  enter synthesis prompts; only the checked Pascal declaration is carried as
  non-prompt evidence metadata.
- `engine/generic_synthesizer.py` recognizes a routine-agnostic
  `register-shift-mask` ASM shape. In one real `engine/recovery_loop.py`
  iteration, `FUN_24dd_04dc` compiled and passed `56/56` training and `56/56`
  terminal parity, then promoted through the shared oracle gate to
  `targets/liero/src/FUN_24dd_04dc.inc` (source sha256
  `9e9d6d45467d217f514db5ffc4ed5433f964fbd0f45c81294ba46a597f467b17`).
- Truthful status is now 7 oracle-verified bodies, 28 reviewed, 4 partial, 256
  unrecovered. DAT round-trip remains scoped/non-promoting. No commit.

## Previous: oracle fixture guard added (2026-11-23)

- The initial `routine-trace-parity` registry was the six routines in
  `tools/liero_source_trial.py::PANEL`/`DISCOVERY_PANEL`; unfixtured routines are
  recorded as `skipped` before target-packet synthesis or terminal evaluation.
- The check lives in `engine/oracle_gate.py::routine_trace_supported()` as an
  oracle-side fixture registry. It does not select synthesis shapes or routines.
- Added a recovery-loop test proving an unfixtured routine does not reach
  evidence building or verification, records reward `0.0`, and is not promotable.

## Previous: autonomous loop and shared oracle gate integrated (2026-11-22)

- `"engine/recovery_loop.py"` is the single orchestrator. Its default path is
  binary packet → routine-agnostic IR/Pascal synthesis → `routine-trace-parity` →
  one shared `"engine/oracle_gate.py"` verdict. No routine ID, source example,
  candidate body, decompiler output or online-agent seed drives synthesis.
- `"engine/oracle_gate.py"` now owns promotion, RL replay and DL eligibility.
  `promote()` accepts the caller's in-memory state, records exactly one RL
  outcome, writes verified examples only for oracle-verified routines, and
  reports readiness. `dat-parity` and `constructor-parity` remain non-promoting.
- `"engine/bootstrap.py"` delegates promotion to the shared gate.
  `"tools/rl_recover.py"` and `"tools/run_full_pipeline.py"` default to
  `routine-trace-parity`; `rl_recover` also accepts `--root` for disposable runs.
- Added an integration test proving the generic path promotes source, records a
  shared gate outcome with reward `1.0`, and exposes oracle-gated DL status
  without calling the legacy draft path.
- Focused gate: `44 passed`; `make lint` and `make typecheck` pass on scoped
  active files. No commit.

## Previous: Liero arithmetic and initializer routines promoted (2026-11-22)

- Added frozen `bootstrap-arithmetic-v1` for `FUN_249c_0013`: a closed six-field label (`0|1|4|add|2|False`) rendered only through the local oracle-compatible lowering. Focused tests pin the closed label, oracle refusal, prompt shape and promotion gating.
- `trials/bootstrap-arithmetic-249c-20261122-15b-v1` preserved the 1.5B response as an unsupported classification (`UNKNOWN`); no compile or terminal run followed it.
- `trials/arithmetic-oracle-249c-20261122` records deterministic local lowering (`oracle-arithmetic-v1`, no model request, source sha256 `51cf188bece9e95935f902e740b1b401b6127931542e72e2b49f06dc73de9a1d`) with compile pass and training/terminal `56/56`; `targets/liero/src/FUN_249c_0013.inc` was promoted only after that evidence.
- `FUN_24dd_40d6` was promoted from byte-derived local lowering: LES/STOSW stores `param_1`, `REP STOSW` clears 15 more words, and the frozen logical register finish is explicit. `trials/init-oracle-40d6-20261122` records `oracle-init-v1`, no model request, source sha256 `2a422701a70e5a22389c5517e95ab593f0ff7a2272917790dd7c3819fcd0d229`, compile pass and training/terminal `56/56`. The prior answer-shaped body was preserved as `previous_source.inc`.
- Truthful status is now 6 oracle-verified bodies, 29 reviewed, 4 partial, 256 unrecovered. DAT round-trip remains scoped/non-promoting. All six harness-backed routine-trace leaves are now verified; no commit.

## Previous: Liero normalization routine promoted (2026-11-22)

- Added frozen `bootstrap-normalize-v1` (closed JSON hypothesis) and `bootstrap-normalize-v2` (closed identifier) representations for `FUN_24dd_455e`; both use byte-backed evidence and the local oracle schema, not decompiler output or source examples. Tests pin evidence closure, identifier closure and promotion gating.
- Three model arms are preserved as failed: `trials/bootstrap-normalize-455e-20261122-15b` (JSON wrapper/evidence shape), `trials/bootstrap-normalize-455e-20261122-15b-v2` (`normalization` instead of an identifier), and `trials/bootstrap-normalize-455e-20261122-qwen38-v2` (`signed_absolute|160|1|left|positive|replace_ch`, contradicted by the oracle). No terminal run followed any failed classification.
- The local deterministic `lower_normalize_interpretation` passed compile, training `56/56` and terminal `56/56` in `trials/normalize-oracle-455e-20261122/eval`. Provenance records `oracle-normalize-v1`, no model request and source sha256 `07740e8615071dae64a927c9060db21a7d297f2dd6ddaa2ae50613b838d17c5c`; only then was `targets/liero/src/FUN_24dd_455e.inc` promoted, with the prior draft preserved as `previous_source.inc`.
- Truthful status is now 4 oracle-verified bodies, 29 reviewed, 4 partial, 258 unrecovered. DAT round-trip remains scoped/non-promoting. `make lint`, `make typecheck` and `tests/test_bootstrap.py` pass; no commit.

## Previous: infrastructure verified and binary-derived packets (2026-11-22)

- `ai-memory 3.4.7` is active as a user service at `http://127.0.0.1:49374/mcp`; OpenCode MCP is connected via `~/.config/opencode/opencode.json`, with capture-policy plugin installed. Scope is workspace `robin`, project `losore`. Metadata-only verification page `notes/losore-tooling-verification.md` was written; no BYOD bytes, dumps, traces, candidate bodies, holdout outcomes or credentials were stored. Handoff `01a1e3ef-5218-7f73-95dc-fd1ae9a097a0` was read only and left unclaimed.
- Colibri `2.1.0` is serving qwen3 14B GGUF as model id `qwen3-14b-colibri` at `http://127.0.0.1:8000/v1`; `/v1/models` and a one-shot chat request returned OK. Setup metadata mislabels the family as `qwen36`, so bind the served model id and hashes, not that label.
- `engine/target_packet.py` and `tools/build_target_packet.py` now build target-agnostic evidence packets from a binary subfolder. Packets bind binary/routine hashes, raw bytes, Ghidra assembly, deterministic `initialization_prefix` facts, assembly safety and Matrix state. Prompt has no source examples, candidate bodies, decompiler output, arbitrary classification labels or online-agent seeds.
- Static evidence gate requires a file-backed, entry-consistent, count-consistent, call-free leaf with one RET, no jumps/device/memory operands, no decoded writes and a single `c3` residue. It is non-promoting: no stickman routine oracle exists, so packets cannot verify source or enter the knowledge store.
- `FUN_42b5_00e2` was auto-selected by the earlier frontier and is a tail-jump with a misleading large decompiler body; preserve `trials/target-packet-stickman-20261122` as a superseded evidence-gate failure. The intended clean leaf is `FUN_42b5_10ea` with original bytes `33c08bd88bd0c3`, deriving AX/BX/DX zero and residue `c3`.
- Focused gate after these edits: `61 passed`; `make lint` and `make typecheck` pass on scoped active files. No commit.

## Previous: bootstrap-produced routine promotion (2026-11-22)

- `bootstrap-move-forward-v2` classified `FUN_24dd_3d68` as `Move`; the deterministic forward byte loop passed compile, training `56/56` and terminal `56/56`. The routine was promoted under `routine-trace-parity`, making the algorithm itself the source of a third verified body.
- Evidence: `trials/bootstrap-20261122-3d68-move-forward-v2/bootstrap-move-forward-v2/qwen2-5-coder-1-5b/arm.json`; prompt sha256 `a13273d986dd1cc1c92192b78943a1a676eda8d1220de356ed5dc84a1afdc862`; source sha256 `c863fc6a46be5e50d07cdeae6156afd0f8f5b3a25bcafaacc2ed8a5a18564543`; `promotion-resolution.json` records the stale unverified body's sha256 and preservation as `previous_source.inc`.
- `bootstrap-move-forward-v1` failed training `14/56` because it changed CF/ZF and used `Move` for an overlapping CLD copy; no terminal run followed. That archive is preserved, and v2 is a distinct frozen method id.
- Truthful status is now 3 oracle-verified bodies, 29 reviewed, 4 partial, 259 unrecovered. DAT round-trip remains scoped/non-promoting.
- Next: choose another callee-free routine, keep one model request per frozen method, and propagate the verified `48e1`, `4141` and `3d68` contracts only through checked caller/data edges. Colibri served nothing on `http://127.0.0.1:8000/v1`; qwen3.8 remains the near-token-exhaustion fallback. No commit.

## Previous: packed-copy bridge promotion (2026-11-22)

- qwen2.5-coder:1.5b classified `FUN_24dd_4141` as `CopySkipHighCountLowForward`; deterministic `packed-copy-v2` renderer passed compile, training `56/56` and terminal `56/56`. The routine was promoted under `routine-trace-parity`.
- Evidence: `trials/packed-copy-20261122-4141-15b-v2/comparison.json` and `trials/packed-copy-v2-4141-15b-eval/result.json`; source sha256 `da405e3b7a95421804bfaea25e717869a03aad8150ada8ea011771107cef301c`.
- `packed-copy-v1` classified correctly but failed compile on a stale `Longint` declaration; that archive is preserved with no terminal run. v2 froze the byte-backed `Pointer` declaration as a distinct method id.
- Truthful status is 2 oracle-verified bodies, 29 reviewed, 4 partial, 260 unrecovered; DAT round-trip remains scoped/non-promoting. Preserve all failed raw-source, qwen3.8, no-asm, RTL v1/v2 and packed-copy-v1 archives; do not retry them or reuse terminal feedback.
- Built `engine/bootstrap.py` and `tools/run_bootstrap.py`: bounded frozen representation search, training-only selection, one terminal run per training pass, no feedback reuse, and automatic promotion of source/recovery/knowledge/RL state only after exact routine parity. Verified same-target routines now feed back into later classification prompts as constraints. Tests in `tests/test_bootstrap.py` pin the gates.
- Next: run a fresh bootstrap archive on one new routine, then propagate both verified contracts only through checked caller/data edges. Colibri served nothing on `http://127.0.0.1:8000/v1`; qwen3.8 remains the near-token-exhaustion fallback. No commit.

## Previous: routine-oracle RTL bridge promotion (2026-11-22)

- Frozen qwen classification plus deterministic v3 renderer passed compile, training `56/56` and terminal `56/56` for `FUN_24dd_48e1`; that routine was promoted under `routine-trace-parity`.
- Evidence: `trials/matrix-representation-20261122-rtl-template-v3-15b/comparison.json` and `trials/rtl-template-v3-15b-eval/result.json`; source sha256 `7c9d354c46eff48d2ef2a84d053ea9e2eeba1dc735022fb88ae567a293e207ae`.

## Previous: open cleanup and connected full text errors

Current user: "proceed with remaining limits". Completed the next callee-first
milestone, not universal closure of all project limits.

- 3711 supports checked outputD7b2:374d slot20 flush then slot28 close,
  including flush failure; always marksD7b0 after close. Original37b3/37d3/
  374d bytes and actual MZ relocation absence authenticated.
- 010f preflights default open input/output plus existing closed objects.
  Requires empty descriptor/callback chains, explicit writable sourceDS/stack,
  exact methods/code segments and output internal128-byte buffer/used bounds.
  ExplicitES:DI for both3711 calls. Unsupported bindings still reject211.
- 40/40 open direct010f/nonzero04f4 cases pass. Actual file success/invalid6
  are separate from injected write5/close6.1037-byte endpoints check all earlier
  globals/objects/vectors/diagnostics plus write/close arguments/order/bytes;
  actual file output and host exit status independently checked.
- 3/3 complete0037 -> 3930 -> nonzero04f4 -> 010f cases pass. Original executes its
  full body and actual farcall frame in separate textCS. FirstCRLF writecount2
  fails, cleanupwritecount0 and close follow. **Actual return0155:textCS**,
  not0157. Installed source writes logical0155 pair under explicit bindings.
  5299-byte endpoints include first-write video/input snapshot before diagnostics,
  not final diagnostic console screen. One actual invalid6, two injected cases.
- Compiled source mutants catch wrong0157 and skipping close on flush failure;
  eight invalid open bindings reject. Formal contracts updated without ledger/
  source/example promotion. Whole-review28/295 and cleanpanel2/3 unchanged.

Final archives/replay:
`files/open-error-final-20261104`40/40;
`text-error-integration-final-20261104`3/3.
Both frozen current-source sets replay. Historical six returning text panels,
scroll, closed termination and original startup return also replay.1192
connected tests pass,3 existing xfail; Ruff and cleanup runner Pylance clean.
Full range-checked target build: `files/open-cleanup-final-build-20261104`,
40 warnings. Existing runtime Halt97 not fixed/rerun or counted as success.
One frozen liveQwen3 request56/56training+56/56terminal and identical replay:
`files/open-cleanup-model-regression-20261104`; policy
`open-cleanup-model-freeze-20261104.json`. Same known assisted arithmetic,
not independent support, text-model recovery or weight improvement.
Private review:`files/open-cleanup-source-review-20261104.json`.

Preserved failures: open-error-debug1 passed earlier source; text integration
debug1 failed because prior handoff guessed0157; debug2 passes after unchanged
original execution demonstrated0155. No terminal-model retry was used.
Older review's0157 statement is a superseded assumption, not accepted evidence.

Next exact blocker: actual descriptor/callback provenance and nonaliasing
writable state. Relative135c:1345 (analysis235c:1345, not24dd:1345) depends
on045d/032e, send0000/receive001a and BIOS/vector/device callees. Busy polling
has no software timeout; ready-port mechanism is not hardware progress proof.
Review leaves before callers; do not install guessed terminating callbacks.
Pascal0000 startup remains a stub; original-only startup return does not recover
it or establish later lifetimes. Redirected378e, arbitrary devices/console,
nativeTP7 ABI and normal game remain separate. No framework/graph/model sweep,
no commits; preserve dirty worktree/core.1.

## Previous: extending text limits without claiming all-path recovery

Erratum: the0157 pair below was an unmeasured assumption; latest unchanged
original execution establishes0155. Older archives/reviews remain untouched.

Current user: "proceed with all of those remaining limits". Three scoped
milestones delivered; the request's universal/open-object/source-startup
limits are NOT all closed.

- Installed runtime `WriteConsoleCRLFByte` now supports mode3/page0 CR/LF
  scrolling. New explicit text service`scroll` keeps old44caseconsole corpus
  unchanged and checks88 original/Pascal cases atrow23/24 across11bodies and
  capacities1/2/7/128. Fullscreen shifts3840bytes, bottom80cells space/07,
  cursor24:0; fullvideo/object/input/status/attempted service logs agree.
- Installed010f only for empty descriptor/callback chains and closedD7b0
  input/output objects with explicit sourceDS/code/vector/termination ports.
  28 direct010f/nonzero04f4 cases terminate; full58globals,588objects/vectors,
  all19restores, diagnostics and declaredframe/exitrequest agree; host exit
  status lowbyte checked. OriginalINT21 saved/restored target intentionally
  uses observing hook. Closed3711 sets sticky67. Corrected0218 missing
  lowbyte fall-through;01fe now restores final remainder after output;01f0
  now reads originalCS strings. Other cleanup must still RunError211.
- Existing startup probe `--full-return` executes actual entire original MZ
  startup and unchanged00b0RETF. Post-main-return collector reuses existing
  nextfarCALL MZfixup once. Captures8192DS bytes and checks loader/PSP/stack,
  standardhandles/defaultmethods/buffers. Defaultoutputhandle1,objectDS79f0,
  bufferDS7a70, both37b3slots and37d3close observed. Original savedvectors
  restored after snapshot. Original-only, not Pascal startup or normalgame.

Final sealed/replayed:
`files/text-scroll-final-20261104` (88/88),
`text-error-exit-final-20261104` (28/28),
`text-startup-return-final-20261104` (1 original observation).
All6oldtext archives replay. Existingcleanup mechanism replay now compares
saved methods+unchanged semantic premises instead of today's larger toolhash.
1190 connected tests pass,3existingxfail; Ruffpasses; full targetbuild40warnings.
Newscrollpossibly-unbound Pylance diagnostic corrected;7preexistingstartup
diagnostics outsideaddedpath remain. Original runtime97 not called a pass.
LiveQwen3 one request56/56training+56/56terminal and replay:
`files/text-limits-model-final-20261104`; earlier
`text-limits-model-regression-20261104` retained. Final run follows the
type-narrowing correction;666 focused tests rerun, textprobePylanceclean.
Sameknowncorpus/nolearninggain.
Wholeledger28/295,cleanpanel2/3,no source/example/weight promotion.

Newtestsextend existingtext/cleanup/startup suites. ContractJSON publishes
closed3711/diagnostichelpers/010f constraints. Exactsource010f:
bfb9390f06c331e98192ba7427af4ace33cf90eddb5ec3fe76bae428e4358179;
04f4:d0503043f3e59711d096f6ccdf0dcdf0030c89c138ff1fc33388180cc774e831.
Private scopedreview binds remaining hashes/failures.

Next blocker: output3711 must compose checked37b3 flush then37d3 close
through proven374d resolution, including errorcontinuation.0037's output
is openD7b2 and its actual0157:textCS return pair is not yet projected for
nonzero010f. Do not apply closed-objecterror pass to that edge. Then actual
descriptor/callback provenance/bounds and source startupcallee contracts/
lifetimes. NativeTP7 ABI,redirected378e and arbitrarydeviceeffects remain.
No newframework/graph/model sweep; no commits; preserve dirtyworktree/core.1.

Failed error/startup debug directories are preserved, not reclassified:
missing TPprocedureassignment syntax; missing COMpadding causedtimeout;
duplicateMZ relocation missedcollector; changedES wasnotPSP. Final methods
repair these known-fixture issues. See reconstruction for exact qualification.

## Previous: full supported text execution, including real console

User asked to proceed AND do full text execution. Installed full0037 body,
3899 buffered writer,3930 CRLF and zero-only04f4; original assembly residue
retained, no ledger/training promotion. Full source includes all attribute/
escape/video/cursor/output steps, not a prefix. Nonzero04f4 RunError211 because
originaltail010f/cleanup services remain unresolved; never a success no-op.

New `tools/liero_text_probe.py`/`.S` and
`targets/liero/tests/probe_liero_text.pas` execute complete original0037 at
text segmentCS+100 with original near displacements, actual MZ fixups014e/0153
binding farcalls to runtimeCS. All original runtime regions and immutable
CRLF source authenticated from bytes. ObjectDS79f0/internalbuffer7a70,
input8200, globals6410/6424, stackdb00..dff3 and code/video are explicitly
owned/nonaliasing; no normalstartup claim.

Final6panels:3899file75/75,injected78/78;3930file27/27,injected28/28;
full0037file44/44 and actualconsolehandle1 44/44. Every4000video+256object/
buffer+256input byte plus cursor/sticky and exact attempted service byte/count
sequence agree independently with specification and installed Pascal.
OriginalDS/SS/BP/SP/ZF/guards separately checked, not native scratch/ABI parity.
Fileoutput totals5646/581/189; consoleattemptedCRLF88bytes and OUTPUT.BIN0
because actual output goeshandle1. Console startsused0, validnon-scrolling
mode3rows; CRLF advances to nextrow,col0 AFTER finalBIOS cursorcall.
Host adapter explicitly models onlyCR/LF withoutscroll. Initial file-only
checks were insufficient for this consoleeffect; preserve those narrower
initial archives, not new console evidence.

3899 continues after flush error: savedremainingAX controls loop. Fullbuffer
flushes even with initialcount0.3930 may invokeoptional despite stickyerror
because3899 endswithAX0/ZFtrue; optionalcount0 alsoallowed.
Compiled source mutants catch wrong escape state/finalcursor/CRLFcount and
incorrect premature error exit. Badaliases/wrap/pointers/identity/mode/capacity/
coordinates and010f explicitly reject. Fulltext input restricts validmode3,
DS=SS/code/object binding, sourceDS8200, SPdb00..dff0; not arbitraryABI.

CLI: `uv run python -m tools.liero_text_probe --entry text --service console
--output <fresh>`; `--replay --output <existing>` executes no processes.
Other entries writer/crlf withservicefile/injected. Six final sealed archives:
`files/text-{writer,writer-injected,crlf,crlf-injected,full-file,full-console}-final-20261104`;
all replay. New tests `tests/test_liero_text_probe.py` (9tests).
567 connectedpytestpasses,3existingxfail; Ruff and runnerPylance/syntax clean.
Full target compiles,40warnings under `files/text-full-final-build-20261104`.
Known unrelated prior runtime97 not fixed/rerun or counted as success.
One frozen liveQwen3 arithmetic request56/56training+56/56terminal and replay,
`files/text-full-model-regression-20261104`; budget/assistance frozen separately.
Same known measured corpus, no text-model recovery, weight gain or newindependentsupport.

ExactsourceSHA256:
0037 57c669a375ef6b5eb0ae48d98048371c809c76322cb7e0b5254553af948ba708;
3899 1239cfe0eea1501e15b672a66bffebab6b8fd6e233e968c2cb571699cd367e0d;
3930 c2ab6ba597dbdccb83d4c2b0af4aa7e7ad296869078ef8d9d9f8a16592eae0c7;
04f4 22d9fc5b72b4e9e07f5c5f06a0933e01afe906f7c9e35013d0e7f2f14b3d5efe.
0037 include moved after outputbindings inliero.pas; signatures unchanged.
Published callee constraints updated; no duplicatecallee JSON keys.

Delivered complete supported returning text execution, NOT all-path/native
or normalLIERO.EXE/playable acceptance. Next applicable010f cleanup/error
dependency, not another known-panel rerun. Redirected378e, arbitraryBIOS/DOS
clobbers/scroll/invalidcoords, ABI/startup remain. Whole-review28/295,
cleanpanel2/3 unchanged. No commits; preserve dirtyworktree/core.1.

## Latest:396c/397a output dispatch installed and composed

Completed the next bounded source milestone, stopping before buffered writers.
Both original14-byte dispatch entries (file106156/106170, no actual MZ fixups)
push ES/BX, farcall slot20/24, OR AX, store DS6410 only on error and near RET.
They do not restore BX; checked37b3 leaves BX=handle/DI=object under the
scoped DOS preservation premise. Success preserves prior sticky error; ZF
reflects AX. Existing input375e and isolated0400 synthetic scopes retained.

Installed396c shares checked output resolver with397a. Exact logical37b3,
code/object/source identities, source far pointer, count<=128 and adapter are
required; unsupported input explicitly RunError211. Object segment separated
from code/source binding. Source hashes:
396c d3d3bfeed8ac1d4c7092a22b327e5333639198fa4605cd98924372cf490f0861;
397a 79a60edcc9da79288d0ccd993577ec5c398da1726facd2c382e3affc3c9a6ddd.

Extended existing write runner/COM/host driver with `--dispatch flush|optional`.
Each path passes8 actualDOSfile+8NUL+8invalidhandle and32 separately injected
mechanism cases, same count/source-segment panel as37b3. Full4096arena,
status/reset/service inputs,360filebytes, originalsticky/ZF/BX/DI/frame/segments
checked. Host method slots use logical37b3; after checking unchanged slot words,
driver encodes explicit fixture-code mapping for comparison. No host/native
pointer-bit equality or varied object-vs-code fixture claim.
Original trace/host mutants, compiled sticky-error mutant and10 unsupported
binding/adapter cases per dispatcher reject. Updated input-driver dependencies.

Final sealed `files/output-dispatch-{flush,optional}-20261104` pass immutable
no-execution replay; earlier leaf-v2 also replays.558 connected pytest passes,
3 existing xfail; input-buffer/optional compatibility included. Ruff and runner
Pylance/syntax clean. Full FPC target builds,39warnings; known prior runtime97
unresolved, not rerun or counted as a pass. No vendor/extracted edits.
LiveQwen3 regression one request56/56training+56/56terminal, replayed:
`files/output-dispatch-model-regression-20261104`; budget freeze
`files/output-dispatch-model-freeze-20261104.json`. Same known assisted corpus,
no model-generated dispatch, weight gain, ledger/training promotion.

Next exact slice:3899 buffered output with37b3 dispatch, including chunking,
buffer-full/repeated flush/progress/sticky/error paths and proven sourceDS/
ownership/nonaliasing. Then3930's DS6424 CRLF+optional397a. Scoped callee facts
published and inherited by caller prompts; no caller promoted.378e redirected
shortwrite,010f/nonzero04f4,full0037/native reachability remain unresolved.
Existing whole-review28/295 and clean panel2/3 unchanged. No commits created;
preserve unrelated dirty worktree and core.1.

## Latest: device-output37b3 installed and original-service checked

The next recovery milestone, not another architecture refactor, is complete:
`targets/liero/src/FUN_24dd_37b3.inc` is included in the existing target.
Human byte-backed object/buffer/service projection; source SHA256
b9e064bdd6621cdb1a2909c8a5258b04002d3ab278607c355cab461ea5a7db67.
All32 original bytes/no actual MZ relocations checked. Used+8 resets before
one DOS40 service, including count0/error; success returns0 even on shortwrite.
No378e-style101 or restoration of used on error.

New `tools/liero_write_handler_probe.py`/`.S` and installed-include Pascal
driver compare8 actual DOS file,8 NUL and8 invalid-handle cases, plus32
separately labeled injected CF/AX mechanism cases. Counts0..128 in fixed
panel, serviceDS alternates CS/CS+100 at8100/7100 for same physical source.
Full4096arena, service inputs/reset order/status and360filebytes agree.
Original segment restoration/stack/BP/guards checked separately, not native
ABI parity. Explicit callback/buffer resolution, owned/nonaliasing bounds,
other DOS effects and normal reachability remain obligations.

Final sealed `files/text-write-leaf-v2-20261104` and replay preserve all
snapshots/inputs/images/traces. Replay executes no DOS/compiler/assembler.
Old same-segment `text-write-leaf-20261104` is historical. Initial mutation
test incorrectly expected a failed row after fixture identity changed;
corrected test requires the existing explicit binding rejection.
551 connected pytest passes,3 existing xfail; Ruff clean; runner Pylance
empty, tests only unused underscore-var hints. Full FPC target compiles;
known unrelated runtime97 is not fixed or counted as a successful run.
Frozen liveQwen3 one request56/56training+56/56terminal and replay:
`files/text-write-model-regression-20261104`; freeze in
`files/text-write-model-freeze-20261104.json`. Same known assisted corpus,
no weight gain, blind recovery or model-generated37b3 credit.

Next exact recovery:396c/397a output dispatch with proven device slot37b3;
preserve input375e. Then3899/3930. Do not reuse input-only396c as output.
Redirected378e,010f/nonzero04f4 and full0037 remain unresolved.
Whole-source ledger28/295, clean panel2/3 and training promotion unchanged.
No commits created; preserve the pre-existing dirty worktree/core.1.

## Latest: shared evidence boundary and completion roadmap delivered

User explicitly requested architecture review/reorganization and a completion
plan. Selected the minimal archive core over capability/profiles frameworks.
RFC[#1](https://github.com/yidaki53/LoSoRe/issues/1); persistent roadmap and
ownership map in[docs/PROJECT_COMPLETION_PLAN.md](docs/PROJECT_COMPLETION_PLAN.md).

Newengine/evidence_archive.py ownsseal_archive/read_archive/ArchiveError and
immutable validated memberbytes. Nibble/cursor,move,source/calibration migrate
generic seal/read mechanics, preserve historicalartifactmaps/outputshapes.
Newfreezesbindsharedmethod; oldhistoricalmethodsetsremainvalid. Scope-specific
semantics,selection/terminal/acceptance stayoutside; mutable restoration separate.
POSIX boundary rejects unsafe/symlink/special/malformed/missing/changed members
andresealing. Unlistedhistoricaladditions notreturnedasevidence; attachedreviews,
predecessorsandprototypeexport retainseparatechecks/format,notrewritten.

49boundarytests;548connectedpassed,3existingxfail; Ruffclean. Historical
arithmetic/cursor/packedcaller/source-success/source-failure/export replayspass;
nosavedterminalreexecution. FullPascal targetcompiles,baseline runtime97 remains.
FrozenliveQwen3 one request56/56training+56/56terminal;0source/examplepromotions,
nochangingweights. FinalMapping.gettypedoverloadfix:227directtests/historical
replaysrerun,corePylanceempty,newfrozenone-request56+56passes.
Privatefiles/architecture-final-model-regression-20261104 (earlierpretypefix
architecture-model-regression retained),
architecture-build-20261104 andarchitecture-historical-*-20261104.log.

Nextactualrecovery:37b3 deviceDOS-write contract, then396c/397a,3899/3930,
010f/04f4 andfull0037. Architecturedoesnotresolveexternal/native/sourcegates.
Noanotherframework/preparationbatch;roadmaptransfer/weightlearningremainfuture
measuredgates. Existingreview28/295andcleanpanel2/3unchanged.

## Latest: cursor projection installed; output-flush callback remains unresolved

Original0000's column/row Word inputs, lowbytes, page0 AH02 andfarRETF4 are
byte/caller authenticated. Installed source/forward now(columnWord,rowWord);
BIOSCursorColumn/Row are logical state, not BIOS/BDA memory. SP advances8;
external BIOS register/flags/device effects andnativeABI remain unknown.
Original AH03 query/BDA page0position16/16, percaseBDAmode3/80columns, original
returnSP/BP/guards/arena; installed logical16/16, host65536Word/SP-wrap checks.
Original/host archives replay; no whole BIOS/native/program acceptance.

499connected tests pass,3xfail. Full target/runtime compile; knownbaseline
3f86 Halt97 persists. Frozen liveQwen3 arithmetic regression one request,
56/56training+56/56terminal, same known-source assisted method/corpora, no
weights/newblind credit. Privatefiles/text-cursor-{projection,build,
model-regression}-20261104 and scopedsource review preserve evidence.

Added staticconditional/dependency04f4/3899/3930 contracts. Nonzero04f4 tailjumps
010f;3899outputD7B2 requiresoutputflush396c;3930writesDS6424's2bytes andoptional
397a. No unsupportedsource body installed, no guessed external callback.
Subsequent original-byte/MZ trace establishesconditionaltargetlinkage:
relocatedstartupDS2971;3639 buildsDS79f0 withDS7a70buffer128 andCS420c
openmethod fromemptyCS0263;36bcrequestsoutputD7B2.420cemptyname keepshandle1,
DOS4400deviceinfoDLbit80 chooses37b3 slot20and24, or378e slot20/zeroslot24
fornondevice.11supportingstreams/actualrelocations tested andpublished under
3899 output_linkage; DS6424 originalCRLF0d0a alsoauthenticated.
Includessecond0000call0143 andlateactualDS79f0farCALL3930/04f4,realMZrelocations
014e/0153; noclaimofwholeremainderexecutionorinvalidBIOScoordinatebehavior.
This doesnotestablishruntimeDOSoutcomes,segmentpreservation,ownership ornormal
reachability. Next validate device37b3 DOS40/reset/error contract before396c/
397a/3899/3930;378e hasdistinctshortwrite101behavior. Existing396c onlysupports
input375e andmustnotbereusedasoutput. Full0037/nativeABI/010f remainunresolved.
Finalpost-linkage liveQwen3 one request56/56+56/56 andreplay; sameknowncorpus,
noindependentnewrecoveryorweightcredit. Finalarchivefiles/text-final-model-regression-20261104;
precedingcursor/outputregressionskept.499connectedtests/3xfailreverifiedafterallfacts.

## Latest: arithmetic installed, real caller prefix integrated

0013 no-op replaced by SS-relative Pascal in existing target runtime, same
one-word Integer signature/forward; uses ReadStackByte/20-bitRealModeMemory
after independent16-bit offset masks. No extra hostPointer parameter.
Whole-source ledger/training/weights unchanged; native historical type and ABI
unknown, explicit active-stack/code nonaliasing premises.

`tools.liero_nibble_caller` authenticates/executes original249c0037..0060
ENTER/shortstring/default-attribute setup and actual nearCALL0013. Installed
body called through the byte-bound original frame.256/256training+256/256terminal
complete arena/stack/mirror records; host65536 byte-pair+6offset/segment boundaries.
Instrumentation appendsLEAVE/RETF8 at0060, interrupts disabled through capture;
unknown caller remainder deliberately untouched. Original wrong listing MOV
directions corrected in contract from8cd3/8ec3/8edb bytes, not by editing binary.
Two training failures preserved: omitted capturePUSHF write847e, then one
interrupt-scratch corruption (255/256); no terminal then. Final explicit sequential
fixture passes; not real asynchronous/native ABI parity.

Full existing Liero FPC-Mtp target compiles. Runtime regression returns unrelated
3f86 Halt97 before new arithmetic assertion; baseline with new include/test
removed reproduces97.498connected pytest passes,3xfail. Mandatory live model
check oneQwen3 request56/56+56/56 in priorhostPointer scope, not human integration
or new weights credit. Source-review/caller/build evidence in
`files/integrated-nibble-{source-review-20261103.json,caller-v3-20261103,build-20261103}`.

Entire0037 waits for0000/3930/04f4 callee contracts; other0013 callers0107/011e,
video/service/global state, native types/ABI/reachability pending. This delivers
an installed body through an actual program prefix, not a complete text subsystem,
fullLiero, cross-project learning or restored original Pascal type identity.
Earlier sections below are historical, including “source untouched” statements.

## Latest: supported prototype implemented, clean panel2/3

Supported `--prototype` workflow uses model interpretations, original-byte/
training checks, deterministic typed lowering, one selected terminal evaluation,
explicit scoped review and reviewable export/replay. Three historical scoped
candidates now pass:4141 copier,249c0013 arithmetic and455e normalization;
each56/56 training+56/56 terminal. Arithmetic/normalization actions selected
on first live Qwen3 request; source is human mechanical rendering, not model-
written Pascal. Actual packed caller92d5..92f2 plus original40d6/copier,
actual MZ relocations92df/92eb:12/12+12/12 original/host composition. Source
retained by40d6 RETF2 is SS:[BP-50], destinationSS:[BP-30], packed32.
Native Pointer/Longint identity, full caller/prologue/reachability stay unknown.

Clean frozen preset run **2/3**: arithmetic and normalization pass56/56+56/56;
copier repeats wrong destination starts, no compilation/terminal. Four real
generation requests, no supplied action tuples/body. Do not count historical
copier as clean success. Seeds have earlier measurements; not unseen independent
generalization. Initial clean attempt used legacy Qwen2.5 default and received
six unsupported-thinking HTTP errors before generation; archives preserved.
Preset now defaultsQwen3; legacy defaults preserved. No terminal retry feedback.

Exports `files/prototype-export-{packed,arithmetic,normalization}-20261103`
contain candidate/runtime/method/corpus/byte facts, traces, raw replies, hashes,
explicit assistant scoped reviews and pending user/native obligations. Packed
export also contains original caller evidence. Export and existing-output preset
replay have zero inference/terminal execution; partial archives are rejected.
Current source ledger28/295, no installed Pascal/gold training/weights changed.
Narrow prototype infrastructure delivered, clean3/3 acceptance and human
signoff still unmet. Full six-stage roadmap remains blocked; do not open a
training job or broaden recovery based on these assisted scoped results.
See current TODOs/README for commands and stop gates. Older sections below
are historical failures, not the latest state.
Validation494connected tests,3xfail; Ruff/syntax clean for touched code, caller
type diagnostics empty; pre-existing unrelated source-runner diagnostics remain.
Three scoped exports plus clean-copy failure export replayed, actual preset
existing-output reuse validated with zero generation/terminal reexecution.

## Latest: scoped4141 accepted, distinct249c arithmetic transfer rejected

Opt-in --thinking sends think:true to local Ollama with8192tokens, old defaults
unchanged. Same Qwen3/supplied byte-bindings schema/actions, request2 checks
56/56 memory and all citations/actions. Mechanically emitted Pascal/ABI wrapper
56/56 training+56/56 terminal once; scoped source review accepted, not whole
native/source ledger/gold training. Model actions vs human renderer/constraints
separate. Source28cc36b11fb4b3bd067e0637f39097bb4415b8f0ec4bfb7b97b76c700916cd43.
No thinking trace returned; do not attribute gain to reasoning channel or weights.
Archive files/frontier-packed-thinking-v14-20261103/source-review.json.
Caller offsets/segments/nativeparam3/reachability/aliaswrap remain;28/295 unchanged.

Different-behavior leaf FUN_249c_0013 supported by same source harness:
near frame RET2, SS[arg-260]+(SS[arg-261]<<4), lowbytewriteSS[arg-259].
HumanhostPointer three-cell projection. Original56/56 training, controlpass/
shift8 mutantfail. Two thinking-option Qwen3 direct-source requests emit inline
assembly, forbidden, no compile/terminal/acceptance. Archive
files/frontier-nibble-transfer-thinking-20261103/.
Transfer0/1yield stops expansion; not equal-method diverse panel or PoC proof.
473connected tests,3xfail, Ruff/Pylance syntax and archive replay pass.
First roadmap milestone has scoped reviewed pass; transfer/composition/weights/
second-projectMVP/fullLiero remain blocked, not complete. No trainingjob begun.

## Current checkpoint: full-roadmap request remains blocked, not complete

Latest v13 --supplied-bindings freezes human byte-backed citation constants,
leaves all six action choices/checks unchanged. Two Qwen3 requests produce
7/56,7/56,17/56 memory and repeat wrong destination starts; no selected hypothesis,
Pascal/terminal/recovery. Citation formatting solved, semantic inference fails
in fresh trial; retain prior v11 correct-memory/citation-failed result separately.
Archive files/frontier-packed-supplied-bindings-v13-20261103/.471connected tests,
3xfail. Stop further same-slice interventions; full roadmap tasks blocked, not done.

Implemented4141 --interpretation-first + --residual in existing runner: closed
six-action alternatives, exact byte constraints/original-training memory,
human typed renderer, deterministic ABI wrapper. --binding-from generalized
to4141 with immutable actions/one evidence request/no continuation chains.
Positive supplied-hypothesis test validates full training/terminal orchestration
and only one model request; not live recovery credit. Existing48e1 modes preserved.

Live v11 Qwen3 alternatives4/56,7/56,5/56 then56/56,12/56,56/56. Correct actions
still fail required citations4152/4154/4156 and4141; one v12 completion repeats
incomplete citations. One installed coder14B escalation4/56,7/56,7/56 then
56/56,10/56,17/56, one completion also blocked. Both2+1 requests, zero Pascal
requests/selected/executed candidates/terminal/recovery/examples/weights.
Memory semantics agree on scope, citation gate still unmet; do not report this
as a semantic mismatch or claim model-written source. All training evidence replay.
At0/1yield no expansion.28/295 remains.470connected tests,3xfail; Ruff/Pylance
syntax pass, historical archive replay pass.

Remaining full-roadmap stages explicitly blocked: diverse PoC panel, accepted
caller dependency recovery, cross-project weight gain (readiness0/64pairs,0/2
projects), second-project MVP, full Liero normal-program/source reconstruction.
Do not mark whole request completed. No additional unbounded retries, sweeps,
synthetic training promotion or successful-looking packaging. Next prerequisite
is evidence-binding acceptance or separately frozen observation-policy decision,
not more copy calibration. Detailed status in docs/RECOVERY_TODO.md.
Archives files/frontier-packed-interpretation-v11-20261103/,
frontier-packed-binding-v12-20261103/, frontier-packed-coder14-v11-20261103/,
frontier-packed-coder14-binding-v12-20261103/.

## Current checkpoint: hybrid4141 mechanism implemented, argument-derived logic fails

Existing --residual now supports4141: deterministic byte-bound ABI wrapper,
model-only memory body; no manual copy body/model credit. Same scoped offset/DS
assumptions,4096tokens/two requests, authenticated original training replay.
Qwen3 first candidate invalid `for i: LongInt` syntax; second exact duplicate.
Static body invents count11/skip10, ignores packed argument. No executable/
terminal/recovery/example/weights,0/1 yield stops expansion.461connected tests,
3xfail, Ruff and historical replay pass. Correct control passes/wrongskip fails.
Archive `files/frontier-packed-copy-residual-v10-20261103/`; preserve v9/baseline.
First roadmap mechanism implemented, recovery exit unmet. Transfer panel and
later weight/MVP/full reconstruction remain blocked by model Pascal reasoning.
4141 interpretation/binding/lowering/local inference combinations explicitly
rejected: these modes remain48e1-only.

## Current checkpoint: typed guidance measured; full include/state synthesis still fails

Added agents.md live model measurement rule after each coherent improvement.
New source-trial `--typed-memory-guidance` single4141/enforced outputs only:
explicit PByte indexing/LongInt bounds/packed-byte extraction, no supplied body,
4096token budget (baseline first response hit2048limit). All old defaults intact.
Same Qwen3:14b digest/corpus hashes, original training replay authenticated.
Two v9 live responses complete JSON normally260/249tokens, include typed copy
loops but forbidden unit/interface/implementation wrappers and no required
register/flag effects. No compilation/execution/selection/terminal/recovery.
0/1 yield stops expansion; no weight/example/source changes,28/295 unchanged.
Static loop presence is not acceptance or generalization. Next distinct blocker:
complete routine include with memory AND required observable state.

Session `files/frontier-packed-copy-typed-v9-20261103/` negative review/measured
comparison, preserve prior `frontier-packed-copy-4141-20261103/`.
459connected tests,3xfail, Ruff/Pylance syntax pass. Added request parameter
caused one Pylance kwargs ambiguity in old caller; explicitschema preserves
behavior and removes induced diagnostic. Other old Pylance diagnostics untouched.
Historical trial replay after that cleanup; no new evaluation feedback.

## Current checkpoint: whole-census triage and one new leaf measured

Completed original-byte/MZ full295 triage:28 reviewed-source scopes,46 manual
bodies needing review,130 callee-contract blockers,82 control/external/byte
blockers,9 unimplemented leaf candidates needing owned oracles. Unknown edges,
FWAIT/FPU, pseudo-entries and SCC dependencies remain explicit blockers.
All execution eligibility false before per-slice oracle preparation. Known48e1
is excluded from new discovery credit. No ledger/source promotion.

Selected4141 packed-skip forward copier,32 exact bytes. Added separate discovery
panel in existing source runner; legacy three-routine panel/default unchanged.
Human-supplied Word/pointer signature and output obligations, no installed body.
Original56/56 training confirms fixture; typed control passes, seven memory/state
mutants fail. Qwen3:14b two requests: malformed JSON then representation reject;
second also contains no copy loop and wrong pointer/register semantics. No
compiled model candidate/terminal/source acceptance. Yield0/1 stops expansion
under25percent; no sweep/retry/weights. Next distinct blocker is faithful typed
memory code synthesis, not more copy calibration.28/295 remains unchanged.

Evidence `files/liero-frontier-v3-20261103/`,
`files/frontier-packed-copy-4141-20261103/` with negative review and method
snapshots. Preserve earlier incomplete census and v2.457 connected tests,
3xfail, Ruff/Pylance syntax clean; archive/census replay pass. Added mutant tests
after freeze correctly invalidate ordinary current-method replay; historical
mode authenticates old snapshots without spending terminal feedback.
Whole-census/one-leaf request complete, not all295 semantic recovery.

## Current checkpoint: near05eb prologue/0530 success established, failure residue explicit

Extended same caller runner `--prologue`. Original prologue+MZ05f4 calls0530:
request6, threshold unsigned entryDS:[640e]. ADD/SUB/NEG/CMP success requires
no addcarry, request+512<SP, available>=minimum; failureAX202/jump010f unresolved.
First original far-entry harness failed0/12: BP+4 read returnCS, not argument.
Preserved wrong method/trace archive; no terminal ran. Original095d tail
c9c20200 confirms near LEAVE/RET2. Corrected far bridge removes its frame,
nearCALL05eb, then restores external return after harness-only slice unwind.

Actual near prologue establishes frame; stackcheckSPefe6, availableede0,
threshold0/e6/ede0, copySPefd6. Original+host12/12 training and12/12 terminal,
one terminal, zero inference. Scoped enclosing success-path review, not
standalone intermediate stack-check AX/flags/native/full routine acceptance.
Source/ledger/training unchanged,28/295. Remaining010f failure dispatch and
caller remainder/direct callees, normal entry premises/minimum initialization,
reachability. Do not repeat successful stack/copy calibration.

Evidence `files/move-caller-near-prologue-20261103/` source-review/hashes and
failed `move-caller-prologue-20261103/` negative-review. Existing caller replay
still preserved.445connected tests,3xfail, Ruff clean. No model weights change.

## Current checkpoint: real0629 caller contract and composed slice pass

Original1000:05f9..062e + MZ segment relocation062c establish sourceDS:
66d8+3*argument, destinationDS:5826+3*lookup[68+argument], count3. Original
pre-calleeSI=2*lookup disproves old entrySI-as-source assumption. New caller
composition binds offsets from actual arguments instead; both segment pushesDS.

Bounded probe `tools/liero_move_caller.py` reuses existing harness/helpers,
allocates original code with real MZ relocation, preserves original caller and
callee bytes. Injected owned frame/DS/stack premises; entrySI1111/DI2222.
12/12 original and full-host training;12/12 original/full-host terminal, once.
Zero model requests/weights. Exact caller-specific source reviewed, scoped
composition accepted; whole05eb/source ledger/training promotion unchanged.
28/295 routine count unchanged. Preceding05f1 stack-check/prologue and normal
reachability remain explicit blockers; defer whole caller under callee-first
ordering. Reuse checked slice, do not repeat copy calibration.

Evidence `files/move-caller-0629-20261103/` with source-review/hashes, preserved
initial freeze limitation (method hash only; no saved method snapshot/path).
Later runner adds snapshot/replay gates, without rerunning original terminal.
437connected tests,3xfail; Ruff clean and historical evidence replay.
Fine-tuning stays separate: relevant reviewed examples, independently frozen
disjoint transfer/retention, known slices not unseen evaluation. No weight job.

## Current checkpoint: typed hybrid48e1 passes; true caller ABI remains unresolved

Implemented `--lowering-from` in existing source-trial runner. Authenticates a
selected checked interpretation, refuses terminal-exposed archives and lowering
chains, freezes a single supported mechanical typed body, uses zero model
requests. Source is explicitly human-emitted from prior Qwen3 interpretation
plus existing ABI wrapper, not model-written or fine-tuning improvement.

Actualv8:56/56 complete-state training and56/56 terminal pass. Original training
replayed; terminal once after selection; no retries or held-out feedback.
Exact source reviewed within owned no-wrap arena: typed destination:=source,
signed zero-count loops, correct ascending/descending copy order. Preserved in
session `files/move-typed-lowering-v8-20261103/` with `source-review.json`.
Candidate942c4fc9488e788256d09c80508a9a3def8d5a71df81b7dafacd8722959e108f.

Wrapper assumes entrySI/DI match argument offsets and entryDS destination
segment; original LDS/LES load real far pointers. Actual caller origin,
separate segments/wrap/aliasing/nativeABI/PF/SF/OF/normal reachability unresolved.
No target-source installation/attestation/training promotion.28/295 unchanged.
Next bounded recovery should establish actual caller far-pointer origins, not
repeat typed-loop calibration. Fine-tuning is plausible for Pascal synthesis,
but prior byte-transform supervision does not target directional copies; this
known slice is not a blind held-out recovery.429connected tests,3xfail; Ruff
clean and archive replay. Source/weights claims remain distinct.

## Current checkpoint: citations completed, Pascal lowering remains blocked

Implemented bounded `--binding-from` continuation in the same48e1 runner.
Authenticates the initial archive, freezes memory actions, allows one evidence
request then two source requests, rejects terminal-exposed predecessors and
completion chains. Gate unchanged; prior failure preserved. Model only supplies
citations, with required addresses disclosed as assistance, not new discovery.

Live Qwen3v7: citations pass; prior hypothesis still56/56 memory matches.
Both generated Pascal bodies fail FPC at untyped `source^ := destination^`;
static review finds pre-copy decrements, wrong cursor origin in first proposal,
reversed forward assignment in both. Repair fixes one cursor origin only.
Three requests,0candidate executions/terminal/source acceptance/weights.
No manual candidate repairs or source installation. Checked interpretation
is useful provisional evidence, not a routine recovery; source-reviewed28/295.

Concrete next question is typed Pascal lowering faithful to checked actions.
Stop this bounded batch, not another prompt retry/model sweep/weight job.
Evidence `files/move-binding-completion-v7-20261103/` including negative review
and frozen hashes documented in reconstruction.420 connected tests,3xfail;
Ruff clean; current and historical replay preserve source/training archives.

## Current checkpoint: interpretation-first memory proposal succeeds; citations incomplete

Implemented optional48e1 interpretation-first mode in the existing runner.
At most two structured Ollama requests, three competing hypotheses per request,
then two Pascal requests only after exact-byte and original-training checks.
No second framework, model sweep, training job or relaxed source gates.

One immediate Qwen3:14b run,56 prior original training records reused:
initial memory agreements16/56,44/56,16/56; repaired56/56,16/56,32/56.
The56/56 interpretation has every enumerated memory action right but omits
required48f4JNC/48fcSTD citations; its setup range is not parsed by frozen
checker. All hypotheses retained. Gate blocks source generation:0Pascal
requests, executions, terminal evaluations, accepted sources or weight changes.
Do not misreport this as pure semantic failure or retroactively relax the gate.
Next bounded question is completing instruction binding separately from
memory-action discovery;56/56 is scoped training memory recall, not fullABI
or calibrated correctness probability. Source-reviewed count remains28/295.

Evidence `files/move-interpretation-first-20261103/`; raw responses, freeze,
alternative assessments, original trace provenance and hashes retained.
Historical archive replay preserves original rules after later checker changes.
Regressions cover competing alternatives, zero-count/off-by-one/direction,
original-state/byte mutations, code-before-selection prohibition and composed
complete-state control execution. Latest connected suite417passes,3xfail.

## Current checkpoint: contradictory residual contract fixed, v6 still rejected

Found exact saved prompt conflict: complete include/param_2/param_3/register
effects preceding body-only source/destination/no-register interface.
Residual prompt now standalone, raw Pascal for local inference, sourceJSON
for Ollama; repair context asks only for residual and omits supplied wrapper.
Original7307 at48f4 resolves JNC48fd rather than exported2000:96cd.
Listing helper corrects that and MOVDS,DX without changing exported asm.
No gate/corpus/wrapper changes.

Immediate7Bbasev6trial:2requests, both fenced and numericSI/DIpointers; first
undefinedmovsb/nonterminatingpositivecount, repair pre-copyincrements/decrements
offbyone.0candidateexecutions/terminal/source;56originaltrainingrecords replayed,
0neworiginalruns; no weights/examples/ledger/source changes. Metrics unmeasured,
not0%.405connected passes,3expected failures;11histories+calibration replay.
Evidence `files/move-residual-consistent-v6-20261103/`, negative review/hashes
in target reconstruction. Stop this bounded attempt; prompt defect real but
not sole cause. No manual semantic repairs credited to model or more calibration.

## Current checkpoint: actual7B adapter improves synthetic bodies, not Liero yet

Approved composed-recovery/QLoRA plan executed. Existing source-trial runner
adds body-only residual composition with exact-byte48e1 ABI wrapper; existing
trainer/adapter loader support explicit experimental NF4 training/inference,
chat templates and no endpoint fallback. Optional bitsandbytes dependency added.
Current wrapper scope binds entrySI/DI to argument offsets and DS to destination
segment under the owned fixture; not arbitrary native callers.

Immediate Qwen3 residual trial still emits a declaration/wrong direction loop.
One7B Qwen2.5-Coder-Instruct adapter trained locally on32 FPC synthetic pairs,
24train/8ORdevelopment, all256byte inputs execution-checked per pair.
Apache2.0 pinned revision,3epochs/rank8/NF4/1024 sequence fits12GBVRAM.
Development loss0.893572->0.038920. No automatic activation.

Equal-budget7B base/adapter48e1 each fail admissible representation; inspected
adapter bodies also lack correct source/count behavior. No executable training
candidate or terminal evaluation; source remains28/295.
Synthetic OR-development generation: base8rejected, adapter8executable,
7/8tasks full matches,1920/2048 byte agreement (93.75%). Not untouched evidence:
OR development selected the checkpoint; current supported Liero panel has no
unassessed holdout. No gold labels/training-example promotion or native claim.

Runner initially checked local model against Ollama identity; fixed and finalized
saved failures without rerun. Inference cache held two7Bmodels and OOMed; now
evicts its own old model before switching. Base results preserved; only previously
unstarted adapter retention executed. Per-proposal required-case recall provided;
unexecuted/probability-of-correctness/sensitivity remain explicitly unavailable.
Evidence directories/replay/scope in target reconstruction. Experiment bounded
and complete; next gap is actual directional memory inference, not more calibration.

## Current checkpoint: manual pieces reusable; unresolved move trial fails safely

Manual-gate audit:28 current source-reviewed bodies,10 modeled-behavior accepted,
18 with explicit limits; extra old3f86 review stale after source edit. These
are reusable checked puzzle pieces within their contracts, not automated unknown
recoveries or blanket native/training acceptance. Do not spend another batch
re-solving all of them.

Existing source-trial runner adds selected `--routine`, `--enforce-outputs`,
exact canonical declaration rejection, whole-byte-authenticated output/return
obligations and named training counterexamples. Default CLI panel unchanged.
Historical replay respects frozen panel membership.77 focused/377 connected
tests pass, three expected failures in unchanged unreviewed/unimplemented target
includes; Ruff/editor/syntax clean. v1/v2/v3 and calibration archives replay.

One frozen48e1 assessment: genuinely unimplemented source include, but scoping
included developer listing/decompiler reading and withheld supplied fixture
control, with explicit byte-backed output obligations. Assisted source recovery,
not a blind benchmark.56/56 original full-state training observations pass.
Model follows declaration/SP+14 but still dereferences numeric DOS addresses;
repair identical. Source review also rejects wrong backward-copy behavior,
finalDF and omitted CF/ZF.0/1 accepted; no candidate execution, terminal
evaluation, installation, attestation, corpus or weights. Source stays28/295.

Evidence: session `files/unresolved-move-obligations-20261103/`, negative
review and exact hashes/replay commands in target reconstruction.
Below25% yield, expansion stops. Next changed-method gate: independently
check mechanical ABI derivation/composition separately from inferred memory
behavior before another live run. Do not hand-fix and relabel failed proposals.
Keep PoC on unresolved implementations before MVP/weights; no model sweep,
new framework or more prompt-only retries. Older checkpoints below are history.

## Current checkpoint: representation calibration passes, complete recovery does not

Added `--calibrate` and hash/review-bound `--calibration-from` to the existing
source-trial tool. Two disclosed supplied Pascal body/adapter tasks each pass
all65536 word values with complete32-byte dirty memory and numeric mirrors,
including SP/DI wrap. Full straight-line review stored separately. This is
known-source adapter calibration, not Liero recovery or learning.

One separately frozen v3 feeds those reviewed examples to the same40d6/3d68
panel, reusing v1's112 original training calls. Copy now uses correct host
pointers and all56 training arena memories match, but no complete state passes:
CX/SI/DI mirrors missing, RETF10 modeled SP+10 instead of14. Repair identical.
Initializer invents third argument/wrong algorithm; first has forbidden asm,
repair fails compilation. Four requests, three distinct raw bodies.
0/2 accepted, no terminal evaluation, no new original run; stop expansion.
No target source/ledger/corpus/weights changed, source count remains28/295.

Evidence: session `files/pointer-representation-calibration-20261103/`,
`files/whole-source-model-trial-v3-20261103/`. Calibration and v3 review.json
record complete review/failures; exact identities/replay in reconstruction.
All v1/v2/v3 and calibration archives replay; later hardening rechecks failed
training outputs and attached calibration too, not another live experiment.
189 connected passes, two unchanged expected failures;51 focused passes.

The exact remaining blocker is complete signature/clobber/RETF reconstruction,
not merely numeric pointers. Passing supplied bodies does not unlock frontier
expansion. Do not hand-repair candidates and count model recovery; no unchanged
retry or weight training. Further generation requires enforceable byte-backed
declaration/output/return obligations; no broader fixture/model sweep.

Earlier checkpoints retain historical gates.

## Current checkpoint: whole-source model trial stops at zero yield

Implemented `tools/liero_source_trial.py`, reusing existing local pilot/model,
byte evidence and DOSBox helpers; no alternate recovery framework or source
installer. Frozen callee-free40d6/3d68 panel has56 training/56 terminal cases
each, full4096-byte owned arenas plus register/flags/stack observations.
Both already have manual unreviewed source drafts; hidden from model, disclosed
as prior knowledge, not an unseen-routine/generalization assessment.
Original copy8eda corrects the exported listing to MOV DS,DX.

V1: initializer compile failure; copy runtime216 from numeric-address emulation.
Both repairs duplicate initial source. V2 explicitly constrains host-pointer
representation but all proposals still dereference numeric registers/stack;
reject before compilation. Again repairs duplicate. Eight requests total,
four distinct parsed bodies; same two routines, not four independent attempts.
Only112 original training calls; v2 reuses traces. No terminal evaluation.
Zero eligible sources/installation/attestation/examples/weights;25% floor stops
expansion. Do not manually fix candidates and relabel them model recovery.

Evidence: session `files/whole-source-model-trial-20261103/` and
`files/whole-source-model-trial-v2-20261103/`. Frozen input/code/response/trace/
failure artifacts retained and historical replay passes. Later hardening
deduplicates rejected bodies, saves repair prompts and exposes stop status;
unit-tested, not a third live trial. Hashes/commands in target reconstruction.

186 connected tests pass; two explicit expected failures retain missing mirrored
effects in old unreviewed includes.48 new fixture/orchestration tests pass.
Ruff/Pylance pass; isolated target builds35 existing warnings. Audit unchanged:
28/295 source,4 partial,35 host,0 full-native,1 stale/four invalid old reports;
six old scoped checks reload successfully.0 verified Pascal training pairs,
81 legacy-unverified C; no training or activation.

Reopen only with a demonstrated, disclosed known-source representation
calibration, then a newly frozen recovery assessment. Another unchanged prompt
retry, broader panel or extra startup/device fixture is not the next milestone.
Known-source calibration is not itself unseen recovery or proof of weight gain.

Earlier checkpoints retain historical gates.

## Current checkpoint: pending-error exchange actual-source closure

Complete seven-byte04ed source reviewed: XOR AX,AX; XCHG DS6410,AX; RETF.
Actual include previously omitted mirrored AX/CF/ZF; focused host test failed,
then fixed actual source. ZFstays1 even when returned old error is nonzero.
Full byte/relocation review plus all65536 words with repeated invocation
(131072 original calls) pass against actual include/runtime, FPC-Mtp-Cr.
32 surrounding globals, native flags/registers/SP/guards checked.

Scope is sequential logical DS-global/register model, not native atomicity,
host ABI or original callerDS/lifetime/aliasing. No hidden branches/callees.
Source review is complete for that model; native binary status stays blocked.
This is manual known-body repair/review, not an unseen model recovery.
No training corpus/weight promotion or caller acceptance.

Evidence:
`files/error-exchange-source-20261103/test_original_vs_actual_error_0/`.
Source/freeze/output hashes and complete limits in target reconstruction.
Continue closing actual source bodies/calldata contracts, not unbounded
hardware fixtures. Existing model-training readiness remains0 Pascal pairs;
reviewed source is not automatically gold training.
Final validation618 connected passes,11 excluded plus the separate exhaustive
original/actual-source pass; six old freezes replay. Target build35 existing
warnings. Audit28/295 source,4 partial,35 host,0 full-native,1 stale; four
historical invalid reports retained.

Earlier checkpoints retain historical gates.

## Current checkpoint: routine closure versus corpus/weight readiness

Exact sound initializer module13646 prefix and main024e caller now map
DS65d2 word -> BP+12 base -> DS67d0/2/4/6=base+6/10/12/14 modulo65536.
Actual far-call relocation checked. Real base/DS/device/reset/callback lifetime
still unknown; no sound model/configuration change or new probe added.
Graph17/38/19 has no conflicts; all six freezes replay.

Ran existing actual-target-source04dc test across all65536 AX inputs.
Original and accepted source/helper agree for modeled AX/DX/CF/ZF/DF and
packed result; BP/SP/DS/SS original-only. This is revalidation of an already
reviewed complete arithmetic source body, not new source or full native ABI.
Evidence `files/closure-actual-size-source-20261103/test_actual_size_helper_all_un0/`;
hashes in target reconstruction.

New read-only:
`uv run python -m engine.model_training --target liero --readiness`.
Current selector0 marked-verified Pascal pairs versus81 noisy C pairs,
0 Pascal projects. Reports attempted-pair/threshold blockers, no attestation
revalidation, and required behavioral promotion gates. No model needed;
no export/training/store/state mutation. Existing mixed trigger/activation
behavior unchanged; token loss alone is not recovery improvement.

Next work prioritizes **whole-routine closure**, not another endless fixture:
close actual device/nonreturn/callee contracts before sound callback, or choose
a tractable pure leaf. Validate installed source/helpers and full review gates.
Only reviewed full-routine pairs/known-source lawful projects can build gold
training; deduplicate families and freeze project-level development and separate
terminal behavioral base/retrieval/adapted comparisons plus retention.
Do not bulk-promote27 reviewed source bodies or synthetic scoped projections.
605 connected tests pass,10 excluded, plus separate exhaustive source test;
Ruff/Pylance syntax pass. No source/corpus/weights promoted.

Earlier checkpoints retain historical gates.

## Current checkpoint: real callback dependencies and ready-only port leaf

`tools/liero_cleanup_port_probe.py` authenticates nine original byte regions/
actual MZ relocations and ten direct calls from the real135c:1345 callback.
It calls135c:045d then PUSH CS/CALL135c:032e; those depend on the0000 port-write,
0036 reset,001a read,131a interrupt cleanup, BIOS15 wait and DOS21 vector update.
These are static dependencies, not runtime reachability or accepted callees.

First leaf0000 executes its unchanged26 original bytes with the existing
DOSBox runner against an explicitly owned PIC mask register21 (not actual
sound hardware).512/512 fixed cases pass versus reviewed ready-only Pascal:
all256 commands at masks00/7f, actual readback,64 globals, declared registers/
flags, RET2 stack cleanup and guards. PIC mask/flags restored before DOS.
No I/O substitution, model calls, repairs or training/heldout claim.

```sh
uv run python tools/liero_cleanup_port_probe.py --replay \
  --output targets/liero/build/cleanup-port/pic-ready-v1
```

All six frozen scopes replay; graph16 nodes/36 facts/17 edges has no conflicts.
574 connected tests pass,10 historical excluded; target proxy35 warnings.
Audit keeps ready_only/actual_device_verified=false, source27/295 and four
invalid historical reports. Exact hashes/dependency table in reconstruction.

Next blocker: original sound-port initialization/provenance and actual device
protocol before busy/read/reset, BIOS15/DOS21 outcomes and callback reentry.
Current DOSBox runner disables Sound Blaster; PIC ready behavior does not
answer these. Installer DS/lifetime, real failure execution and018b remain
unknown. Do not promote the projection to source or model training.

Earlier checkpoints below preserve historical next-work gates.

## Current checkpoint: cleanup dispatch mechanism and requested research

Original29-byte016e..018a dispatch now passes8 fixed original/Pascal state
cases with a **synthetic** recording/RETF callback. Full58 global bytes,
actual far-return words, SP and null reentry checked; includes nonzero
segment/zero offset and far aliases. Clear6402/6404/6410 occurs before transfer,
but null pointer does not clear6410. This is a mechanism test, not real
callback recovery, actual failure reachability or training/heldout evaluation.

```sh
uv run python tools/liero_cleanup_dispatch_probe.py --replay \
  --output targets/liero/build/cleanup-dispatch/mechanism-v1
```

Exact original write prefixes identify the next real callback at relative
135c:1345 (segment:offset): installer module138c8 saves6402/6404 in67f6/67f8
before installing it; target module14905 restores them before unresolved
calls. Actual segment relocation checked; callerDS/installation lifetime,
other writers and full callback behavior stay unknown. Earlier real caller
snapshots show null6402/6404/6410 only at their endpoints.

Next callee-first question: direct callees of135c:1345, then its cleanup/
restore/reentry behavior. Keep018b cleanup/services and real failure unknown.
All five freezes replay. Existing graph/audit label synthetic controls;
545 connected tests pass,10 historical excluded; target build35 warnings.
No source/ledger/examples/weights promoted, source stays27/295.
Hashes/evidence: targets/liero/docs/RECONSTRUCTION.md.

Web searched "reverse engineer anything" and "craft anything", verified
upstream morluto/rea and storytold/craft-anything primary docs and revisions.
Useful: local evidence/unknown tracking, explicit provider/runtime boundaries,
study/check feedback. Not adopted: feature recreation/clone goal or new
toolchain. Craft lists DOS image inspection, but no Liero compatibility was
tested. No installation/import/upload. Sources/lessons in RECOVERY_METHOD.

Earlier checkpoints below preserve their own measured outcomes and gates.

## Current checkpoint: bounded error-address translation verified

Still on the Liero-first recovery objective: a direct dependency of allocator
failure handling now has checked Pascal semantics, not a replacement game.
New `tools/liero_error_address_probe.py` authenticates original011a..016d
and exclusive DS relocation, stopping016e before cleanup. One deterministic
model passes61/61 training and37/37 terminal cases. Full512 descriptor bytes
and58 globals per case are checked; DS/SP/IF gates pass. Zero model calls,
repairs or retries; one terminal evaluation. This is a supplied bounded
zero/one/two-node fixture, not actual runtime descriptor provenance or failure
execution, unseen recovery, full ABI or whole-routine source acceptance.

```sh
uv run python tools/liero_error_address_probe.py --replay \
  --output targets/liero/build/error-address/owned-descriptors-v1
```

Original SUB/JA/NEG/CMP/JB behavior establishes zero/above-base skips,
4096-paragraph exclusion, carry and exclusive-size rejection, first fit and
fallback, then PSP-relative normalization. Initially zero CX/BX skips
normalization. Exact source/method/corpus/COM/trace/output replay and rehashed
tamper rejection pass. Existing graph/audit retain this98-case conditional
scope while actual provenance/arbitrary topology/cleanup stay unknown.
All earlier allocator freezes replay;521 connected tests pass,10 historical
original/frozen cases excluded. Ruff/Pylance syntax and target proxy build
pass with35 existing warnings. Source audit unchanged27/295,4 partial,
34 host,0 full-binary,1 stale; no source/example/weight promotion.
Persistent hashes/review: targets/liero/docs/RECONSTRUCTION.md.

Next exact dependency:016e..018a cleanup callback dispatch/reentry through
DS6402 and actual callback-target provenance, then invoked callees.
Do not rerun this candidate's terminal suite, resolve caller010f/028a from
finite projection, or infer later buffer lifetime from the earlier e51a origin.

Earlier checkpoints below preserve their own measured outcomes and gates.

## Current checkpoint: actual caller allocation measured and source-bound

The next dependency is now observed rather than assumed. Original startup/main
executes the actual e50e CALL028a and original e513/e516 stores. Entry has
DS1b12, empty list/frontier0000:32c7, default callback00d6:167e, limit0000:9fff.
Original64000 allocation returns0000:32c7, advances head/frontier0000:4267,
stores6684/6686, CF0, SPffc8->ffce. All6010 captured global bytes match the
predicted seven word stores and unchanged residue. The unchanged existing
Pascal model matches the observed input/result projection.

One frozen original run and one Pascal execution; zero model/repair/retry
or heldout evaluations. Source was fixed before observing inputs. Explicit
bootstrap/prologue/stop hooks preserve original call, real return contents,
stores, relocations and allocation size. No mocked services or supplied heap.
This is an instrumented context, not unmodified normal execution/full ABI.

```sh
uv run python tools/liero_allocator_entry_probe.py --replay \
  --output targets/liero/build/allocator-entry/actual-64000-v1
```

Existing graph/audit now retain the observed applicable scope and allocation
origin at e51a, while universal applicability and later pointer lifetime remain
unknown. All three allocator freezes replay;494 connected tests pass,10
historical original/frozen cases excluded. Source audit unchanged27/295,
4 partial,34 host,0 full-binary,1 stale; no source/example/weight promotion.
Exact hashes/patch inventory: targets/liero/docs/RECONSTRUCTION.md.
Isolated target build passes with35 existing warnings; Ruff/Pylance syntax
validation passes.

Callee-first error review found010f actually jumps011a, NOT0116, retaining
popped callerIP/CS in CX/BX. Actual MZ-relocated MOV loads DS from DX; listing
reversed it. Prefix stores errorAX203 at DS6406, but subsequent63e4-dependent
ES traversal and cleanup callbacks/services remain unresolved. Static prefix
facts are separate from the successful measured execution; failure was not run.
Listing011d/0130 MOV directions are corrected from8eda/8ec0; no source attestation.
Continue with those error dependencies and/or a bounded later-lifetime check,
not another64000 terminal retry or whole-wrapper source installation.

Earlier checkpoints below preserve their own measured outcomes and gates.

## Current checkpoint: nonempty allocator dependency measured and integrated

Continued the approved roadmap rather than treating the next dependency as
an automatic stop. Exact original branches establish node fields, first-fit
traversal, exact-fit unlink and remainder-header writes. The new
`tools/liero_allocator_list_probe.py` reuses existing tooling and owns only
a bounded [8000,8200) one/two-node fixture; no general heap/callback claim.

One frozen deterministic candidate:72/72 training and48/48 terminal comparisons
pass, zero model calls/repairs, one terminal evaluation. All256 heap words and
result/head/frontier/saved-request/carry are compared per case, with protected
original globals checked too. Automatic16-case batches prevent capture/global
overlap. Saved source/method/case/COM/output replay passes; tamper, partial
trace, runtime failure and before/after-freeze-drift gates are tested.

```sh
uv run python tools/liero_allocator_list_probe.py --replay \
  --output targets/liero/build/allocator-list/owned-two-node-v1
```

Do not rerun this candidate's terminal suite. Original empty-list freeze
still replays unchanged. Existing scoped audit and conditional caller graph
incorporate the120-case result; graph retains unknown arbitrary topology,
nondefault callback and actual caller applicability.
451 connected regressions pass,10 historical original/frozen cases excluded;
focused Ruff and isolated target proxy build pass,35 existing warnings.
No target source/ledger/example/weight promotion:27/295 source remains.
Persistent hashes/review: targets/liero/docs/RECONSTRUCTION.md.

Next question: actual028a allocator-entry premises and applicable callback
contracts/lifetimes; unresolved010f transfer and full ABI remain callee-first.
The known two-node memory model is not arbitrary-list recovery, an automatic
yield success, or a dataset justifying training weights.

Earlier checkpoints below preserve their own measured outcomes and gates.

## Current checkpoint: researched roadmap, deterministic allocator slice validated

Implemented the approved first tranche: exact original-byte obligations,
deterministic Pascal, frozen original comparisons, scoped report replay,
existing puzzle/fact-graph/audit integration and bounded runtime research.
One candidate, zero model requests/repairs;64/64 training and48/48 terminal
validation pass. This uses a developer-known slice/historical corpus, not
automatic new-routine recovery or weight learning. Earlier failed candidates
and freezes are preserved.

Commands from the repository root:

```sh
uv run python tools/liero_four_routine_pilot.py --allocator-puzzle \
  --output targets/liero/build/allocator-deduction/deductive-v1
uv run python tools/liero_four_routine_pilot.py --allocator-deduction \
  --allocator-deduction-replay \
  --output targets/liero/build/allocator-deduction/deductive-v1
```

The first command resumes by revalidation if evidence exists; it must not
re-run terminal validation. A fresh output is a separately frozen experiment,
not permission to retry terminal feedback. Current evidence has a checked
empty-list piece and two blocked dependent pieces. Actual028a call edge is
byte-bound, but caller applicability remains unknown;010f failure transfer
and full far-call ABI are also unresolved.

Next gate is0353 nonempty-node layout/writable nonaliasing bounds and
nondefault callback/retry contracts, then actual entry applicability. Do not
spend another batch on vector queries or repeated full-source model guesses.
Automatic expansion and weight evaluation remain blocked, not completed.
No target source installation/ledger/example promotion.

DCC research found TP4/5 collector support, uncertain system-unit naming,
short wildcard prefix signatures and no validated lawful TP7 reference.
The five-entry comparison was deferred before matching. No proprietary
download, signature import or new matcher. Broader project/paper lessons and
limits are in docs/RECOVERY_METHOD.md; exact measured evidence/hashes in
targets/liero/docs/RECONSTRUCTION.md.

424 connected tests pass;10 historical original/frozen tests excluded.
Focused Ruff checks/format pass. Actual target proxy compilation succeeds
with35 existing warnings using an isolated session output directory after
legacy build/liero.o could not be overwritten. No permissions changed.
Audit remains27/295 source,4 partial,34 host,0 full-binary,1 stale; it now
discovers the112-case controlled allocator report separately.

Historical checkpoints below retain their own method/outcome context and
are not instructions to repeat superseded next steps.

## Current checkpoint: 2026-11-02 - valid allocator candidate rejected on training

Executed one fresh corrected-schema run from the23:07 user request.
Complete generated0353 Pascal compiled FPC-Mtp-Cr, but training execution
failed runtime201 on case60 (request65535/startOffset8, Word assignment65543).
Original training64 completed. Saved Pascal partial output60 records:
8 zero-request matches,52 mismatches; NOT a training pass. No heldout
original/candidate execution, semantic repair or retry.

Static byte/source/trace review rejects candidate: savedRequest=a5a5 rather
than request, missing04dc rounding, missing segment-limit comparison,
incorrect success return/no frontier update, incorrect failureDX residue.
First counterexample case8: request1/start0:0800/limit0:0800, original
AX0/DX0800/CF1/saved1 vs Pascal0:0000/failed/saveda5a5.
Case10 with spare capacity wrongly fails. Zero path matches are not recovery.

Run files/allocator-corrected-schema-20261102/ preserves raw/proposal/freeze/
methods/schema, compile/runtime logs and both training traces; review.json
rejects source promotion. CandidateSHA2a0a7c04c1f87fa805f271e2b2605e5ad8edb5d9e2020a074e9e7c8564905b33;
freezeSHAcff0b2b5a8c16e2760c48310e2ed42436d2df44799ae207c5e88568d8ca37be5.
Added runtime-failure gate regression;15 focused tests pass, known original
control excluded rather than rerun. Audit27/295,4 partial,34 host,0 full-binary,
1 stale unchanged. No source/ledger/example/weight promotion.

This run is ended by its frozen failure gate.0/1 yield: no frontier expansion.
Next strategy must explicitly constrain rounding, paragraph-limit, saved request,
old-pointer return and frontier updates using training evidence; new freeze,
preserve failed candidate, no heldout feedback. Nonempty free lists, nondefault
callbacks/full ABI/normal-program lifetime remain unresolved. Do not resume
per-query startup milestones or count known control as generated recovery.

## Current checkpoint: 2026-11-02 - refocused on allocator, startup batched

Supersedes historical per-call next steps. Existing startup observer
--vector-batch passed once: all19 original queries/saves,76 predicted pointer
bytes and5934 unchanged protected bytes, exit0064 before installation.
Exact12238 bytes; selected IVT/PSP and tracked segments/stack checked.
Endpoint evidence only, not universal DOS ABI or allocator-entry lifetime.

Existing pilot --allocator-trial now provides a frozen empty-free-list0353
experiment: original203 bytes plus actual04dc/default00d6, explicit controlled
COM heap/global/stack premises. No later startup service assumptions are
needed for this test; real program lifetime remains unresolved.
One proposal/zero semantic repairs,64 training then one48-case heldout only
after training pass; drift rejects next-suite execution. No automatic promotion.

Four-case manually known original/Pascal control passes. FailureDX retains
computed end segment (callback clearsAX; CMP AL,1 / JB03cd returnsCF1).
First live model proposal returned only "pascal": declaration rejected,
no compilation or binary/holdout. One separately frozen format attempt,
--allocator-scaffold-from <prior>, failed HTTP400 before generation because
regex lacked final$. Fixed backend compatibility; one-token diagnostic accepted,
NOT another candidate. No further attempt; preserve both failure rule snapshots.
Review rejects source promotion. Do not count control compilation/parity or
schema diagnostics as generated recovery. No valid candidate tested; stop expansion.

880 connected regressions pass,8 original/frozen tests excluded. Audit stays
27/295 source,4 partial,34 host,0 full-binary,1 stale. No source/ledger/promotion/
weight changes. Next gate: valid Pascal proposal, then original-backed
training/one heldout/static review on this slice. Unknown nonempty free lists,
nondefault callback/retry, full ABI and normal heap lifetime remain residue.

Session evidence roots: files/startup-vector-batch-original-20261102/,
allocator-empty-frozen-20261102/, allocator-empty-format-frozen-20261102/,
allocator-refocus-final-20261102/. Target reconstruction has hashes and scope.

## Current checkpoint: 2026-11-02 - third AH35/AL1b observed

Existing observer adds --third (reject --bridge/--second combinations).
First two calls/stores establish context; third pre/post snapshots include
IVT1B. Original AH35/INT21/ADD/LOOP intact, same-CS displaced prefix/stores,
flags-restoring CX17 dispatch; independently decoded before evaluation.
One frozen original case passed once, no retries: ES:BX F000:1060 matches
preIVT1B, loop-required registers/PSP:2/IVT0/2/1b/21 and6010 bytes unchanged
including both saved slots. Exact12110 bytes; stop third005a before stores.
Not universal service ABI, normal-program/Pascal parity, transient/other
memory/code/table/live-return integrity, handler bytes/stack, allocation
or source acceptance. Existing allocator prompt includes scoped facts.

Preflight553 pass after restoring old second-mode dispatch (initial
552pass/one failure retained); final703 regressions pass,6 frozen cases
excluded. Audit unchanged27/295 source,4 partial,34 host,0 full-binary,
1 stale. No Pascal/ledger/promotion/model changes or commits.
Evidence: session files/liero-dos35-third-original-20261102/
test_instrumented_third_servic0/third/ (freeze/methods/trace/image/logs).
Hashes and detailed limitations in target reconstruction and routine contract.
Next gate: third-save/fourth-input bridge, AL21/CX16/SI023d/DI7afc;
stop before fourth MOV AH35/INT21. Do not extrapolate remaining16 calls.

## Current checkpoint: 2026-11-02 - second save reaches third input

Existing startup observer now accepts --bridge --second, previously
rejected combination, as second-return/third-input observation. Older
modes unchanged. First two calls establish context; snapshots after
second return005a and before third0056. Both unchanged displaced pointer
stores execute in same-CS gateway, original ADD/LOOP intact; relocated
CLD/CS:LODSB loadsAL1b. QueryCX17/returnCX18 dispatch PUSHF/POPF restores
flags. Independent objdump checked generated paths before evaluation.
Bootstrap4/snapshot14/dispatch2 scratch bytes; live return contents and
other/transient memory/code/table/handler stack remain unobserved.

One distinct frozen case passed: second slotDS7af4..7af7 bytes08007000,
first slot601000f0 intact; all6010 protected bytes checked, other6006
unchanged. ThirdAX351b/CX17/SI023c/DI7af8/DF0; DS1b12/SS22c8/SPffec
and PSP:2/IVT0/2/21 unchanged. ADD7af4+4 clears CF/PF/AF/ZF/SF/OF;
CLD clearsDF. ReturnedAX/DF not assumed; next LODSB replaces onlyAL.
Exact12102-byte trace. No third MOV AH35/INT21, service pre/post,
whole-loop/Pascal/universal ABI/allocator lifetime or source acceptance.

488 startup/probe preflight tests,113 focused pre-evaluation checks;
single original case passed once, no retry. Final638 connected regressions
pass,5 frozen observations excluded. Engine0353 context carries explicit
startup-only result/hashes, no scheduler/acceptance relaxation.
Audit remains27/295 source,4 partial,34 host,0 full-binary,1 stale.
No Pascal/ledger/promotion/model changes or commits.

Frozen session files/liero-second-bridge-original-20261102/
test_instrumented_second_vecto0/second-bridge/ holds methods/freeze/trace/
image/patches/symbols/logs/results. Final:liero-second-bridge-final-20261102/.
TraceSHAfc19e4b56cadfb9db8a79f4cfe0ccbaee79898a6705c84a6a8c6f8e763599e5d;
imageSHA3a481a4f31924fd8e4b64265590a126b7aef4f35b3cc0c8ba1cf01ffd1795969;
freezeSHAdfb91db2990a20fa2fab0825a0c77ff30a1fb96094a8c80af78c3ff3ac6d9a72.

Next exact gate: thirdAH35/AL1b pre/post effects with both saved slots
intact; stop before third pointer save. Do not extrapolate AL0/AL2 to
AL1b or remaining17 calls, installation or allocator-entry lifetime.

## Current checkpoint: 2026-11-02 - second AH35/AL2 observed, stop second005a

Existing startup observer now supports --second; implies original-only
service mode. FirstAH35/AL0 and first pointer save establish context;
snapshots before second MOV AH35 and after second INT21, before its stores.
No remaining17 queries/vector installation executed. Same-CS displaced
CLD/CS:LODSB/first stores, original ADD/LOOP/AH35/INT21 intact. PUSHF/
CMP CX18 or19/POPF dispatch restores flags. Independent GNU objdump
preflight verifies first-save versus second-output paths and IVT2 reads.
Bootstrap4/snapshot14/dispatch2 scratch bytes, disjoint tracked data/code/
payload; handler stack and live-return contents remain unobserved.

One distinct frozen case passed: AX3502 before MOVAH35 (only AL2
required); returnedES:BX0070:0008 matches preIVT2. DS1b12/SS22c8/SPffec,
CX18/SI023b/DI7af4 preserved. All6010 protected bytesDS[63d8,7b52)
unchanged, including first slot601000f0. PSP:2/IVT0/IVT2/IVT21 unchanged.
Record extends each17-word snapshot with IVT2 offset/segment:3 initial
words+two19-word snapshots+two6010 windows=12102 bytes; old shapes rejected.
No assumed beforeAH, returnedAX/DX/BP/FLAGS or DF preservation. Synthetic
fixtures use distinctIVT0/2; invalid-but-unchanged state and slot mutations
fail; environment failure is one call/no retry.

435 startup/probe preflight tests; single original case passed once.
Final585 connected regressions pass,4 frozen executions excluded. Ruff/
format/Pylance syntax pass; all10 runner/15 comparator callers compatible.
Engine context includes explicitly startup-only finite facts/hashes using
existing contract renderer; universal service contract remainsfalse.
Audit stays27/295 source,4 partial,34 host,0 full-binary,1 stale.
No Pascal/ledger/promotions/model requests/commits.

Frozen files/liero-dos35-second-original-20261102/
test_instrumented_second_servi0/second/ holds freeze/methods/trace/image/
patches/symbols/logs/results. Final:liero-dos35-second-final-20261102/.
TraceSHA33c058b002c24241791a66ea7a11494bcd4edd638567e288774cc422a636f23e;
imageSHA582884fd54673d90f2b3f095df7cb24e6d9793263ed13b1542470100a64c74c1;
freezeSHA0708c49bbbb13aa03402635a3400b82219d260cb3638ff6283d0888da309d8ab.
First call repeats only as setup, not another independent pre/post check;
finite endpoints do not establish transient/other-memory/code/table/live
return integrity, handler bytes/stack, normal run/Pascal/allocator lifetime.

Next exact gate: second pointer saveDS7af4..7af7, then next inputAL1b/
CX17/SI023c/DI7af8; stop before third service. Reuse existing observer
and loop contracts; do not infer later-service effects from AL0/AL2.

## Current checkpoint: 2026-11-02 - first pointer save reaches next query

Existing startup observer now has --bridge; original-only, one distinct
frozen case. First AH35/AL0 executes, then snapshots first returned state,
executes pointer-save/next-iteration bridge and snapshots before second
MOV AH35/INT21. Neither the second query nor its pointer save executes.
Displaced005a..005e MOV[DI],BX/MOV[DI+2],ES execute unchanged in same CS;
site becomes JMP+two NOPs. Original005f ADD DI,4 and0062 LOOP0053 intact.
Existing relocated CLD/CS:LODSB executes both iterations; PUSHF/CMP/POPF
dispatch restores flags, independently decoded before evaluation.

One case passed: saved DS7af0..7af3 bytes601000f0 (offset1060,segmentF000),
all6010 protected bytes checked, other6006 unchanged. NextAX3502,CX18,
SI023b,DI7af4,DF0; DS1b12/SS22c8/SPffec and PSP:2/IVT0/IVT21 unchanged.
ADD7af0+4 clears CF/PF/AF/ZF/SF/OF; CLD clearsDF; synthetic inputs include
serviceDF1. Exact12094-byte trace, no retry. Before is post-first-service,
not service input; no new pre/post preservation claim for first service.
ReturnedAH35 observed, not required before next original MOV AH35.
Bootstrap4/snapshot14 scratch bytes, dispatch2; live return contents and
other/transient memory/code/table/handler stack remain unobserved.

378 preflight startup/probe regressions,93 focused pre-evaluation checks;
final528 connected regressions pass,3 frozen executions excluded. New
bridge case passed separately once. Existing clear-case tests are replays.
Ruff/format/Pylance syntax checks pass; all8 run_layout_probe callers
compatible. Engine0353 prompt carries explicitly startup-only finite
outputs via existing renderer; no scheduler/source acceptance changes.
Audit stays27/295 source,4 partial,34 host,0 full-binary,1 stale.

Frozen files/liero-vector-bridge-original-20261102/
test_instrumented_first_vector0/bridge/ holds methods/freeze/trace/image/
patches/symbols/logs/results. Final reports:liero-vector-bridge-final-20261102/.
TraceSHA69fdcc0105e4e6f66d9624494b5af5b0d9020b884dada8ded8407f48d3a4b60d;
imageSHA05394b48edee391bc31160a6ed54c97325467c181aea79b7275aab19c9f55493;
freezeSHAd0fd39c66925ee69bf169bad78f7c6d587c866381435c801cbaa57dfeb125de0.
No Pascal/ledger/model/promotion changes or commits.

Next exact blocker: secondAH35/AL2 effects in this startup context with
first saved slot intact. Reuse observer; freeze distinct bounded case
checking second pre/post registers/protected window, stop before second
pointer save. AL0/bridge evidence does not establish AL2/all19 queries,
installation, allocator-entry lifetime, normal-run/Pascal parity or learning.

## Current checkpoint: 2026-11-02 - first AH35 service observed, stop005a

Existing startup probe now has --service, original-only and one frozen
execution. It relocates original CLD/CS:LODSB unchanged into the same CS;
MOV AH,35/INT21 at0056..0059 remain unchanged. Collects pre/post registers,
FLAGS, PSP:2, IVT0/IVT21, DS[63d8,7b52) before output DOS calls, then stops
original execution005a before pointer stores/remaining18 queries.

One case passed: IVT21 F000:14a0 unchanged, ES:BX resultF000:1060 agrees
with IVT0. DS1b12,SI023a,DI7af0,CX19,SS22c8,SPffec preserved;
PSP:2=9fff unchanged, all6010 protected bytes unchanged. Exact12094-byte
trace. Before-snapshotAX9f00 retains PSP high byte; original MOV AH,35
establishesAX3500 at the interrupt. No universal service ABI/handler bytes,
unobserved or transient-memory/code/table integrity, handler stack/return
contents, normal-program, Pascal parity, allocation or source acceptance.
Engine config/prompt carries this finite observation; general service
contract remainsfalse, source0353/028a remainunreviewed.

Before evaluation39 synthetic/patch checks passed. Final492 connected
regressions pass,2 frozen executions deliberately excluded; one new live
service test passed separately. Fault injection asserts one call/no retry.
Initial test's CF mutant replaced with TF (CF is not required); pre-AX
premise corrected to PSP high byte before original execution.
Independent objdump verifies same-CS return0056 and scratch restoration.
Historical frozen patch disclosure incorrectly calls bootstrap10 bytes;
actual4, snapshots14; preserve freeze, correct current metadata only.
No new original service execution after method/report refinement.

Audit remains27/295 source,4 partial,34 host,0 full-binary,1 stale.
Frozen session files/liero-dos35-original-20261102/
test_instrumented_first_servic0/service/ contains methods/trace/patches/
image/logs/results. Final connected reports: liero-dos35-final-20261102/.
TraceSHA1c1f3c568ff9fc2de58719a939c4147371e698dead681cfaf5be835df891478b;
instrumentedSHA58456e6d5d72bf195a58cd3afc9374f057a136117c528afd06a62f8180c18f42;
freezeSHAc854f03bcf64485fbec47a1147c4ef2a0ac6dc5c70e11b69c242682b7add6b07.

Next exact bounded question: do original005a..0063 save just the first
returned pointer7af0..7af3 and establish next vector2 input without changing
tracked heap/stack state? Reuse observer/freeze distinct case, stop at next
external boundary; do not treat AL0 evidence as AL2/all19 queries,
installation, allocator-entry lifetime or whole-startup acceptance.
No new framework/model sweep/guessed Pascal allocator; no commits made.

## Current checkpoint: 2026-11-02 - first post-heap service boundary identified

Authenticated27 original bytes0049..0063 and19 table bytesCS0239..024b,
actual relocation exclusions. First external boundary isINT21 at0058:
AX3500 queries vector0 through installedIVT21 (physical0084..0087), NOT
execution of vector0. Prefix setsCX19,SI023a,DI7af0,DF0, no global writes.
Actual handler target/return/protected-memory/DOS stack effects unknown.

Conditional19-iteration footprintDS[7af0,7b3c) contains returnedBX/ES
pointer words, not dereferences. Last slot7b38, ending immediately before
allocator saved-request7b3c. Startup allocation/nonaliasing checks cover
destination and six-byte INT frame; additional handler stack unknown.
LOOP0062 ->0053 (CLD each iteration), exit0064. Required service-loop
preservation:DS/SI/DI/CX/SS/SP plus valid return and no code/table/protected
state mutation. AX reloaded, DF reset locally, no assumed preservation.
Vector IDs00,02,1b,21,23,24,34..3f,75 are exact original table bytes.

RBIL https://fd.lod.bz/rbil/interrup/dos_kernel/2135.html confirmsAH35/
AL input ->ES:BX current handler, NOT actual installed handler preservation.
Extended existing contract with startup_vector_boundary_contract; existing
allocator prompt now exposes first0058 service gate and conditional bounds.
No new probe framework or widening of original execution.

436 connected tests pass,1 frozen heap test deliberately deselected.
54 new loop/table/relocation tests; fixture initially selected replacement
relocation using segment alone, fixed to include offset; retained failure.
No Pascal/ledger changes, model requests or new vector-service executions;
existing original probes are regression replays.
Audit stays27/295(9.15%) source,4 partial,34 host,0 full-binary,1 stale.
Session files/liero-startup-vector-final-20261102/ holds current reports/
method freezes; liero-startup-vector-review-20261102/ contains original
slices/objdump/reference/prompt/combined summary/audit. Prior heap trace
replayed only as existing evidence; never new independent acceptance.

Next bounded task: establish installedINT21/AH35 scoped return/register/
protected-memory contract at0058 using existing boundary probe machinery.
Do not pass into vector installation0064 or accept full startup/allocator
success/later state lifetime based on DOS service names or initial capacity.

## Current checkpoint: 2026-11-02 - original instrumented heap state observed

Existing tools/liero_startup_clear_probe.py now has --heap; no new framework.
Preserves original measured entry/clear/CPU/heap bytes, actual relocation
table and initial file-backed data. No dirty bootstrap in this mode.
Header entry/size/extra-paragraph changes and jump at0049 disclosed; total
minimum/maximum allocation preserved. Stops original instructions before
0049; collector captures PSP:2 before its DOS interrupts.

One frozen original-only DOSBox case passed. Load01a1h/PSP0191h;
CS167eh/DS1b12h/SS22c8h/SPffech/ES0191h. Heap32c7h; PSP allocation
end9fffh ->447360 spare initial bytes. Free-list and sentinel0:32c7h;
limit0:9fffh; callback167eh:00d6; CPU class2 in this configuration.
Exact8210-byte trace (8192 window+18 record);5932 cleared bytes+14 state
words+class byte=5961 memory bytes checked, not every captured guard.
Instrumented initial state, NOT normal-run capacity guarantee, successful
allocator call,64000-byte buffer provenance, Pascal parity/full ABI or
later heap/callback lifetime. MZ minimum still guarantees zero spare heap.

Added startup_heap_contract to existing contract module and heap comparison
to existing runner. Preserved old clear/Pascal behavior. Mutants cover56
initializer bytes, four initial zero words, trace length, state and every
record byte; injected environment failure records failure/no retry.
Engine0353 prompt/config now carries scoped measurements and immutable
trace/instrumented/freeze hashes; no hardcoded pointer in Pascal.

383 tests pass across disjoint selectors:145 probe tests (one new heap
execution) and238 remaining connected tests. Missing JSON comma introduced
while wiring observation was fixed; failure output preserved separately.
Ruff/format/syntax/whitespace checks pass. No Pascal/ledger change or model
request. Audit unchanged27/295(9.15%),4 partial,34 host,0 full-binary,1 stale.

Session files/liero-heap-observe-final-20261102/ has frozen method/patch/
trace/result; liero-heap-observe-connected-final-20261102/current/ has final
connected reports. liero-heap-observe-review-20261102/ has combined summary,
hash checks, prompt and audit. No second heap execution after first pass.
Prior failed/method snapshots remain intact.

Next bounded question: trace original startup from0049 toward the first
allocator use, stopping at the first unresolved service/direct callee
that can invalidate DS/PSP/heap/callback preservation. Resolve that contract
before widening observation. Initial capacity is not allocation or parent
5e66 pointer/DS/lifetime proof. No guessed malloc/new framework/model run.

## Current checkpoint: 2026-11-02 - CPU startup return gate narrowed

Reviewed all37 original00b1 bytes at file91633, real relocation exclusions,
CALL000e and independent objdump. Both branches target00d2 storeDS6420,
then nearRET00d5. All three paths balance PUSHF/PUSH BX against POP BX/
POPF/POP CX; no calls/loops/segment writes/other non-stack writes.
Under ordinary real-mode TF=0/no-fault/no-trap/no-asynchronous-mutation
and valid writable disjoint stack/store bounds, DS/ES/SS andDX/SI/DI/BP
are preserved. EntrySPFFEA, minimumFFE8, returnSPFFEC at0011.
Stack temporary and byteDS6420 are disjoint from live return/code/heap.

CPU class is deliberately unresolved: first FLAGS high nibbleFh ->0;
otherwise second readback0 ->1, else2. Original all-path projection is
not three-family execution, Pascal parity or new routine acceptance.
Historical Pascal body writes only2; left unchanged/unreviewed. No CPU
emulator, protected-mode/full-FLAGS claim or new execution/model request.

Extended tools/liero_startup_clear_contract.py with startup_cpu_contract,
preserving clear-only API/frozen prior methods. Added byte/call/relocation/
stack-alias tests and current source hashes. Existing engine contracts
and three static load-base heap checks now use the checked return/write
projection, removing only the00b1-return blocker. No invented direct
allocator callee dependency or scheduler/acceptance relaxation.

280 connected tests, Ruff/format and Pylance syntax pass. Audit remains
27/295(9.15%) source,4 partial,34 host,0 full-binary,1 prior stale.
Session files/liero-cpu-startup-final-20261102/ has CPU and heap reports/
method snapshots; liero-cpu-startup-review-20261102/ has original37-byte
leaf, objdump, validation log and audit. Missing-function failure log
liero-cpu-startup-red-20261102.log retained. No Pascal/ledger change.

Next bounded task: reuse existing instrumented-MZ probe to stop before0049,
after original call/clear/CPU/heap initialization, observing savedPSP,
PSP:2 and cursor/limit/callback cells. Preserve measured original bytes,
disclose instrumentation and stop before later interrupts/calls. Actual
capacity remains unobserved, minimum still guarantees zero spare heap;
later state/callback lifetime and allocator dynamic-store invariants
remain blocked. No inferred64000-byte allocation, framework or long trial.

## Current checkpoint: 2026-11-02 - conditional heap initialization/default callback

Bounded allocator continuation complete, no new recovered routine. Read original
startup0011..0048 (56 bytes, no overlapping relocations), initial data and
five-byte callback00d6. Corrected startup listing0003 from MOV DX,DS to
MOV DS,DX using8eda. Reused existing MZ-loader/startup-clear contract.

Startup000e calls00b1, a37-byte CPU/FLAGS-sensitive routine: return/segment
behavior remains the next callee-first prerequisite, not resolved here.
Conditional on preserving DS/SS/SP and heap cells, H=SS+((SP+13h)>>4)
with initial63d8=0; H stored63de/63e0/63e2/63ec/63f0/63f8. File-backed
63d8/63ee/63f2/63f6 are zero/no relocations. Free-list0:H thus equals
sentinel0:H initially; no invented list. Clear6426..7b52 covers7b3c.
Writable/nonaliasing allocation bounds apply only at this startup point.
Saved entryES -> PSP:2 ->63f4 requires valid ordinary DOS PSP.

003f/0045 installCS:00d6 in63fe/6400. Original33c0ca0200 is XOR AX,AX;
RETF2: AX0/CF0/ZF1, pops IP/CS and one argument word (SP advances6),
preserves BX/CX/DX/SI/DI/BP and DS/ES/SS/DF, no heap access under valid
disjoint nonwrapping far-return stack. Static
instruction review, not Pascal parity or proof of later callback lifetime.
MZ minimum201312-byte module allocation ends exactly at H: guarantees
ZERO spare heap bytes. Actual DOS allocation may be larger; no actual
capacity or64000-byte allocation outcome is established.

Existing0353 contract/prompt now carries scoped facts and limitations.
Tests bind original bytes/relocations/data, three load-base arithmetic checks,
nonaliasing bounds, callback and prompt; three static contexts are not new
execution cases.240 connected tests plus focused Ruff/format pass. Recovery
audit stays27/295(9.15%),4 partial,34 host,0 full-binary,1 prior stale.
No Pascal/ledger promotion, model request, training or framework added.

Session files/liero-heap-init-final-20261102/ has reports/method snapshots;
liero-heap-init-review-20261102/ has original startup/callback and audit.
liero-heap-init-red-20261102/ is the missing-contract failure's test directory;
the review directory preserves its failure log. An initial runner import-path
failure preceded it (use uv run python -m pytest).
Next: resolve00b1 CPU/FLAGS-sensitive return/segment contract; stop at unknown
hardware premises. Then revisit startup preservation, actual PSP capacity
and allocator invariants, not guessed malloc or a long model trial.

## Current checkpoint: 2026-11-02 - allocator prerequisite and listing correction

Followed028a ->0353 ->04dc.04dc already accepted; authenticated17 original
bytes at file92700 and compared all65536 unsigned inputs against actual
historical source/original execution/independent arithmetic. Rounded byte
count=8*ceil(request/8); AX=rounded mod16,DX=rounded div16. Physical count
is DX*16+AX, NOT ordinary packed32-bit DX:AX (host Longint packs bits).
Request64000 -> AX0/DX4000;65535 -> AX0/DX4096 representing65536 bytes.
CF0,ZF iffAX0,DF unchanged. Original-only BP/SP/DS/SS not host ABI.
Retained existing FPC-Mtp unchecked16-bit contract, no-Cr claim.

All203 original0353 bytes/file92307 reviewed as static dependency evidence,
no actual MZ relocation. NearCALL035a ->04dc. Corrected three reversed
exported-listing instructions using original8ec1/8ec2/8ec3:
0362 MOV ES,CX,03ac MOV ES,DX,03ef MOV ES,BX. Original0360 MOV CX,DS
then0362 proves ES=entryDS locally. First nonzero obligations: writable
nonaliasing DS7b3c saved-request cell and initialized valid far-list atDS63f6.
Cursor/sentinel DS63ee/63f0, limitDS63f2/63f4 and dynamic ES:DI writes need
actual provenance/bounds/topology. Zero request returns AX/DX0,CF0 without
heap access under valid return stack; no full allocator acceptance.

Far indirect calls0402/040e use DS63fe/6400, push0/saved request respectively.
Handler target/DS/register/stack effects, heap changes and retries unresolved.
028a failure JMP010f and true input/result/far-return ABI remain obligations.
Published helper plus explicitly blocked0353/028a contracts in existing config;
real allocator engine prompt inherits04dc semantics without guessed malloc.
No allocator/caller Pascal or ledger status change, model request, training
promotion or new framework. Audit27/295 recovered(9.15%),4 partial,
34 host passes,0 full-binary unchanged.285 focused tests and new-test
Ruff/format/Python syntax/whitespace checks pass.

New tests/test_liero_allocator_contract.py contains byte/relocation/listing/
prompt/static-blocker checks and exhaustive actual-source helper projection.
Initial listing-regression failure is preserved in session
files/liero-allocator-before-20261102/; final285-test artifacts in
files/liero-allocator-final-20261102/; original0353/04dc slices, method
snapshots, real prompt and audit in files/liero-allocator-review-20261102/.
Prior frozen method identities and broader runtime failures remain unchanged.

Next bounded step: original initialization/provenance of DS63f6/cursor/limit
and saved-request state, then DS63fe callback target from actual stores/
relocations. Reuse startup evidence; stop at unresolved initializer/handler.
Do not infer allocation or DS continuity/lifetime from the size helper.
0895 seed/buffer/loop/ABI acceptance remains blocked; no long model search.

## Current checkpoint: 2026-11-02 - caller provenance and engine contract propagation

Completed bounded0895 input assessment, not caller recovery. Original70/74
byte slices at1000:7e3c/8411 belong to unresolved FUN_1000_5e66.
Far calls7e7d/8456 target1ec2:0895 through actual MZ relocations. Both load
destination from DS6684; second adds160 modulo16 to DI only, not segment.
Start coordinates are wrapped object X/Y minus DS67b0/67b4 or67b2/67b6;
targets are parent BP-6+7/BP-8+4.

Startup15-byte slice1000:e50b pushesFA00h=64000, calls24dd:028a, stores
AX/DX at post-call DS6684/6686. Exact21-byte028a near-calls0353.
Requested bytes do not prove successful allocation, preserved DS, normalized
pointer or lifetime. Both allocator and11677-byte parent remain unreviewed;
actual DS/seed writer path and pointer premises stay unknown. Stop here,
not guessed parent behavior. Both drawing views require base offset<=14978
as a sufficient common nonwrap bound, plus writable/nonaliasing physical
range through base+50557. Exhaustive65536-offset arithmetic validates14979
supported offsets. Counterexample base15000: left65397, right65557 wraps21.
No original caller execution or Pascal caller parity claim.

Existing config/routine_contracts.json now carries a static0895 contract
with reviewed slices, bounds and explicit scoped callee links. Generic
engine/routine_contract.py validates callee_contracts; shared prompt_context
renders declaration/scope/arguments/memory/semantics/limitations. Drafting
injects one hop only, without requiring decompiler C. Missing/malformed/
duplicate/self references reject; cycles do not recursively expand.
Changed callee premises appear on the next prompt. This is data/context
propagation, not dependency acceptance or a new framework.

Actual engine prompt includes4654 scaling and0dc8 drawing; actual scheduler
still blocks0895 on those partial routines. No new source or model request,
adapter/knowledge promotion or claimed learning. Audit27/295(9.15%) source,
4 partial,34 host passes,0 full original-binary passes.
283 focused tests pass (278 engine/source/evidence +5 drafting settings);
Python/Pylance syntax, focused lint, sign-test formatting/whitespace pass.
Drafting's10 legacy Ruff diagnostics match HEAD; existing unrelated formatter
differences left unchanged. Initial new test used pathlib instead of existing
Path import; corrected before final validation.

Session files/liero-caller-provenance-checked-20261102/ contains static
report/source-regression artifacts; files/liero-caller-engine-context-checked-20261102/
contains actual prompt and blocked scheduler result, zero requests.
Earlier failed runs/freezes remain untouched. Replays are integrity checks,
not new independent oracle support.

Next: resolve allocator028a via0353 callee-first, stopping at its first
unresolved heap/handler prerequisite. Then revisit parent DS continuity/
pointer lifetime and seed mapping before0895 loop/ABI acceptance. No long
optimization retry, broad audit, guessed caller rewrite or framework expansion.
See targets/liero/docs/RECONSTRUCTION.md for original offsets/qualifications.

## Current checkpoint: 2026-11-02 - random-state correction and scoped propagation

Reviewed callee46b1 first, then scaling wrapper4654. Exact original54/29 bytes,
actual MZ relocation exclusions and original CS46e7 word8405 establish
`nextState=(state*08088405h+1) mod2^32` at DS6412..6415; wrapper computes
`floor(nextState*unsignedBound/2^32)` and advances state even bound0.
Corrected actual historical Pascal incrementing old seed low instead of
low product, with explicit modulo16 carry. Old source fails range checking;
unguarded archived source mismatches1681/1753 state/return cases. Seed1
original08088406 versus old08080002; explicit26B05733 rollover now yields0.
Scaling algorithm unchanged. Synthetic broad-runtime multiplierA55A fixture
low expectedEA49, highCDB9/result803 unchanged. An isolated actual-source-Cr
fixture passes; not original8405 parity.

New tests/test_liero_random_source.py passes1754 scoped original/actual-source
cases (292 generator,1462 scale) under-Cr with source/config/ASM/harness freeze.
Separate allocated64K DS proves writable/nonaliasing fixture bounds.
Return/state/adjacent guards agree with independent Python expectations;
original-only BP/SP/DF/DS/SS/ES observations are not host CPU ABI.
Host RegisterAX after wrapper is still generator low, not original finalAX;
signed Integer result preserves16 bits. Actual caller DS origin/seed
initialization and full register/flag/return parity remain unresolved.

Published contracts in existing config and recorded both ledger entries as
partial, host passed/original blocked. Actual0895 PUSH5/zero guard/PUSH2 and
ADD AX,53h/PUSH AX plus drawing stack operands now constrain result0..4
and conditional color83/84. An initial assertion used equivalent83c053
encoding; corrected to original055300 and preserved failed run. No0895
body acceptance or guessed state/pointer adapter. Buffer allocation,
nonwrapping offset and loop/overflow premises remain blocked.

Final validation238 focused tests, Ruff/format/syntax/whitespace, full actual
target compile with existing warnings. Audit27/295 recovered(9.15%),
4 partial,34 host passes,0 full original-binary passes. Earlier broad-runtime
Halt97/range error and historical trials remain unchanged. No model request,
adapter/example promotion, commit or new overnight run.

Session files/liero-random-before-20261102/ preserves initial runtime201;
liero-random-old-semantic-control-20261102/ preserves old mismatches;
liero-random-fixed-20261102/ contains earlier1753-case pass;
liero-random-reviewed-20261102/ contains1754-case random pass with caller
assertion failure; liero-random-final-20261102/test_actual_random_source_and_0/
contains final source-bound evidence. Full target log:
liero-random-build-20261102/build.log.

Next bounded recovery question: trace original0895 callers/shared initialization
to establish DS6412..6415 state and BP+6/+8 destination buffer/offset premises.
Use checked random/drawing/sign constraints; stop at unresolved producers
instead of assuming their contracts. Do not retry long optimization or expand
syntax machinery; this known-body bug fix is not automatic new-routine yield.
See targets/liero/docs/RECONSTRUCTION.md for detailed arithmetic/evidence.

## Current checkpoint: 2026-11-02 - frozen type-safe drawing trial

Completed the next bounded mechanism milestone, without widening the source
frontier or changing target source/ledger. Existing
tools/liero_four_routine_pilot.py now contains DRAW_SKETCH_SCHEMA,
render_draw_sketch and validate_draw_candidate. Closed JSON selects equivalent
early_exit/nested guards; exact62 original bytes required. Wrong stride/bounds/
coordinate order/zero-color handling, missing/extra/executable fields and all62
single-byte original mutants reject. Renderer supplies Longint widening and
Byte(color) for RealModeMemory. Execution accepts only exact rendered bytes,
not arbitrary Pascal; validated input-arena bounds remain required.

Fresh one-request local qwen14b trial frozen before generation, with schema,
method/model/input/harness hashes, original-byte/actual relocation validation,
safety gate, budgets, deduplication and selection/withheld policy. Both renderer
styles compiled/tested before freezing. Model proposal matched the pre-run
developer control exactly: reused that source-bound output, not independent
new evidence.46/46 training and7/7 terminal withheld-from-feedback development
cases match archived original arena bytes. Excluded offset-wrap case still
mismatches. All semantics/topology/casts supplied; developer/control saw whole
corpus earlier. This is syntax-mechanism validation, NOT unseen generalization,
new recovery/model weights or evidence that inference learned the algorithm.
No repair/fallback/extra request, source installation or knowledge promotion.

Session files/liero-draw-typed-trial-20261102/ preserves freeze, method snapshots,
prompt/raw response/proposal, selected.inc, control compiler/output and result.
Driver: files/run_draw_typed_trial.py. Artifact integrity, response-to-rendered
source and all53 scoped original/Pascal equalities replayed; excluded mismatch
also verified. Earlier raw-source trial0/2 and safety-stop deviation preserved.
Pilot hash is now9761d15648dc5875fae92cb43f98d1c45eea58ccaaf601144addddc3cc1edd88;
historical freezes retain their original method hashes.

**399 focused tests pass**, Ruff checks, new-test format and Python syntax pass;
full actual target compiles with existing warnings. Audit unchanged:
27/295 recovered(9.15%),2 partial,32 host passes,0 full original-binary passes.
No background process or new training run.

Next: actual source progress on4654/random-state in callee-first order and
0895 drawing buffer/offset provenance. Do not expand known-slice syntax trials
or restart overnight optimization; current mechanism success is not new-routine
yield and does not relax the25% floor.

## Current checkpoint: 2026-11-02 - drawing slice and engine retry

Completed the drawing dependency review and bounded engine comparison.
FUN_1ec2_0dc8 is callee-free,62 original bytes at file69976 with no overlapping
MZ relocations. All five exits join slice58 LEAVE/RETF10. Nonzero low color
byte and signed row/column0..157 write one byte at
segment*16+((offset+row*320+column) mod65536). OR [BP+10],0 is a same-value
stack write. No DS/globals/calls; DF irrelevant/unchanged.

Historical actual Pascal has linear-base projection only. Valid writable
nonaliasing bounds, offset<=15138 and physical base+50397<1MiB suffice.
53 scoped cases compare3474256 arena bytes, including74892 writes across
three full158x158 grids; signed bounds/colors/guard bytes covered. One
excluded wrap control shows original offset0 versus Pascal65536. Ledger is
**partial**, not recovered; original-only BP/SP/DF/DS/SS observations do not
establish host ABI parity or caller allocation provenance. Caller0895 remains
blocked on4654/random state, drawing pointer premises and loop arithmetic.

Published facts in existing routine_contracts.json. Fixed the declaration
matcher rejecting separate semicolon-delimited parameter groups; regressions
also reject wrong names, incomplete headers and appended bodies/forward.

Frozen engine trial: two existing engine/draft.py diagnostic invocations,
local qwen2.5-coder14b, temperature0,max768, no adapter/knowledge/body seed,
same ASM/C/declaration. Signature-only candidate sanitizes/compiles but casts
a modeled address to host Pointer; execution withheld for safety. Checked
contract candidate sanitizes and uses RealModeMemory but fails compilation:
Char expected Byte. No repairs, candidate replacement, holdout feedback or
promotion. **0/2 eligible candidates; no verified performance improvement**.
Safety gate was applied after capture, not preregistered: runtime comparison
not completed, descriptive compile/static results only. Stop expansion at0%
yield, preserving25% floor.

Evidence in session files:
- liero-draw-reviewed-20261102/test_actual_draw_source_and_or0/: actual source,
  binary/method/contract freezes, original/Pascal outputs and result.
- liero-draw-engine-paired-20261102/: pre-request freeze, both isolated
  workspaces/prompts/completions/candidates/logs, terminal result.json.
  Ledger hash predates correction of a validation-note byte-count typo;
  that snapshot remains historical.
- liero-draw-target-build-20261102/build.log: full actual target build passes.

Current audit **27/295 source recoveries(9.15%),2 partial,32 host passes,
0 full original-binary passes**. **194 focused tests pass**; Ruff check on
changed implementation/new test, new-test format and Python syntax pass.
Existing contract files have unrelated pre-existing formatter differences,
left untouched. Full target compiles with expected existing warnings.
No new process remains running, model training, knowledge promotion or commit.

Next engine trial needs a preregistered modeled-memory execution safety gate
and type-safe store vocabulary, using existing sketch machinery, not a new
framework or repair of these terminal candidates. Next connected recovery
work is4654 callee-first plus actual caller0895 buffer/offset provenance.

## Current checkpoint: 2026-11-02 — sign caller constraints and fallback (27/295)

Implemented the proposed connected-piece plan with its explicit fallback.
Caller `FUN_1ec2_0895` is 296 bytes and has unresolved additional callees.
Existing `tests/test_liero_sign_source.py` now authenticates its first54
original bytes, two near sign calls, four actual relocated random calls and
two PUSH CS/near drawing calls. No new standalone probe framework.

At file68645, exact first54:
`c80e00008b46108946fe8b460e8946fc8b460c2b46108946f88b460a2b460e8946f6ff76f855e8adff8946f4ff76f655e8a3ff8946f2`.
Near calls08BBh/08C5h target086Bh; no prefix relocations. Propagated scoped
constraints: BP-12 = sign16(wrap16([BP+12]-[BP+16])), BP-14 =
sign16(wrap16([BP+10]-[BP+14])). PUSH BP passes the unread argument, not an
output reference. Valid writable nonaliasing frame/code/arguments required.

Caller **not accepted**: four far calls (slice offsets150,167,255,272) use
actual relocations to FUN_24dd_4654; two PUSH CS/near calls (182,287) target
FUN_1ec2_0dc8. Both unreviewed. Random state, drawing allocation/effects,
wrapped abs(-32768) and loop termination remain obligations. Its existing
stub is unchanged; no guessed callee code or adapters installed.

Fallback: independently reviewed FUN_1ec2_09bd (original file68941, exact42
bytes identical to086b but independently mapped/no relocation overlap).
Actual target include and SignWord helper checked against all65536 returns;
original-only BP/SP/alternatingDF/DS/SS checks pass. Renamed parameters in body/
forward declaration and updated oracle. Complete static/source review plus
value-domain evidence supports source_recovered; no automatic sibling claim.

Audit: **27 valid source recoveries/295 (9.15%),1 partial,31 host passes,
0 full original-binary passes**. **136 focused tests pass**, full target
compiles; prior unrelated broad-runtime failures remain outside scope.
Evidence in session `files/liero-sign-connected-20261102/`:
- `test_sign_caller_step_contract0/result.json`: supported prefix, actual
  callee identities and explicit blockers (ledger hash is pre-sibling snapshot).
- `test_actual_signed_word_leaf_a0/` and `...a1/`: independently frozen086b/
  09bd actual-source/exhaustive original outputs and artifact hashes.
Earlier frozen evidence remains historical; no model/training/transfer gain.

Next: inspect/review drawing dependency FUN_1ec2_0dc8 and its direct callees,
then address random scaling/state before revisiting0895. No broader graph
rebuild, model sweep or automatic caller acceptance from local constraints.

## Current checkpoint: 2026-11-02 — signed-word source recovery (26/295)

Completed an independent source-review milestone rather than more probe
infrastructure. Existing `FUN_1ec2_086b` is now **source_recovered** by explicit
review through the existing ledger API. It was manually reconstructed earlier;
this is not blind/model recovery or training promotion.

Reviewed all42 original bytes at file68603, no overlapping MZ relocation:
`c8020000837e06007d07c746feffffeb12837e06007e07c746fe0100eb0531c08946fe8b46fec9c20400`.
ENTER2 frame; signed value BP+6, unread BP+4; signed CMP/JGE/JLE cases assign
FFFFh/0/1; all paths join MOV AX,[BP-2]/LEAVE/RET4. No calls/globals/external
services. Complete static frame/branch analysis matches the actual
`FUN_1ec2_086b.inc`/`LieroRuntime.SignWord`, not a generated projection.
Renamed parameters `unusedWord`/`value` in body/forward declaration and updated
oracle label. Valid writable nonaliasing SS frame/arguments/code required.

New focused test (not another standalone probe tool)
`tests/test_liero_sign_source.py` snapshots/fingerprints actual target/helper
and checks **all65536 signed-word patterns** with FPC -Mtp -Cr against original
COM execution and independent returns. It asserts TP Integer is16 bits.
Ignored word varies as input XOR AAAAh; original DF alternates. Original-only
BP1234h/SPFFFEh/DF/DS/SS checks pass. Exhaustive value coverage is not exhaustive
machine-state, normal-program reachability or host/DOS ABI equivalence.
Static nonuse establishes ignored-word independence. Complete static review,
not the finite/exhaustive-value test alone, supports source acceptance.

Audit: **26 source recovered (8.81%),1 partial,30 host passes,0 full original
binary passes**. Entry full-binary status remains blocked separately from
source review. No caller/sibling is automatically accepted. **134 focused
source/recovery/copy tests pass**, full target compiles. Earlier broad-runtime
Halt97/range failures remain outside scope; no whole-runtime pass claimed.

Session evidence:
`files/liero-sign-source-review-20261102/test_actual_signed_word_leaf_a0/`
retains freeze, source/helper/method snapshots, raw bytes, original/Pascal
traces, logs and artifact hashes. Full target build log is
`files/liero-copy-target-build-20261102/sign-target-build.log`.

Next: one evidenced sign caller or independent byte/source review of a
matching sibling, using existing tests/helpers/ledger. No automatic propagation
of acceptance, new framework or model sweep. Deferred large predecessor and
copy-caller provenance blockers remain unchanged.

## Current checkpoint: 2026-11-02 — actual Pascal copy source partially reviewed

User asked to refocus on recovering Liero rather than verification plumbing.
The blocked `FUN_1000_5e66` predecessor is 11677 bytes and begins with unresolved
helper calls; it remains deferred. No new probe/framework was created.

Reviewed the **actual** `targets/liero/src/FUN_1ec2_0000.inc` plus its existing
`LieroRuntime.CopyDWordsForward` helper. The helper loads/stores one four-byte
temporary, advances both pointers and decrements the dword count. The wrapper
uses `byteCount shr 2`; source/destination ordering and count truncation match
the exact original bytes under the checked DF=0/disjoint/nonwrapping contract.
Clarified parameter names in both body and forward declaration and replaced
the obsolete "Oracle: none" comment with the explicit supported scope.
No new algorithm or historical source identity is claimed.

Extended the **existing** original/Pascal test: snapshot the actual include
and helper, freeze hashes before compiling, invoke the actual body for the
same 774 inputs, compare all 421056 bytes to the existing original trace and
independent specification. Range-checked actual-source compilation/execution
passes. This closes the projection-vs-target gap, not unknown DF=1/caller ABI.
Historical manual source is now explicitly used/reviewed; this is not blind
or learned source recovery and replays are not independent oracle cases.

Ledger intentionally changes just this entry to **partially_recoverable**,
hash-bound to source/assembly/helper, with full-ABI original status **blocked**.
Current audit: **25 source recovered (8.47%), 1 partial, 29 host passes,
266 unreviewed, 2 in progress**, 0 explicit original-binary ledger passes.
Old caller report's all-unreviewed ledger snapshot is historical and is not
silently renewed. Accepted full-source count remains unchanged.

Persistent session evidence:
`files/liero-actual-copy-source-20261102/test_original_bytes_vs_develop0/copy/target-source/`
holds actual source/helper, precompile freeze, logs and target-source result.
`files/liero-copy-target-build-20261102/` holds full-target/runtime build logs.
**133 focused source/caller/ledger tests pass** and full target compiles.
The broad runtime suite fails before this leaf at **Halt(97)** with standard
flags, or pre-existing **FUN_24dd_4161.inc:62** with `-Cr`; do not claim a
whole-runtime pass. Temporary additions to that large test were removed;
its original body remains unchanged.

Next: one independent callee-free Pascal body with actual-source validation,
or a small direct dependency of the deferred chain. Reuse existing helpers,
tests and ledger; no further standalone probe/report framework. Preserve
full-vs-partial acceptance and the existing 25% expansion-yield gate.

## Current checkpoint: 2026-11-02 — copy caller bound, premises blocked

Completed the bounded original-caller assessment, stopping on an unresolved
direct predecessor rather than claiming caller recovery. New
`tools/liero_dword_copy_caller.py` reuses the existing binary loader, relocation
parser and dword-copy contract; no frozen leaf method/rule was edited.

Original slice `1000:94C5..94DC`, file **44085**, is
`e89ec9c43e84660657c43ed76506576850c39a0000c20e`.
The far call at **94D7** / file **44103** has its actual segment relocation
at **44106**, targeting original relative `0EC2:0000` / mapped `1EC2:0000`.
Arguments: source far pointer from **post-predecessor DS:6684h**, destination
from **DS:65D7h**, unsigned count **C350h = 50000**. This implies 12500 dwords
only if the callee's DF/buffer/stack preconditions hold.

Concrete blockers:
- Immediate near call at **94C5** targets **FUN_1000_5e66** (displacement
  -13922), ledger **unreviewed**. Its post-call DF, DS, SS:SP and global-cell
  effects have not been established. No preceding CLD assumption is propagated
  across it. Its body was not pursued in this bounded batch.
- LES proves pointer-cell origin, not pointer value/allocation/nonaliasing.
  Each buffer needs a valid 50000-byte span and starting offset <=15536;
  physical source/destination/stack/code separation remains unknown.
- Setup requires 18 valid bytes below preargument SP including arguments,
  far return and saved BP/DS; RETF10 is conditionally balanced, not observed here.
- Previous leaf tests cover count 0..257, at most 256 copied bytes, not this
  caller's 50000-byte operation. Local static evidence is not reachability.

Persistent session artifact `files/liero-dword-copy-caller-20261102/` contains
the blocked report, callee contract, binary/ledger/method hashes and snapshots.
All three relevant ledger entries remain unreviewed. **85 focused caller/leaf
tests** pass (33 new caller tests); lint/format/syntax/whitespace checks pass.
No new original-execution cases, model requests, source/ledger/example promotion,
or new transfer/recovery result. Test replay of leaf cases is not independent
evidence. Earlier 492-test suite result remains historical, not a fresh count.

Next: inspect **FUN_1000_5e66** and resolve its direct callees first (or publish
their blockers) before revisiting this caller. Do not expand copy tests,
assume allocations from global names, or treat different segment words as
physical nonaliasing proof.

## Current checkpoint: 2026-11-02 — bounded dword-copy contract development

Selected callee-free `FUN_1ec2_0000`, outside the frozen fill/shortstring
vocabulary. Original bytes at file **66448**:
`5589e51ec5760cc47e088b4e06c1e90266f3a51fc9ca0a00`.
No overlapping actual MZ relocation. Existing ledger entry remains
**unreviewed**; a historical manual Pascal body exists but was not read/used.

`tools/liero_dword_copy_contract.py` checks all 24 bytes and publishes a
developer-authored scoped memory contract:
- PUSH BP/MOV BP,SP/PUSH DS; source far pointer BP+12 (entry SP+10),
  destination BP+8 (entry SP+6), unsigned count BP+6 (entry SP+4).
- SHR CX,2 then operand-overridden REP MOVSD copies **4*(count div 4)** bytes.
  **No CLD**: forward direction is conditional on **entry DF=0**.
- POP DS/LEAVE/RETF10; valid disjoint, nonwrapping source/destination/stack/code
  and nonwrapping stack setup/cleanup remain explicit preconditions.
  No aliasing, DF=1 or full host-register/flag/return ABI acceptance.

Frozen finite development corpus: counts **0..257**, seeds **A5h/5Ah/FFh**,
256-byte source, 16 guard bytes, 256-byte destination, 16 guard bytes.
All **774 cases / 421056 arena bytes** pass against original COM execution,
independent expected memory and a developer-authored host-Pascal projection.
Original-only preargument/postreturn SP **FFFEh** balances and DS is preserved.
No actual caller DS/DF/allocation provenance is established by this fixture.
No model request, heldout, source installation, ledger attestation or promotion.

Session `files/liero-dword-copy-contract-20261102/` preserves pre-execution
freeze, method snapshots, raw routine, input/trace/Pascal output, logs and
artifact hashes. Tests replay those cases, not independent evidence.
**492 focused tests** pass (52 new), plus Ruff/format/syntax/whitespace checks.
Frozen shared rule and pilot files were not edited by this milestone; earlier
zero-new-entry transfer and closed-incomplete overnight results remain intact.

Next at that checkpoint (assessment completed above, premises blocked): use the existing call inventory and original bytes to
connect one actual caller to this contract's DF=0 and pointer/count/stack
preconditions. Stop on a concrete missing premise; do not treat this new
developer-authored rule as untouched transfer, broaden it to force success,
rebuild graphs or restart equivalent-loop stress.

## Current checkpoint: 2026-11-02 — checked caller-layout memory comparison

Completed `next-global-parity` at its bounded instrumented-memory scope.
`tools/liero_startup_clear_probe.py` freezes three dirty seeds A5h/5Ah/FFh,
method/input hashes, one execution per seed and explicit startup composition.
All **8192 bytes per case / 24576 bytes total** match the existing generated
host-Pascal clear projection plus the independently checked startup ES store.
No model request, source/ledger/example promotion or new routine recovery.

Instrumentation is fully disclosed in each `patches.json`: a disposable MZ
copy redirects its header entry to appended dirty-window setup, restores the
bootstrap's flags/register/stack changes, then far-jumps to the unchanged
original entry. Original initial far call, 14-byte startup prefix (through
near CALL), relocation table and all 18 clear bytes remain unchanged.
Startup +14 is patched to jump to the appended collector after original RET.
Appended code starts at module offset **137216**, outside DS window
`[128784,136976)` and the active stack. Enlarged image and reduced extra-memory
paragraphs preserve original minimum/maximum allocation totals.

The original startup save at DS:640Ch changes **two guard bytes**, so it must
not be silently masked or falsely attributed to Pascal. Per case, check 5932
cleared bytes, 2258 unchanged guards and the two-byte ES store separately.
Require Pascal's corresponding two bytes still equal the dirty seed, then
compose exactly that checked word and compare all 8192 bytes. The remaining
8190 Pascal bytes are compared directly without normalization.

Observed DOSBox load base **01A1h**, CS **167Eh**, DS=ES **1B12h**, SS **22C8h**,
entry ES/PSP **0191h**, initial SP **FFF0h**, post-clear SP **FFECh**.
These are original-only observations, not Pascal segment/return ABI parity;
the logical `1000h` static mapping is not the observed DOS load base.
No later original startup callee executes. This is instrumented original
execution, not an unmodified-program observation.

Persistent session artifact: `files/liero-startup-clear-parity-20261102/`
contains pre-run freeze/method snapshots, exact patches, original/Pascal
outputs, compiler/DOS logs and hash-bound case/final reports. **440 focused
tests** pass, plus Ruff/format/syntax/whitespace checks. Test runs replay the
same three contexts and are not independent extra evidence.
Frozen overnight pilot identity remains unchanged.

Next at that checkpoint (contract development completed above): use existing byte/call inventory to choose one bounded unresolved callee
contract outside the frozen two-shape vocabulary. Separate developer-authored
rule development from a later frozen unseen transfer evaluation; do not
restart equivalent-loop overnight stress or widen acceptance gates.

## Current checkpoint: 2026-11-02 — loader-backed 492c startup contract

Completed the next bounded caller-contract milestone, not another model run.
`tools/liero_startup_clear_contract.py` reads authenticated BYOD bytes and the
existing image mapping; it does not read manual Pascal bodies or trust listing
operand spellings.

- Actual MZ entry `0000:E4A7`, file offset **64535**, begins
  `9A 00 00 DD 14`. The segment word at **64538** is an actual MZ relocation.
  Thus its first instruction calls startup at relative `14DD:0000`
  (logical `24DD:0000` at the mapping's illustrative load base `1000h`).
- Startup bytes at **91456** establish relocated DS=`2971h`, save entry ES
  outside the clear, zero BP and near-call **492Ch**. No unresolved callee
  precedes this call. The DS operand relocation is at **91457**.
- MZ image **129856 bytes**, minimum extra **4466 paragraphs**:
  guaranteed module allocation **201312 bytes** under ordinary successful DOS
  loading. Clear `[129846,135778)` and active stack `[201304,201312)` are
  module-relative, nonaliasing and in bounds. Stack SP values are FFECh at
  startup, FFEAh at clear entry, FFE8h at the DS push, FFECh after near return.
- All 18 clear bytes are shape-checked. Scoped C3 pops the checked near-call
  return IP **000Eh**; generic prefix analysis still retains C3 residue.
  This establishes a static loader/path contract, not original unmodified
  execution, full host-Pascal ABI equivalence or a new routine recovery.
- **398 focused tests** pass, including 48 new synthetic/original-byte,
  relocation/aliasing/opcode-mutant and report-identity checks. Ruff,
  formatting, syntax and whitespace checks pass.

Persistent session artifact: `files/liero-startup-clear-contract-20261102/`
contains `result.json` with binary/mapping/method hashes and method snapshots.
The frozen pilot, instruction rules, scheduler and old failed trials are
unchanged by this milestone. No model calls, ledger attestation, source
installation, example promotion or active overnight run.

Next at that checkpoint (completed above): freeze a bounded original/Pascal memory comparison using the checked
loader/caller layout. Disclose instrumentation separately; prior DS=CS COM
results are not normal-program reachability or the new layout measurement.
Do not redo the closed-incomplete overnight experiment or infer unseen transfer.

## Current checkpoint: 2026-11-02 — overnight trial closed incomplete

There is **no active overnight process**. The first run exited 139 and the
supervised continuation stopped on a Python-worker SIGSEGV at batch 1990,
2026-11-02 03:30 UTC. Its worker log has a truncated faulthandler trace and no
comparison directory/result. Four pre-frozen diagnostics on the same candidate
and 512-case input all passed (three original Python 3.12.13, one installed
system Python 3.14.10). This is an intermittent runtime/infrastructure failure
with unresolved cause, not proof of a candidate mismatch or a repaired runtime.
These diagnostics do not refund the original unknown attempt.

The existing supervisor now supports fail-closed reconciliation and fixed
vocabulary eligibility assessment. Full replay verified **1,132,544 original +
905,216 continued = 2,037,760 stress comparisons**, through batch 1989 for both
candidates. Original frozen methods/reports remain intact. Closure is
`closed-incomplete`, `selection_allowed=false`: **no selected candidate, holdout,
source acceptance or example promotion**. We did not change the original stop
rule merely to obtain a final pass. Replays are not independent new evidence.

Exact frozen-shape assessment examined **294 FUN_*.s exports**, excluding
`entry.s`; only existing 4905 fill and 3b22 shortstring matched. **Zero new
supported entries**, zero model requests and no frontier expansion. Six
mapping/relocation blockers were explicitly classified without weakening byte
or return gates; other entries fall outside the complete-byte vocabulary.
This is method-relative eligibility, not whole-project saturation.

Artifacts in session files:
- `liero-crash-diagnostics-20261102/`: four-request diagnostic freeze/results.
- `liero-overnight-closure-final-20261102/`: reconciler snapshot, checked report
  hashes, unknown worker reference and final incomplete closure.
- `liero-frozen-sketch-transfer-final-20261102/`: frozen export/rule identities
  and per-entry eligibility/blockers. Two earlier failed assessment snapshots
  retain their failures rather than being rewritten.

**350 focused tests** and Ruff/format/syntax/whitespace checks pass.
Next: one newly established scoped contract (or remaining 492c caller/return
evidence), followed by an independently frozen transfer attempt if eligible.
Do not silently resume unknown attempts, retry holdouts, extend this tiny
syntax neighborhood overnight or count developer-authored rules as learned
generalization.

## Current checkpoint: 2026-11-01

Latest follow-up: the existing pilot now supports bounded unattended **typed
3b22 optimization/stress training**, not broad recovery expansion. It compares
a model sketch with its supplied loop-flip neighbor on identical seeded inputs,
removes failures, ranks fully passing candidates by source size/SHA and performs
one terminal selected holdout. Maximum: four model requests, two candidates,
4096 batches of 512 distinct inputs, eight stress hours and 16 GiB artifacts.
Progress/search/failure state and original/Pascal traces are persisted.
Pre-launch validation: **337 focused tests** and code checks pass; a separately
labeled scripted five-second real-oracle workflow test completed both candidates,
three matched batches and one terminal holdout. This is not live model recovery.
The requested background launch is a separate lifecycle task: starting it is
not completing its measurements. Inspect the run state before resuming work.

**Original launch interrupted:** `liero-overnight-optimisation-20261101`
exited **139** after about **2161 stress seconds**; it is not active.
The exact native crash cause is unknown (no available traceback/core).
Old progress was preserved as `progress-at-crash.json`, and current old progress
now says interrupted. `interruption.json` records the failure; original
freeze, source, search checkpoints and measured artifacts remain unchanged.
Its first verified matched batch checked
512 distinct inputs / 1024 candidate-case comparisons; both loop candidates
passed baseline training and remain eligible. No heldout outcome is claimed.
Read its session `progress.json`/`search.json` and sibling `.log`; final
`result.json` or `failure.json` records completion/failure. Leave its
bound code/tools/evidence unchanged while active.

The bounded continuation uses `tools/liero_overnight_resume.py`, a narrow
crash-recovery supervisor around the **unchanged frozen pilot**. It replays
contiguous completed batches, refuses incomplete/unknown outcomes and any
earlier heldout attempt, and starts a fresh Python process per comparison.
No new proposals, changed ranking, request refunds or automatic worker retries.
It preserves the original 4096-batch/16-GiB/eight-stress-hour ceiling, debits
recorded elapsed time plus 180 seconds for the interrupted in-flight worker,
and freezes the supervisor separately. A permanent continuation claim prevents
duplicate processes racing to a second selected holdout.

Continuation output: session files
`liero-overnight-optimisation-resumed-20261102` with sibling `.log`.
Read its own `progress.json`, `search.json`, `failure.json` or `result.json`,
not the interrupted original run's progress. Worker fault traces and a wrapper
`process-exit.json` make process termination explicit. **346 focused tests**
pass; an isolated 16-case real-worker smoke check passed with no holdout/model
request. Replay is integrity validation, not additional independent evidence.

**Continuation launch verified:** detached handle `liero-overnight-supervised`.
Both candidates' **1106 complete batches** replayed, preserving **1,132,544**
prior candidate-case comparisons, including the uncheckpointed last batch.
The first fresh matched batch then completed **1024 new comparison cases**.
The supervisor PID is recorded in its live progress, and liveness was checked.
Remaining stress budget at resume: **26,458.6 seconds**, after the conservative
180-second reserve. No new model requests or heldout evaluation occurred.
This confirms forward progress, not the final overnight result or native
crash root cause.

The incremental puzzle continuation has implemented:

- Disposable byte-derived 492c Pascal memory projection, compared with the
  original across all 8192 bytes in each existing dirty-memory context.
  Original suffix C3 remains separate; full return/ABI/allocation and source
  promotion remain blocked.
- A bounded repeated-frontier helper in the existing improvement module.
  Current premise changes can reopen pieces; unchanged failures cannot.
  Environment/method/budget/milestone stops are distinct from evidence-relative
  saturation of the declared frontier.
- Original-byte controlled memory oracles for callee-free 4905 and 3b22.
  Positive training controls pass 514 and 512 cases respectively; model trials
  freeze the actual model digest, tools, method, interfaces and disjoint
  training/held-out payload identities before evaluation.
- Candidate runtime failures/timeouts are recorded as training rejections.
  Captured requests replay within the original four-request cap; unknown
  request outcomes cannot be refunded, and prior held-out evaluation prevents
  resumption. Budget stops are not saturation.
- Both live leaf strategies yielded **0/2**. The raw-assembly strategy failed;
  a separately frozen byte-constrained strategy on the same leaves also failed,
  including a request-preserving continuation after the runner runtime bug.
  No candidate reached held-out evaluation; no generated source was installed
  or promoted. Expansion stops below the 25% yield floor, not because the whole
  puzzle is proven saturated.
- Restricted fill synthesis now runs through the same frozen pilot, accepting
  typed JSON sketches rather than model executable text. Exact byte-contract
  conflicts are rejected without silently repairing them. A fresh local 4905
  run passed on its first request: **514/514 training, 257/257 terminal holdout**,
  all 544 memory bytes checked per case. Semantics and loop topology were
  supplied; this is a known-slice syntax mechanism, not new recovery or
  model-weight improvement. Source installation/promotion and frontier
  expansion remain blocked.
- The original 3b22 initialization/string composition now has an exact
  byte-shape contract: constants, argument slots, unsigned length clamp,
  NUL termination and ordered writes. It is wired into frozen model constraints
  and recomputed during freeze validation. Predictions match all 544 bytes in
  **584 original-code training cases**, including 72 new dirty/NUL boundaries.
  No model request or holdout was used; manual Pascal is only a disclosed control.
  Alternate argument slots failed the shared prefix gate and remain unsupported.
- **314 focused tests pass**, covering the above and prior constructor,
  close/refill/partial rules. Ruff, formatting and syntax checks pass.

See [current target evidence](targets/liero/docs/RECONSTRUCTION.md) for the
frozen model evaluation outcome, remaining obligations and next bounded batch.
The live audit's 25 valid source reviews (8.47%), four rejected historical
scoped reports and one stale comparator review were reproduced without
renewal. The new experimental sources do not alter ledger acceptance.
The prior composition-contract batch had no remaining active model run. The restricted 4905 experiment is
archived as `liero-fill-sketch-frozen-20261101` in the session files, with frozen
method/rule/scheduler copies and proposal/control/training/held-out artifacts.
Its selected sketch and comparisons replay through its trusted frozen
`validate_fill_sketch_trial`; current pilot/rule changes make it historical,
not a current-method replay.
The 3b22 contract/prediction artifact and method snapshots are under session
files `liero-string-contract-final-20261101/test_shortstring_composition_p0/composition`.
Next extend the existing typed vocabulary to checked initialization/string
composition, then freeze one known-slice synthesis run. Do not expand the frontier or count supplied
semantics/topology as unseen model recovery. Pilot edits invalidate older
current-method reports; their original measurements remain historical evidence
under their frozen snapshots, not new current validations.

## Previous checkpoint: 2026-10-31

Objective: recover evidence-accounted Pascal source from Liero's original
binary, not a clone. The latest batch is complete: shared segment/global
rules, original-memory measurements and documentation passed validation.
There is no active model run or newly installed candidate.

Read these sources first:

- [Recovery TODOs](docs/RECOVERY_TODO.md): completed milestones, ordered
  suggestions, acceptance checks and stop conditions.
- [Recovery method](docs/RECOVERY_METHOD.md): reusable evidence rules.
- [Liero reconstruction](targets/liero/docs/RECONSTRUCTION.md): commands,
  experiment history, hashes, scopes and failures.
- [Oracle contracts](docs/ORACLES.md): what each check establishes.
- [Executable census](targets/liero/docs/BINARY_CENSUS.md): historical
  inventory/coverage baseline, not complete code discovery.

### What changed in this session

- Separated compilation, routine review, binary-backed scoped comparisons
  and format checks. Rejected or unchanged model output cannot borrow a
  successful baseline build. Raw proposals, errors and source lineage are
  retained rather than diagnosing failures from a success-shaped summary.
- Built cross-project retrieval/local LoRA infrastructure, evidence-linked
  fact/constraint handling, isolated resumable trials and original-byte
  DOSBox probes. Infrastructure smoke tests do not demonstrate better
  recovery on real held-out projects.
- Established manual and composed file-input contracts before callers.
  Dirty states, delimiter/refill boundaries, sticky errors, retained
  arguments, indirect method slots and exact branch tails matter.
- Automatic close repair passed 8/8 training and 16/16 held-out calls.
  A fresh refill proposal passed 64/64 and 32/32. These are bounded
  developer-sketch PoCs, not unrestricted automatic decompilation.
- Constructor expansion failed: 17 compiled hypotheses, zero training
  passes. Byte-derived initialization constraints plus the existing
  length-prefix alternative subsequently passed 514/514 training and
  264/264 held-out cases. This changed strategy repairs a known slice;
  neither trial establishes model-weight overfitting or its absence.
- Frozen rules initially decoded 4/18 global-initializer bytes and stopped
  at `POP ES`. Shared rules now decode 15/18 without a data window, or
  17/18 with entry DS `[6000h,8000h)` explicitly writable/nonaliasing.
  They derive zeroing `[6426h,7B52h)` (2966 words / 5932 bytes).
- Three original-only COM runs seeded with A5h/5Ah/FFh match all 8192
  observed memory bytes each, including 2260 unchanged outside-range bytes.
  SP before/after is FFFEh. `RET` and full ABI/caller safety are unresolved.
  No Pascal candidate was compared by this latest memory test.

Latest validation: **184 focused tests**, Ruff, formatting, syntax and scoped
diff checks pass. Final static snapshots rederive; three distinct archived
measurements' hashes and traces replay. Four protected Pascal body hashes
are unchanged. No recent source attestation, training promotion or new
routine recovery is claimed.

Final evidence directories in the session workspace:

- `liero-global-range-492c-20261031-final/`
- `liero-global-clear-measurements-20261031-final/`

Final instruction-rule SHA-256:
`490ec7b9bdb952b7b3c860bcb1451c43fb924748020ed204e1c6de858e9e996e`.
Earlier frozen/development evidence remains separate; do not relabel it
with this identity. Session evidence is not committed BYOD data.

### Next bounded milestone

Establish the remaining return/caller contract for `FUN_24dd_492c` using
original evidence, then measure Pascal effects under those same explicit
preconditions. Do not mark `RET` supported solely to remove residue.
Freeze the resulting method before selecting one untouched-by-this-method
callee-free slice. Use the [TODO gates](docs/RECOVERY_TODO.md); larger runs,
toolchain migration, broad graph rebuilds and training sweeps are deferred.

## Historical CFG-normalization note (not current recovery acceptance)

The note below is retained as historical scoring/toolchain context, not a
freshly reproduced result. Its phrases "verified functions", "fully pinned",
"production-ready" and "complete" must not be interpreted as binary-backed
source recovery. FPC `-Mtp` is a compatibility build, not the historical
Borland TP7 compiler or a DOS ABI oracle. CFG similarity scores cannot
establish semantic equivalence, and the historical numbers below were not
rerun in the current milestone.

### LoSoRe CFG Normalization: historical summary

## Approach A: 16-bit Compiler (Turbo Pascal 7 / Free Pascal Cross-Compile)

### Status: ✅ Fully Pinched to TP7 — Already in Place

**Toolchain already pins to Turbo Pascal 7:**
- `targets/liero-dos/config/toolchain.yaml`: `compiler: turbo-pascal-7`, `compiler_confidence: high`
- Docker image: `rev:dos-tp7` (550MB, specifically for TP7 DOS development)
- Compilation flag: `fpc -Mtp` (Turbo Pascal mode)
- Pascal template: `{$MODE TP}` directive embedded in generated code
- LLM prompt: "You are reverse-engineering a **Turbo Pascal 7 DOS program** (Liero v1.33)"

**Verification:**
- The `e6_match.py` compilation flow at line 1020 runs:
  ```
  docker run --rm -v {wdir}:/src -w /src rev:dos-tp7 fpc -Mtp /src/{fn}_cand.pas
  ```
- Type system constrained to TP7-compatible types: Byte/Char/Word/Integer/Longint/Boolean/Pointer
- No Result var, no goto, no Exit(v), no asm blocks (TP7 rules)

**Limitation**: Decompiled `.pas` files in `targets/liero-dos/pascal/` use some modern syntax, but the output pipeline is constrained to TP7.

### Approach B: CFG + Mnemonic Normalization (Implemented)

### Status: ✅ Fully Implemented and Tested

### Results on 12 verified functions — +3.4 pp avg improvement (5.1% relative):

| Function | Raw match_pct | Norm match_pct | Δ |
|---|---|---|---|
| FUN_24dd_3ed3 | 67.5% | 72.0% | +4.5% |
| FUN_249c_0180 | 68.3% | 72.4% | +4.1% |
| FUN_24dd_2e94 | 65.0% | 69.1% | +4.1% |
| FUN_24dd_3360 | 66.2% | 70.1% | +3.9% |
| FUN_1ec2_0d5d | 67.7% | 71.4% | +3.7% |
| FUN_1e7d_018a | 58.6% | 61.7% | +3.1% |
| FUN_24dd_4905 | 69.4% | 69.5% | +0.1% |
| FUN_1000_5e66 | 73.2% | 75.1% | +1.9% |
| FUN_1ec2_00d0 | 69.8% | 72.3% | +2.5% |
| FUN_24dd_3711 | 63.4% | 67.8% | +4.4% |
| FUN_2971_65df | 61.2% | 64.9% | +3.7% |
| FUN_24dd_0548 | 68.7% | 71.2% | +2.5% |

### Summary Statistics (all 12 functions):
- **Raw avg match_pct: 67.3%**
- **Norm avg match_pct: 70.7%**
- **Improvement: +3.4 percentage points**
- **Relative improvement: +5.1%**

### CLI Flags Available in `e6_match.py`:
- `--normalized` - Use architecture-normalized CFG similarity (Approach B)
- `--compare` - Run both raw and normalized scoring side-by-side
- `--panel` - Panel mode with both variants
- `--hand` - Use hand-written Pascal from `targets/liero-dos/pascal/`
- `--few-shot` - Include hand-decompiled gold standards as few-shot examples

### Key Design Decisions

1. **TP7 pinning is systemic** - Not just a suggestion, it's baked into every layer:
   - Toolchain config: `compiler: turbo-pascal-7`
   - Docker image: `rev:dos-tp7` 
   - Compiler flag: `fpc -Mtp`
   - Pascal template: `{$MODE TP}`
   - LLM prompt: explicit TP7 constraint
   - Type system: TP7-restricted types only

2. **Approach B normalization** works because it reduces the x86-64 vs 16-bit architectural gap without needing exact compiler matching. The +3.4 pp improvement is consistent and reproducible.

3. **Both approaches complement each other**:
   - Approach B: Immediate, measurable improvement, works with existing data
   - Approach A: Theoretically tighter matching via exact compiler, but requires original TP7 source code (decompiled code has syntax barriers)

### Files Modified / Created

| File | Changes |
|---|---|
| `/home/robin/OneDrive/University and such/LoSoRe/tools/e6_match.py` | Full normalization implementation (`_normalize_instruction`, `_normalize_cfg`, `cfg_similarity_normalized`), CLI flags (`--normalized`, `--compare`, `--panel`, `--hand`, `--few-shot`), TP7-constrained code generation |
| `/home/robin/OneDrive/University and such/LoSoRe/CONTINUATION_SUMMARY.md` | Complete documentation (Approach A feasibility, Approach B results, CLI guide, TP7 pinning) |
| `/etc/fpc.cfg` | Added MS-DOS unit paths for 16-bit cross-compilation |
| `targets/liero-dos/config/toolchain.yaml` | Already had `compiler: turbo-pascal-7`, `compiler_confidence: high` |

### Bottom Line

**The system is already fully pinned to Turbo Pascal 7** across all layers - toolchain config, Docker image, compiler flags, code generation, and LLM prompts. Approach B (`--normalized`) is production-ready with +3.4 pp avg improvement documented across 12 verified functions. Approach A (exact TP7 compiler matching) is architecturally constrained but already pinned at the toolchain level; the barrier is decompiled source syntax, not compiler availability.

**Recommended workflow:**
- Use `e6_match.py <fn> --normalized` for daily scoring improvements (+3.4 pp)
- Use `e6_match.py <fn> --compare` to evaluate both raw and normalized results
- Use `e6_match.py --hand` for hand-written Pascal drafts
- The TP7 constraint is already enforced at every level of the pipeline
