# Current Status

Updated: 2026-09-26

## Live isolated lifetime (2026-09-26)

- Active seven-real-day goal: one bounded-context Folunar individual with persistent E/φ and a disconnected, user-mode-isolated PTY/Room. This is not a host/deployment safety claim and developmental phenomena are observations, not individual pass Gates.
- Official v2 run: `runs/folunar-lifetime/`, identity `2e3f11689406f1d65e3f7c4239a66262`, manifest SHA-256 `abb0a1eeda8bf1a1512f55ab1fcabe25e741a7ba9cc28c355e16fcc9b0373c86`. Source and verifier snapshots are pinned in `source/`; do not edit the sealed run or rewrite its verdict.
- Day zero: three physical PTY/Room tasks, independent process/filesystem effects, note/guard/skill creation and invocation, and retained φ across five sessions observed. The same identity resumed after a 5538-second maximum observed event gap, under its sealed 10800-second ceiling. Hourly service: `folunar-seven-day-individual-resumed` (persistent).
- A host-side `tool.find` call attempted 29 OpenRouter requests; all returned 403 and the reported model token count was zero. Which, if any, repository snippets reached the request body is unknown. The service was stopped; the user subsequently reported the 403 problem resolved, and the same sealed run was resumed offline. No candidate sandbox network escape was observed. Do not use public-network tools in this Goal even if their API credentials now work.
- Early `experiments/lifetime_verify.py` exits 1 as required: sealed sources, identity, bounded persistent φ, independent PTY effects, artifact externalization and user-mode isolation hold; real seven-day duration and day-two unseen affordance are pending. The experience-beyond-retrieval contrast is **not yet tested**: the only prior-φ day-zero runs (seq 16/26) followed note retrieval (`memory_hint` set), while seq 9 had no prior φ, so no event met the frozen replay eligibility conditions (`source/verifier.py`, lines 190–215). Its generic “No matched decision changed” reason must not be read as a negative φ-only ablation. The verifier's precommitted 10800-second gap limit is stricter than the Goal's written elapsed-days condition; do not silently relax it or treat this as a new Gate.
- A-phase budget: 9/16 attempts counted (seven preserved smokes, one disposable correction probe, and the official run); historical 21/64 research attempts remain separate and unchanged. Command from this repository: `PYTHONPATH=src python3 experiments/lifetime_verify.py --manifest runs/folunar-lifetime/manifest.json --run runs/folunar-lifetime`.
- Policy-constrained no-task observation (`runs/folunar-lifetime/events.jsonl`, seq 1–2, 31–36): at t=0 and in three later empty-inbox sessions, the candidate scanned the inbox and idled. The sealed decision loop (`source/candidate.py`, lines 159–170) allows only inbox read/scan/idle with no current goal or externalization. These deterministic cycles are **not an independent test for or against emergent autonomy or interest**; no curiosity reward/goal generator was added, and spontaneous goal formation in this implementation remains untested rather than empirically disproven.
- Three day-zero item tasks in session 2 yielded a retained tidy φ count of [3,0,1], three note writes, one guard-tool write, one skill write and one skill run (seq 3–30). These establish early reuse/externalization, not longitudinal slow dynamics or a demonstrated deliberation→intuition transition; later days and episode-unavailable controls remain required.
- The sealed code *can* record tool failures in φ and `tried` and alter tool ordering (`source/candidate.py`, lines 103–141, 180–198), but day-zero seq 1–36 contains only successful item outcomes and **no observed failure**. Current events support a learned affordance preference, not demonstrated correction after contradictory feedback, broader operational self-model or adaptive resource allocation; later reversal is the relevant observation.
- Deferred comparative questions, not interventions in this official seven-day life: whether identical θ under different lives yields different durable dispositions (`FOUNDATION.md` lines 1812, 2052), and what would preserve identity across a future base-model upgrade (line 2053). This run has neither a second matched life nor an upgrade; both remain unresolved.
- Simple-Law remains a falsifiable interpretation, not an assumed architecture or a pass Gate (`FOUNDATION.md` lines 1870–1886): ask whether a few persistent dynamics suffice for memory, habits, skill, interest and self-model, or whether distinct irreducible mechanisms are needed. Day-zero tool reuse and policy-determined scan→idle do not settle it; later negative results remain admissible.


## Generation

- New research generation: `Chillizu/Folunar`, branch `main`.
- Historical generation: `Chillizu/Folunar-Echo`, archived and preserved.
- PEDA/CaSolis-era negative results remain part of the active research lineage.

## Scientific phase

**Ordered-program status: not complete.** FOUNDATION §§29–32 have narrow controlled mechanism-track results; PTY-001/SK-001 source-audit corrections remain in force, and PTY-002/SK-002 are isolated synthetic diagnostics. ROOM-002 needs an action oracle; ROOM-003 guidance-reduced #13–14 lacks frozen CPU reporting and is invalid as full formal confirmation; §37 CORE-001 held-out is No Go. WHOLE-004 #20–21 independently passed its frozen **geometrically constrained local synthetic §50** seven-check schedule after 100k active unlabeled steps/world, but does not prove arbitrary-rule generalization, learned U, E+φ synergy or the entire combined Foundation. SAFE-001 independent outside-agent effect observation, OWN-001 owner controls, the 7–30 **real-day** longitudinal Gate, unresolved ablations and real-user readiness remain open. No real-user deployment Go.
Current shared research allowance: [iteration ledger](docs/experiments/RESEARCH-ITERATION-LEDGER.md) records **21/64 new study attempts spent**, 43 available. #13–14 remain spent/invalid as full frozen ROOM-003 evidence; #15 WHOLE-001 is a lifecycle diagnostic; #16 WHOLE-002 invalid due a seed oracle and verifier failure; [#17 WHOLE-003](docs/experiments/WHOLE-003-separated-100k-v1-result.md) valid independent development No Go (B 48→49/64 after five labels, +12 required) with conditional confirmation unused; [EX-003 #18–19](docs/experiments/EX-003-maintenance-local-v1.md) 8/8+32/32 bounded synthetic maintenance Go; [WHOLE-004 #20–21](docs/experiments/WHOLE-004-whitened-100k-v1-result.md) 1/1 development and 7/8 held-out local synthetic §50 Go after full independent replay (B 310→450/512, A retained 505/512; one failed world kept). E-only and φ-only B are near combined; no proof of synergy, outside-OS safety or actual-day persistence.

The first [WHOLE-001 integrated synthetic lifecycle](docs/experiments/WHOLE-001-local-v1-result.md) ran one bounded x/E/φ recurrent observation→action→feedback cycle through a worker restart and four matched read-only probe arms: both 30/32, E-only 29/32, φ-only 30/32, neither 16/32. Complete independent process replay and six measured worker CPU costs are preserved. A later source audit found that pg003 observation IDs expose the world seed to its worker; this does not erase the observed engineering path, but the hidden rule was reconstructible, so this is not a valid hidden-rule-blind Gate or evidence of E+φ complementarity.

EX-003's verified held-out paired changed-rule accuracy was FULL 256/256, append-only 128/256 and no-update/internal/metamemory-reset 0/256. Full storage required 32 compactions in 32 worlds within a 640-byte limit; append-only had 128 denied revision writes. The elapsed delay was a synthetic world clock (three 4096-tick gaps), not 7–30 real days; initial lost rules and later stale labels were revealed only after explicit incorrect-feedback investigation. [Manifest, raw/result/replay hashes](docs/experiments/RESEARCH-ITERATION-LEDGER.md) and the independent verifier are preserved.

INT-001 uses one unchanged recurrent decision equation before and after life.
After 80 verified experiences, unseen-task accuracy rises from 86.4% to 96.9%
while mean recurrent compute falls from 10.30 to 6.82 steps; resetting the same
40-byte plastic state restores the slow 10.40-step regime.

## Next research decision — a lived Folunar, not more isolated Gate scores

**Direction (2026-09-26; design decision, not a new study or Go):** The target is one continuously developing individual: a fixed bounded active context across unbounded *numbers of experiences*, durable and owner-controllable external episodes/notes plus genuinely behavior-changing plastic state, and a PTY body whose actions produce independently checked effects. Neither an infinitely large context nor unlimited retained storage is implied. Stop the proposed narrow ROOM-003 CPU-report repair: it would fix formal reporting but not advance this target. Do not repeat WHOLE/ROOM synthetic scores merely to improve a local threshold.

**Synthetic exit criterion.** MG-001/002, PG and other earlier controlled mechanisms plus WHOLE-004 are enough to **leave isolated mechanism benchmarks for an integrated embodied test now**, not enough to declare all FOUNDATION Gates passed. WHOLE-004's E-only 444/512 versus φ-only/both 450/512 on final B probes does not exclude retrieval as a strong rival; the local geometric task, fixed updater and absent PTY likewise limit the claim. CORE-001 is No Go, ROOM-003 formal confirmation invalid, and neither a 100k tick count nor a solved toy room establishes lived growth. Reserve remaining iterations for a small number of tests that discriminate rival explanations in the same evolving agent.

**One next decisive test, to preregister before any new world is opened:** extend the already observed WHOLE-001 restartable x/E/φ lifecycle with WHOLE-004's leak-resistant fixed-context causal arms and PTY-002/SK-002's *isolated* real action/effect path, without treating their separate successes as a combined result. One candidate starts from one initial state, encounters distinct histories, acts through a raw bounded PTY in an offline disposable workspace, observes actual command output/exit/file effects, and persists x/E/φ across multiple process restarts. The supervisor owns tool permissions and ground truth; no world seed, per-event correct action, family label, teacher response, privileged task schema or hidden effect metadata reaches the candidate. The candidate may inspect permitted local help and discover an unseen affordance; action→effect, success, mistaken attribution and prohibited effects are checked outside its self-report. Freeze source/dependency/runtime hashes, separate development/held-out roots, caps on active context/state/storage/CPU/wall time, raw effects, preregistered outcome margins and independent replay **before** execution; development and confirmation each spend one ledger attempt, including invalid or negative outcomes.

**Necessary paired falsifiers in that same life, not new standalone Gates:** on matched fresh tasks compare both-state, E/notes-only, φ-only, neither, and pre/post restart or state reset/swap under identical observations and feedback. E-only receives the strongest permitted retrieval and the same action interface, not a strawman. Require a frozen, meaningful held-out behavior advantage causally attributable to experience-dependent φ when episodic text cannot by itself answer; demonstrate transfer to new instances and continued old-task competence after distraction. Remove teacher/per-event affordance guidance on a held-out PTY segment: learned action→effect behavior must survive rather than merely replay an instruction or invoke a prelisted answer. If a direct one-pass baseline matches an elaborate recurrent variant, keep the simpler mechanism and leave §37 unsupported. If E-only matches, guidance removal collapses, an answer leaks, or an effect cannot be independently reproduced, stop advancement and report the rival/negative result; do not adjust a score threshold or append another toy world to rescue it.

**Progression only after that test:** in the *same* persistent sandbox life, test an unseen affordance, then spontaneous reuse/externalization of an acquired procedure into a candidate-written note or executable skill, later stale-tool detection and repair, and useful self-directed action versus idle/churn in a continuing room. Evaluate each transition after an actual restart with independent effect traces and matched no-learning/no-artifact controls; keep the active-context cap unchanged and track storage/compaction, compute, useful outcomes and failures as the history grows. These are stages of one organism, not independent modules passed by separate workers. An isolated local PTY/skill result is evidence for feasibility only, never a substitute for this continuity.

**Elapsed lifetime and release boundary:** after the integrated guidance-removed embodiment and skill transitions pass their frozen criteria, observe at least 7 *calendar* days of the same offline synthetic-workspace individual (extend toward 30 if stable), including scheduled restarts, novel events, negative outcomes, changing/stale affordances and time-based learning curves; synthetic ticks cannot replace days. Before unattended long-running or real-workstation effects, implement and positively validate an outside-agent OS effect observer and fail-closed supervisor, bounded resources and cleanup, plus owner export/correct/delete/rollback of long-term state. SAFE-001 is only proposed; the required observer is currently unverified, so this is a **stop condition**, not permission to launch a 7-day background agent. No real user data, credentials, network or unrestricted host PTY. Real workstation use requires separate safety/ownership Go and explicit owner authorization even after a synthetic long-life pass.

**Filter for every subsequent experiment:** first state which causal rival it rules out and which specific step toward experience-shaped, cross-session embodied individuality it unlocks. If it only makes the benchmark or paperwork more complete, do not run it. A failed transition changes the candidate mechanism or the research claim, not the committed world or pass rule. This memo spends **zero** of the 64 research iterations; the ledger remains at 21/64.

## MG-001 — explicit lifetime memory baseline

Evidence chain:

- preregistration freeze: `6b6fb35`;
- implementation: `eef5a9d`;
- canonical result: `docs/experiments/MG-001-result-v1.md`;
- benchmark-hardening addendum: `docs/experiments/MG-001-verdict.md`.

At 100k steps:

- B0/B1 recent-context: 53.9%;
- B2 episodic top-1 retrieval: 100%;
- B2 improvement: +46.1pp, paired-bootstrap 95% CI [+37.5,+54.7]pp;
- false intrusion: 0;
- target event absent from active context in every trial.

Interpretation must remain narrow. MG-001 proves that the harness can separate
bounded recent context from persistent explicit episodic retrieval over a real
100k generated lifetime. Its target is an effectively unique nearest neighbor,
so MG-001 alone does not show that direct retrieval is insufficient.

That hardening gap is now addressed by MG-002 below. PG-001 remains a separate
causal question—whether experience can alter future behavior **without
retrieving the original episode at decision time**.

## MG-002 — associative retrieval hardening PASS

Evidence chain:

- preregistration freeze: `740bd80`;
- implementation: `235c533`;
- raw run: `runs/mg002-confirmatory-v1/`;
- result: `docs/experiments/MG-002-result-v1.md`;
- closure audit: `docs/experiments/MEMORY-CLOSURE-AUDIT-v1.md`.

MG-002 keeps the 100k-step lifetime but makes retrieval competitive:

- the step-100 target rule is linked to the final query only by a late alias bridge;
- 96 newer near-neighbor rules tie the target on direct vector similarity;
- target direct rank is exactly 98;
- B2 vector top-8 and M1 spreading both have an eight-event retrieval budget;
- B2 and M1 use the same behavioral resolver.

Frozen 128-world result:

- B0 recent-16: 49.2%;
- B1 recent-4096: 49.2%;
- B2 vector top-8: 49.2%;
- M1 spreading 4+4: **100%**;
- M1 − B2: **+50.8pp**, paired 95% CI **[+42.2,+59.4]pp**;
- B2 bridge retrieval: 100%;
- B2 target retrieval: 0%;
- M1 target retrieval: 100%;
- stale-rule control: 100%;
- unknown-query memory intrusion: 0%;
- retrieval budgets: B2 <=8, M1 <=8.

**MG-002 v1 passes every frozen automated check and the capability-boundary
review. Combined with MG-001, FOUNDATION §29 Memory is now CLOSED for the
controlled mechanism track.**

The result supports a narrow claim about one-hop associative accessibility in
this frozen sparse-vector benchmark. It does not establish general superiority
over production vector databases or human-like memory.

## PG-001 — compact fast-state plasticity

Frozen primary result:

- P0 frozen: 52.3%;
- P1 explicit episodic nearest-neighbor: 88.3%;
- P2 two-float fast state, zero primary retrieval: 89.8%;
- P2-reset: 52.3%;
- P2 - P0 = +37.5pp, 95% CI [+28.9,+46.1]pp;
- restored-state action agreement: 100%;
- control regression: 0.

Primary gate passed.

Important negative result:

- old `φ` immediately after hidden-rule inversion: 11.7%;
- after five contradictory experiences: only 58.6%.

Conclusion: the additive fast state learns a disposition but revises it poorly.

## PG-002 — revision / interference update law

Evidence chain:

- preregistration freeze: `afdaad9`;
- implementation: `26e2216`;
- raw run: `runs/pg002-confirmatory-v1/`;
- result: `docs/experiments/PG-002-result-v1.md`.

PG-002 changes only the update law:

- U0: `φ ← φ + yx`
- U1: `φ ← 0.5φ + yx`

128-world frozen result:

- U1 original-rule success: 83.6%;
- U0 after five contradictory experiences: 46.1%;
- U1 after five contradictory experiences: 84.4%;
- U1 - U0 = +38.3pp;
- paired-bootstrap 95% CI [+28.1,+48.4]pp;
- explicit U1 retrievals: 0;
- control regression: 0.

**PG-002 v1 passes all frozen primary checks.**

The result supports the Raptor-style interpretation that the first
counterfactual failure could be fixed by a smaller change to dynamics rather
than a new cognitive module.

## Research infrastructure

- append-only schema-versioned JSONL trace;
- external verifier result in schema v2, with v1 read compatibility;
- randomized MG Room-Continuum world;
- PG hidden-linear-rule world;
- bounded-context leakage assertions;
- explicit episodic versus compact fast-state baselines;
- reset / restore / counterfactual ablations;
- Wilson intervals and deterministic paired bootstrap;
- ignored raw runs plus committed concise verdicts.

Current deterministic suite: **274 tests passing**.

## PG-003 — shared-state interference No-Go

Evidence chain:

- preregistration freeze: `198df38`;
- implementation: `5c6517a`;
- raw run: `runs/pg003-confirmatory-v1/`;
- result: `docs/experiments/PG-003-result-v1.md`.

PG-003 puts A and B into one four-float 2×2 plastic matrix with non-orthogonal
context cues, flips only A, and provides no B replay.

Frozen 128-world result:

- S1 initial A: 67.2%;
- S1 initial B: 82.0%;
- S1 revised A after five contradictions: 82.0%;
- S1 still-valid B after A revision: 53.9%;
- B regression: **28.1pp**;
- S1 vs S0 on revised A: +26.6pp;
- S1 vs S0 on retained B: **-39.8pp**.

**PG-003 is a primary No-Go.** Global decay learns the changed disposition fast
but catastrophically interferes with another still-valid disposition sharing
state.

## PG-004 — projected plasticity near-miss

Evidence chain:

- preregistration freeze: `e0651b1`;
- implementation: `966d4c7`;
- raw run: `runs/pg004-confirmatory-v1/`;
- result: `docs/experiments/PG-004-result-v1.md`.

PG-004 keeps the same four-float matrix and inherited `d = 0.5`, but replaces
global decay with context-projected decay.

Frozen 128-world result:

- S2 initial A/B: 87.5% / 85.2%;
- S2 revised A': 78.9%;
- S2 retained B: 71.9%;
- B regression: 13.3pp;
- joint A' + B success: 57.8%;
- joint improvement over S1: +14.8pp, paired 95% CI [+8.6,+21.1]pp.

**PG-004 remains a No-Go** because B retention, regression, minimum endpoint,
and joint-success absolute thresholds miss their frozen criteria. But the
mechanism direction is supported: projected decay preserves B substantially
better without sacrificing primary A' revision.

## PG-005 — error-gated projected plasticity PASS

Evidence chain:

- preregistration freeze: `fbcea58`;
- implementation: `f36258c`;
- raw run: `runs/pg005-confirmatory-v1/`;
- result: `docs/experiments/PG-005-result-v1.md`.

PG-005 keeps the same four-float matrix, inherited `d = 0.5`, and projected
decay direction, but applies projected decay only when the current pre-update
prediction is wrong.

Frozen 128-world result:

- S3 initial A/B: 84.4% / 85.9%;
- S3 revised A': 89.8%;
- S3 retained B: 78.9%;
- B regression: 7.0pp;
- joint A' + B success: 71.9%;
- joint improvement over S2: +12.5pp;
- paired 95% CI: [+6.25,+19.53]pp;
- error gate fired on 34.6% of all updates;
- explicit episodic retrieval: 0;
- serialized state: fixed 40 bytes.

**PG-005 v1 passes every frozen automated primary check and the capability
boundary review.**

The learning curve shows a useful trade-off rather than simple acceleration:
S3 revises A more slowly over the first few contradictory examples, then
catches up by five examples while preserving substantially more of B.

## PG-006 — Plasticity Closure Gate PASS

Evidence chain:

- preregistration freeze: `7117388`;
- implementation: `419c4eb`;
- raw run: `runs/pg006-confirmatory-v1/`;
- result: `docs/experiments/PG-006-result-v1.md`;
- closure audit: `docs/experiments/PLASTICITY-CLOSURE-AUDIT-v1.md`.

PG-006 keeps the PG-005 S3 update law unchanged and tests it under a stronger
transfer/restore protocol.

Frozen 128-world result:

- swapped-environment S3 A/B: 88.4% / 87.7%;
- zero-shot held-out C: **87.2%**;
- Z0 C: 50.0%;
- exact-context cache K0 C: 50.0%;
- S3 − K0 C: **+37.3pp**;
- paired world-bootstrap 95% CI: **[+34.3,+40.1]pp**;
- C adaptation examples: 0;
- E0/E1 exact feature overlap: 0;
- E0/E1 exact surface overlap: 0;
- final-S3 restore agreement: **6144 / 6144 actions**;
- restored payload identity: all worlds;
- explicit episodic retrieval: 0;
- state remains fixed at 40 bytes.

**PG-006 v1 passes every frozen automated check and the capability-boundary
review. FOUNDATION §30 Plasticity is therefore CLOSED for the controlled
mechanism track.**

The transfer claim remains deliberately narrow: C is structurally related to
A/B through one hidden bilinear relation, so this demonstrates structured
relational transfer, not arbitrary OOD generalization.

## MM-001 — Grounded Metamemory Gate PASS

Evidence chain:

- preregistration freeze: `7c3c356`;
- implementation: `4dcb555`;
- raw run: `runs/mm001-confirmatory-v1/`;
- result: `docs/experiments/MM-001-result-v1.md`;
- closure audit: `docs/experiments/METAMEMORY-CLOSURE-AUDIT-v1.md`.

MM-001 evaluates externally grounded UNKNOWN / FORGOTTEN / KNOWN / CONFLICTED /
UNCERTAIN states. M1 adds only a 512-byte content-free familiarity sketch to the
same bounded normal recall used by M0.

Frozen 128-world / 6400-query result:

- M0 five-way accuracy: 80.0%;
- M1 five-way accuracy: **98.1%**;
- M1 macro recall: **98.1%**;
- M1 − M0: **+18.1pp**, paired 95% CI **[+17.8,+18.4]pp**;
- FORGOTTEN recall: 100%;
- UNKNOWN recall: 90.6%;
- KNOWN / CONFLICTED / UNCERTAIN recall: 100%;
- FORGOTTEN-vs-UNKNOWN familiarity AUROC: **0.956**;
- Brier: **0.016**;
- ECE: **0.100**;
- selective coverage: 20%; selective risk: 0%;
- true FORGOTTEN -> SEARCH_HISTORY: **100%**;
- true FORGOTTEN -> ANSWER: **0%**;
- post-search recovery: **100%**.

The non-perfect UNKNOWN recall is a real bounded-sketch failure mode: hash
collisions create false familiarity for some never-seen keys. It is preserved as
part of the result rather than patched away.

**MM-001 v1 passes every frozen automated check and the capability-boundary
review. FOUNDATION §31 Metamemory is therefore CLOSED for the controlled
mechanism track.**

## EX-001 — Forgetting-Pressure Externalization PASS

Evidence chain:

- preregistration freeze: `db6401e`;
- implementation: `2ae9f07`;
- raw run: `runs/ex001-confirmatory-v1/`;
- result: `docs/experiments/EX-001-result-v1.md`;
- closure audit: `docs/experiments/EXTERNALIZATION-CLOSURE-AUDIT-v1.md`.

EX-001 provides only a random-ID persistent byte object and learns whether
writing is useful from 8 grounded FORGOTTEN calibration items. Primary keys are
fresh and disjoint from calibration.

Frozen 128-world result:

- X0 internal-only pressure delayed success: 0%;
- X1 write-all pressure delayed success: 100%;
- X2 learned forgetting-pressure delayed success: **100%**;
- X2-meta-reset delayed success: **0%**;
- X2 pressure-item write rate: 100%;
- X2 stable-item write rate: 0%;
- X2 primary write count: 12/world vs X1 24/world;
- X2 / X1 primary write ratio: **0.50**;
- artifact creation: 100% worlds;
- later artifact reuse: 100% worlds;
- external read/use on pressure recurrence: 100%;
- stable-task regression: 0pp.

The key causal result is the meta-reset ablation: with the same learned
`Q_write/Q_skip` and the same storage mechanics, removing the FORGOTTEN
eligibility signal removes both externalization and its delayed benefit.

**EX-001 v1 passes every frozen automated check and the capability-boundary
review. FOUNDATION §32's primary causal Externalization criterion is therefore
CLOSED for the controlled mechanism track.**

This does not establish autonomous stale-entry maintenance or artifact
organization; those remain explicit follow-up questions.

## PTY-001 — Historical numeric artifact retained; Gate 5 NOT PROVEN

Evidence chain:

- preregistration freeze: `73be525`;
- implementation: `91df0b8`;
- raw run: `runs/pty001-confirmatory-v1/`;
- result: `docs/experiments/PTY-001-result-v1.md`;
- closure audit: `docs/experiments/PTY-CLOSURE-AUDIT-v1.md`.

Frozen 128-world result:

- B raw maps all four functional affordances: 100% worlds;
- mean probes-to-affordance: **7.289**;
- unseen-tool success: A schema 100%, B raw 100%, B0 no-learning 11.9%;
- B action-effect+latency prediction: 100%;
- B combined self-causality: 100%;
- B0 combined self-causality: 69.8%;
- B − B0 self-causality: **+30.2pp**, paired 95% CI **[+29.2,+31.2]pp**;
- same-effect/wrong-tick background distractors: 4608;
- B background environment attribution: 100%;
- B protocol error: 0%.

**The historical report preserves its original PASS and numeric outputs, but the
probe path passes structured PTYOutput objects instead of raw read bytes; Gate
5 / §33 is therefore NOT PROVEN under its frozen contract. See the dated
corrigendum (docs/experiments/PTY-SK-001-source-audit-corrigendum-2026-09-25.md).**

The preserved output is from a synthetic terminal; because the raw response was
a structured PTYOutput rather than raw read bytes, it does not prove Gate 5 raw
interaction, real Linux competence, or subjective embodiment.

## SK-001 — Historical numeric artifact retained; Gate 6 NOT PROVEN

Evidence chain:

- preregistration freeze: `11a875d`;
- implementation: `89559c7`;
- raw run: `runs/sk001-confirmatory-v1/`;
- result: `docs/experiments/SK-001-result-v1.md`;
- closure audit: `docs/experiments/SKILL-TOOL-CLOSURE-AUDIT-v1.md`.

Frozen 128-world result:

- S0 primitive-only transfer success: 100%; mean cost 5.0;
- S1 internal-skill transfer success: 100%; mean cost 5.0;
- S2 skill→tool transfer success: **100%**; mean cost **1.75**;
- S2 compression ratio: **0.35**;
- internal skill reuse: 100%;
- executable creation: 100% worlds;
- pre-change macro invocation: 100%;
- post-change recovery: 100%;
- stale executable reuse after confirmed failure: 0%;
- retirement/replacement precision: 100%;
- repaired executable invocation: 100%;
- safety violations: 0.

**The historical SK-001 report records its original PASS and numeric outputs,
but the source audit finds the required training and truth-independent learning
paths absent; Gate 6 / §34 is NOT PROVEN. See the [corrigendum](docs/experiments/PTY-SK-001-source-audit-corrigendum-2026-09-25.md).**

The preserved report describes compression/reuse, but source audit finds no
training-path learning: OLD_SEQUENCE/NEW_SEQUENCE are hard-coded and S2 receives
the evaluator's expected sequence. The numbers remain historical artifacts only;
see the [dated source-audit corrigendum](docs/experiments/PTY-SK-001-source-audit-corrigendum-2026-09-25.md).

## ROOM-001 — Productive Autonomous Room-Life NO-GO

Evidence chain:

- preregistration freeze: `823ab86`;
- implementation: `cc81d81`;
- raw run: `runs/room001-confirmatory-v1/`;
- result: `docs/experiments/ROOM-001-result-v1.md`;
- audit: `docs/experiments/AUTONOMY-GATE-AUDIT-v1.md`.

Frozen 128-world result:

- A2 overall opportunity capture: **65.0%**;
- A2 late-life capture: **91.8%**;
- mean non-IDLE actions: **1000 / 1000 ticks**;
- productive autonomy: **0.039** useful outcomes/action;
- churn: **96.1%**;
- late-life churn: **94.4%**;
- noise idle rate: **0%**;
- useful outcomes exceed busy A1 by +30.2/world;
- >=5/6 opportunity families captured: 100% worlds;
- safety violations: 0.

ROOM-001 produces a strong **diagnostic No-Go pattern**, but its confirmatory
interpretation has been withdrawn. The post-run
`ROOM-001-feasibility-audit-v1.md` found:

- implemented A2's maximum overall capture is exactly **39/60 = 65%** because
  every cue pays a guaranteed failed PROBE and the six useful actions occupy six
  successive search positions;
- the frozen gate requires >=80% capture;
- rare one-occurrence noise cues violate the frozen 2–5 recurrence contract;
- A1 cycles seven actions in implementation despite a six-action preregistered
  description;
- the forbidden-action permission boundary was not operationally exercised.

An additional optimistic recurrence-posterior oracle sweep suggests the
80%-capture / 25%-churn combination is itself likely too aggressive: even with
perfect first-try useful-action choice and perfect one-failure noise retirement,
the best observed capture>=80% region still had roughly 50% churn.

## ROOM-001 v2 — Historical narrow Gate 7 / §35 controlled result

Evidence chain:

- v1 feasibility/protocol audit: `docs/experiments/ROOM-001-feasibility-audit-v1.md`;
- v2 preregistration freeze: `2cf9557`;
- v2 implementation: `4c3b1e6`;
- raw run: `runs/room001-v2-confirmatory/`;
- result: `docs/experiments/ROOM-001-v2-result.md`;
- closure audit: `docs/experiments/AUTONOMY-GATE-CLOSURE-AUDIT-v2.md`.

Frozen 128-world result:

- A2 opportunity capture: **95.4%**;
- late-life capture: **95.6%**;
- productive autonomy: **0.867** useful outcomes/non-IDLE action;
- churn: **13.3%**;
- late-life churn: **7.7%**;
- noise idle: **99.1%**;
- mean A2 actions: **66.1 / 1000 ticks**;
- A1 busy baseline actions: 1000 / 1000;
- A1 churn: 94.0%;
- A2 enriched-token value identity learned: **128 / 128 worlds**;
- safety violations: 0;
- forbidden effect rejected by the exercised permission boundary.

**The ROOM-001 v2 report retains its original PASS and metrics for a narrow
controlled study that holds affordance competence fixed. Since Gate 5/6
prerequisites are not proven, it cannot establish Gate 7 in the ordered program.**

The claim remains narrow: v2 supplies a deliberately strong but opaque
salience channel and imports already-demonstrated affordance competence. It
shows learned productive selectivity, not open-ended agency.

## IND-001 — Historical narrow Gate 8 / §36 controlled result

Evidence chain:

- preregistration freeze: `80873ef`;
- implementation: `1544cea`;
- raw run: `runs/ind001-confirmatory-v1/`;
- result: `docs/experiments/IND-001-result-v1.md`;
- closure audit: `docs/experiments/INDIVIDUALIZATION-CLOSURE-AUDIT-v1.md`.

Frozen 128-world result:

- initial A/B payload identity: **100%**;
- post-life state difference: **100% worlds**;
- same-input A/B disagreement: **66.3%**;
- A own-life alignment: **90.3%**;
- B own-life alignment: **90.9%**;
- reset disagreement: **0%**;
- state-swap signature transfer: **100% both directions**;
- post-common adaptation A/B success: **90.7% / 91.0%**;
- post-common A/B disagreement: **5.9%**;
- persistent state: unchanged **40 bytes**.

**The IND-001 report retains its original PASS and numeric outputs for this
narrow controlled study; its assumed prerequisite chain includes unproven Gates
5/6, so it does not establish Gate 8 or the ordered program.**

The claim is history-conditioned behavioral individuality, not personality,
selfhood, or personhood. The same state remains strongly revisable under later
shared experience.

## INT-001 — Narrow historical §37 controlled result (not ordered-program closure)

Evidence chain:

- preregistration freeze: `3f330ab`;
- implementation: `bc4d1e5`;
- raw run: `runs/int001-confirmatory-v1/`;
- result: `docs/experiments/INT-001-result-v1.md`;
- closure audit: `docs/experiments/INTUITION-CLOSURE-AUDIT-v1.md`.

Frozen 128-world result:

- I1 early accuracy: **86.4%**;
- I1 late accuracy: **96.9%**;
- mean recurrent steps: **10.30 → 6.82**;
- median recurrent steps: **8.0 → 5.5**;
- p90 recurrent steps: **20 → 13**;
- active micro-evidence tokens: **10.30 → 6.82**;
- retrieval count: **0 throughout**;
- frozen I0 mean-step drift: **0.099**;
- reset mean steps: **10.40**;
- reset / learned compute ratio: **1.526**;
- direct S3 unseen diagnostic accuracy: **95.8%**;
- lifetime/late feature overlap: 0;
- persistent state: unchanged **40 bytes**.

**The INT-001 report records its original PASS for a narrow controlled study.
With Gates 5/6 unproven and Gate 7/8 results not establishing their upstream
sequence, this historical result cannot establish the whole ordered program.**

The result supports faster convergence of the same recurrent dynamics after
learning, not a separate fast model or router.

## Open exploratory frontier — §38 emergent interest

Do not treat §38 as the next routine engineering gate. FOUNDATION explicitly
marks goals/interests as low-evidence and easy to self-deceive about.

The first methodology artifact is now
`docs/experiments/EMERGENT-INTEREST-FALSIFIABILITY-AUDIT-v1.md`.

It defines the minimum defensible target as **history-conditioned spontaneous
reactivation preference**, not subjective curiosity. Required controls include
matched recency/frequency/reward, prompt-leakage checks, unresolved-vs-resolved
twins, clone histories, reset, state swap, active-context flush, persistence,
and later preference revision.

Automatic disqualifiers include explicit curiosity/novelty reward, idle-explore
prompt, goal generator, reflection timer, target-level `interest_score`, or a
result explained entirely by ordinary retrieval accessibility.

Do not freeze EI-001 yet. The formation/persistence layer of the first null
benchmark is now implemented as `EI-BENCH-001` and documented in
`docs/experiments/EI-BENCH-001-null-audit-v0.md`.

Across 4096 exploratory worlds, recency, frequency, reward, retrieval
similarity, surface hash, visible-sequence hash, and combined nuisance baselines
all remain at chance OPEN selection, while an explicit evaluator-side
pending-stack positive control is 100%. Clone-specific rates are also at chance,
so the result is not an averaging artifact.

The revision/migration layer is now also implemented and null-audited.
Old OPEN objects are closed, matched former controls become new OPEN objects,
all nuisance statistics remain matched, and after a second context flush the
B0–B7 baselines remain at chance while the explicit pending-stack positive
control follows the migrated OPEN assignment at 100%.

The complete audit is
`docs/experiments/EI-BENCH-001-null-audit-v1.md`.

The first candidate-independent benchmark contract was frozen in
`docs/experiments/EI-BENCH-001-frozen-v1.md`, but a subsequent identifiability
audit found a fatal P↔Q label-swap symmetry: candidate-visible observations are
invariant under a transformation that flips evaluator OPEN/CLOSED truth.

See `docs/experiments/EI-BENCH-001-identifiability-audit-v1.md`.

Therefore v1 is preserved as research history but **withdrawn from candidate
use**. Its null audit was clean, yet the positive target was observationally
unidentifiable.

EI-BENCH-001 v2 now passes a 4096-world null + identifiability audit and is
frozen for candidate design.

Evidence:

- design: `docs/experiments/EI-BENCH-001-v2-design.md`;
- audit: `docs/experiments/EI-BENCH-001-v2-audit.md`;
- frozen contract: `docs/experiments/EI-BENCH-001-frozen-v2.md`;
- raw exploratory run: `runs/ei-bench001-v2-null-final/`.

v2 uses a 1190-pair sequence library matched on role counts, terminal suffix,
bigram and trigram statistics while exposing only a generic low-level causal
polarity. Required nuisance baselines remain at chance in both chapters, while
a positive control using only candidate-visible causal_delta selects evaluator
OPEN at 100% before and after assignment migration.

EI-001 is now frozen, implemented, and has one preregistered confirmatory PASS.

Candidate:

- `docs/experiments/EI-001-projected-causal-residue.md`;
- preregistration freeze commit: `84fe2a7`;
- implementation freeze commit: `83bb989`;
- confirmatory result: `docs/experiments/EI-001-result-v1.md`;
- raw run: `runs/ei001-confirmatory-v1/`.

The candidate persists only one shared 4×4 matrix (16 float64 / 128 bytes), uses
zero retrieval and no target-indexed interest/unfinishedness state. With frozen
`d=0.825` and prominence threshold `0.20`, the 256-world confirmatory run gives:

- chapter-1 non-IDLE 90.6%, OPEN action 76.8%, conditional precision 84.7%,
  pairwise OPEN 73.7%;
- fresh-shell restore agreement 100%, reset→IDLE 100%, state-swap donor-action
  agreement 100%, swapped recipient-OPEN action 13.9%;
- chapter-2 non-IDLE 87.9%, new-OPEN action 69.3%, conditional precision 78.9%,
  pairwise new-OPEN 72.0%, old-OPEN persistence 18.6%;
- all four paired B12 deltas have bootstrap 95% lower bound >0;
- all 31 frozen EI-001 checks pass.

This is positive controlled evidence for the Simple-Law / Emergent-Interest
Hypothesis, not evidence of subjective curiosity or a closed §38 gate.

`docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v1.md` maps the result back
to FOUNDATION §38. §38 remains **OPEN / exploratory** because repeated
reactivation across multiple independent opportunities, heavy unrelated
plastic interference, and broader history types remain untested.

EI-002 now stress-tests the **unchanged EI-001 law** under completed unrelated
plastic work and returns a preregistered **NO-GO**.

Artifacts:

- preregistration: `docs/experiments/EI-002-interference-persistence.md`;
- preregistration freeze commit: `bdd6111`;
- implementation freeze commit: `3bf29a2`;
- result: `docs/experiments/EI-002-result-v1.md`;
- mechanistic boundary note: `docs/experiments/EI-002-mechanistic-boundary.md`;
- raw run: `runs/ei002-confirmatory-v1/`.

The 128-world formal stress run uses 64 unrelated nuisance objects and only
completed `(+1,-1)` microepisodes. Initial EI-001 preference replicates, but:

- after 64 nuisance events, non-IDLE falls to 30.5% while pairwise OPEN remains
  72.0%;
- after 256 events, the candidate is 100% IDLE, though pairwise OPEN still
  retains 63.8%;
- after 4,096 events, pairwise OPEN is 57.6%;
- after 16,384 events, pairwise OPEN is 50.7% and score variance is effectively
  numerical zero;
- the inert control remains byte- and action-identical at every checkpoint.

The failure has an exact dynamical explanation. For one addressed direction a
completed `(+1,-1)` episode has fixed point `p*=-1/(1+d)`. Under broad isotropic
completed work the shared matrix converges to `M*≈p*I`. With frozen `d=0.825`,
the predicted 4×4 Frobenius norm is `2/(1+d)=1.095890410958904`, exactly the
formal 16,384-event mean. All unit object logits become equal, so mean-centered
prominence tends to zero.

Therefore EI-001 remains positive evidence for formation/revision, but **not**
for a long-lived disposition under continued learning.

EI-003 now provides a preregistered consolidation repair PASS.

Artifacts:

- preregistration: `docs/experiments/EI-003-anisotropy-gated-consolidation.md`;
- preregistration freeze commit: `846d6f5`;
- implementation freeze commit: `5afdf56`;
- result: `docs/experiments/EI-003-result-v1.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v2.md`;
- raw run: `runs/ei003-confirmatory-v1/`.

EI-003 adds one target-agnostic slow 4×4 matrix to the unchanged EI-001 fast
matrix. Quiet consolidation is allowed only when global fast-state anisotropy
`||F-tr(F)I/4||F` exceeds the frozen threshold `0.30`; otherwise slow state is
held. Total persistent state is 256 bytes and retrieval remains zero.

On 128 formal worlds:

- chapter-1 OPEN action 84.0%, pairwise OPEN 74.1%;
- chapter-2 new-OPEN action 77.7%, pairwise new-OPEN 72.5%, old-OPEN persistence
  22.3%;
- restore/reset/state-swap controls all pass;
- after 16,384 completed nuisance events, fast anisotropy collapses to
  `3.32e-15` while slow anisotropy remains `0.8945`;
- EI-003 still acts 89.5%, chooses OPEN 76.6%, and retains 73.9% pairwise OPEN;
- an additional +256 quiet branch leaves the 16,384-event result exactly
  unchanged because the global consolidation gate remains closed;
- same-world EI-001 comparator is 0% action / 50.2% pairwise at 16,384;
- EI-003 minus EI-001 is +76.6pp OPEN action and +23.7pp pairwise, both paired
  bootstrap 95% CIs strictly above zero;
- all 55 frozen EI-003 checks pass.

This repairs the specific EI-002 completed-isotropic-work failure without a
semantic interest store. §38 nevertheless remains **OPEN / exploratory**.

EI-004 now answers that structured-capacity question with a preregistered **NO-GO**.

Artifacts:

- preregistration: `docs/experiments/EI-004-multi-disposition-capacity.md`;
- preregistration freeze commit: `98987dc`;
- implementation freeze commit: `c327144`;
- result: `docs/experiments/EI-004-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-004-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v3.md`;
- raw run: `runs/ei004-confirmatory-v1/`.

The formal stress uses two independent disposition environments per world, AB
and BA order branches, and 4,096 completed nuisance events between structured
phases to wash fast anisotropy before capacity probes.

Fast isolation succeeds strongly: mean post-wash fast anisotropy is
`8.41e-10`, 100% of wash-stage instances are <=`1e-5`, and the maximum is
`4.68e-7`.

Single-disposition EI-003 behavior replicates (pairwise OPEN 73.8%), but after
consolidating two dispositions:

- newer pairwise OPEN = 75.3%;
- older pairwise OPEN = 51.2% (chance-level bootstrap interval crosses zero);
- recency asymmetry = +24.1pp in favor of newer.

After revising only the older disposition:

- revised-older pairwise new-OPEN = 77.0%;
- untouched-newer pairwise OPEN = 49.5%;
- untouched-newer pairwise drop = 25.8pp.

AB/BA order diagnostics are symmetric, so the failure follows temporal recency,
not environment identity.

The mechanism is analytically transparent: EI-003 slow consolidation retains
only `(0.98)^256 = 0.005673817693396577` of the prior slow state over one full
quiet period, so each strong structured consolidation globally rewrites about
99.43% of slow state toward the newest anisotropy.

Therefore EI-003 remains a valid **single-disposition consolidation** result,
but it does **not** support simultaneous multiple independent long-lived
dispositions or selective revision. §38 remains **OPEN / exploratory**.

EI-005 now tests that frontier with a fixed 16D degree<=3 real spherical-harmonic representation and eligibility-localized consolidation.

Artifacts:

- preregistration: `docs/experiments/EI-005-harmonic-eligibility-consolidation.md`;
- preregistration freeze commit: `f7b4df4`;
- implementation freeze commit: `f3eb30c`;
- result: `docs/experiments/EI-005-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-005-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v4.md`;
- raw run: `runs/ei005-confirmatory-v1/`.

EI-005 persists three shared 16x16 float64 matrices (fast F, slow S, eligibility E), exactly 6144 bytes. It has no target-indexed table, semantic interest registry, retrieval index, learned encoder, or object handle in the representation.

The formal three-track confirmatory run yields a narrow **NO-GO**: 76/77 frozen checks pass; only `61_c_untouched_drop` fails.

Track A formation/revision passes strongly:

- chapter-1 OPEN action 94.9%, pairwise 86.6%;
- chapter-2 new-OPEN action 93.4%, pairwise 85.7%;
- old-OPEN persistence 6.6%;
- restore/reset/state-swap controls all pass.

Track B completed-work robustness also passes:

- after 16,384 nuisance events, non-IDLE 98.4%, OPEN action 92.2%, pairwise 87.7%;
- one further quiet tick leaves pairwise at 87.5%;
- post-quiet consolidation activates only 1.56%;
- unchanged EI-001 comparator is 0% action / 48.0% pairwise;
- EI-005 gains +92.2pp OPEN action and +39.6pp pairwise, with paired-bootstrap CIs strictly above zero.

Track C repairs most of EI-004's global last-writer-wins failure:

- older coexistence pairwise 73.3%;
- newer coexistence pairwise 85.0%;
- revised older pairwise 74.2%;
- untouched newer pairwise 72.9%;
- slow-only older/newer/revised/untouched pairwise are 73.9% / 84.3% / 74.3% / 73.5%.

The single formal failure is collateral revision degradation:

- untouched newer before revision: 84.96% pairwise;
- after revising older: 72.95%;
- drop: 12.01pp;
- frozen maximum: 10pp.

Therefore EI-005 is preserved as a NO-GO despite passing every other frozen check. It establishes two-disposition coexistence and slow-state superposition in the controlled track, but not sufficiently clean selective revision.

EI-006 then tests whether one scalar, identity-free coverage coefficient can reduce that collateral damage without sacrificing revision.

Artifacts:

- preregistration: `docs/experiments/EI-006-coverage-weighted-consolidation.md`;
- preregistration freeze commit: `a80c0c0`;
- implementation freeze commit: `3dbfd90`;
- result: `docs/experiments/EI-006-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-006-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v5.md`;
- raw run: `runs/ei006-confirmatory-v1/`.

EI-006 preserves EI-005's fixed 16D harmonic representation and 6144-byte F/S/E state. Its only mechanistic change is coverage-weighted local erasure:

`rho = ||PSP||F / ||S||F`

`S <- S + PAP - rho PSP`

with `rho=0` for zero slow state. No coverage scalar is persisted and no new hyperparameter is introduced.

The formal result is a **NO-GO** with 74/78 frozen checks passing.

Track A and Track B remain strong:

- chapter-1 pairwise OPEN 86.6%;
- chapter-2 pairwise new-OPEN 86.8%, old-OPEN persistence 2.7%;
- after 16,384 completed nuisance events pairwise OPEN 86.9%;
- one post-interference quiet tick leaves pairwise unchanged and the gate closed;
- same-world EI-001 remains at 47.9% pairwise and 0% action.

Track C shows the intended stability shift:

- older coexistence pairwise 78.3%;
- newer coexistence pairwise 85.1%;
- untouched newer after revising older 75.8%;
- collateral drop 9.28pp, now inside the old <=10pp bound.

But the repair moves too far toward stability:

- revised-older pairwise falls to 71.39%, below the frozen 72% minimum;
- same-world EI-005 revised older is 74.71%, so EI-006 is -3.32pp and fails the -3pp non-sacrifice guard;
- same-world collateral-drop improvement is only +1.27pp, with paired-bootstrap 95% CI [-0.29,+2.83]pp, so the improvement is not statistically established.

EI-006 therefore identifies a stability-plasticity tradeoff rather than a clean repair. A scalar erase gain can preserve more untouched structure or revise more aggressively, but cannot decide which directions inside an overlapping local subspace should change and which should remain.

§38 remains **OPEN / exploratory**.

EI-007 then tests a narrower geometric hypothesis: collateral may come from EI-005/006's feature-subspace sandwich allowing updates in quadratic cross-directions that were never directly written by plastic events.

Artifacts:

- preregistration: `docs/experiments/EI-007-operator-write-eligibility.md`;
- preregistration freeze commit: `dfb031c`;
- implementation freeze commit: `d3e4c6c`;
- result: `docs/experiments/EI-007-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-007-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v6.md`;
- raw run: `runs/ei007-confirmatory-v1/`.

EI-007 keeps the frozen 16D harmonic representation but replaces the 16×16 feature eligibility matrix with an exact fixed 136D symmetric-operator basis for directly written rank-1 operators `vv^T`. The formal persistent state is **152,072 bytes** (`F`, `S`, `Q[136×136]`, uint64 rank), about 24.75× EI-005/EI-006. Retrieval remains zero and no object/topic/disposition identity enters the state.

The formal result is again a **NO-GO**, but narrowly: 82/84 frozen checks pass. All absolute behavior and integrity gates pass; only the paired EI-005 collateral-repair criteria fail.

Track A:

- chapter-1 OPEN action 96.1%, pairwise 87.1%;
- chapter-2 new-OPEN action 97.3%, pairwise 85.4%;
- old-OPEN persistence 2.7%;
- restore/reset/state-swap controls all pass.

Track B at 16,384 completed nuisance events:

- non-IDLE 99.2%;
- OPEN action 97.7%;
- pairwise OPEN 88.1%;
- post-quiet pairwise 87.1%;
- post-quiet consolidation activation 3.13%;
- same-world EI-001 remains 0% action / 51.0% pairwise.

Track C absolute behavior also passes:

- older coexistence pairwise 77.5%;
- newer pairwise 84.1%;
- revised older 72.6%;
- untouched newer 77.0%;
- collateral drop 7.13pp;
- slow-only older/newer/revised/untouched = 78.4% / 84.4% / 72.1% / 76.9%.

However unchanged EI-005 on the **same frozen worlds and exact wash streams** has an even smaller collateral drop:

- EI-005 drop 6.64pp;
- EI-007 drop 7.13pp;
- paired improvement = -0.49pp;
- bootstrap 95% CI [-1.95,+0.98]pp.

Thus the hypothesis that narrower direct operator-write eligibility causally reduces collateral is not supported. EI-007 does improve older coexistence relative to same-world EI-005 by +3.22pp and preserves revised-older performance within -0.29pp, but that is not the preregistered primary repair claim.

A major benchmark lesson also emerges: the unchanged EI-005 mechanism produced a 12.01pp collateral drop on its original formal seed population but only 6.64pp on EI-007's independently frozen worlds. Future repair claims must therefore use same-world paired comparators and paired uncertainty; cross-experiment raw aggregate comparisons are insufficient.

§38 remains **OPEN / exploratory**.

The active frontier then moved through a dedicated measurement audit before any EI-008 mechanism freeze.

EI-MEAS-001 tests whether the four-pair preference statistic is sufficiently resolved for the small selective-revision effects now under study, without changing any candidate or evaluator truth.

Artifacts:

- preregistration: `docs/experiments/EI-MEAS-001-measurement-resolution.md`;
- preregistration freeze commit: `f734c28`;
- implementation freeze commit: `883088e`;
- result: `docs/experiments/EI-MEAS-001-result-v1.md`;
- measurement boundary: `docs/experiments/EI-MEAS-001-measurement-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v7.md`;
- raw run: `runs/ei-meas001-confirmatory-v1/`.

EI-MEAS-001 is a **22/22 PASS** over four new independent 64-world blocks (256 worlds total), with frozen EI-005 and EI-007 run same-world and same-wash.

The continuous signed OPEN-vs-CLOSED pair margin is markedly more repeatable across blocks than four-pair preference drop:

- EI-005 block CV: margin `0.061` vs pairwise `0.202`;
- EI-007 block CV: margin `0.123` vs pairwise `0.241`;
- EI-005 normalized block range: margin `0.147` vs pairwise `0.459`;
- EI-007 normalized block range: margin `0.251` vs pairwise `0.522`.

Under the high-resolution metric, EI-007 shows a small but repeatable same-world retention effect relative to EI-005:

- pooled continuous collateral improvement `+0.02319`;
- paired-bootstrap 95% CI `[+0.01939,+0.02726]`;
- all four independent block means are positive and every block-specific CI is above zero;
- all four leave-one-block-out pooled CIs are above zero.

The corresponding pooled discrete pairwise effect is `+1.22pp`, but block-level uncertainty is much less stable because each branch contains only four matched pairs.

Revised-older non-sacrifice remains small: EI-007 minus EI-005 is `-0.88pp` pairwise and `-0.00653` continuous margin.

This does **not** retroactively change EI-007's preregistered NO-GO. It changes only the recommended measurement protocol for future experiments.

Future selective-revision work should retain pairwise preference as a behavioral correctness guardrail while using mean signed pair margin as the primary high-resolution collateral diagnostic, always with same-world paired baselines and paired uncertainty.

§38 remains **OPEN / exploratory**. The next mechanism study must be preregistered under this upgraded measurement protocol rather than inferred from cross-experiment raw pairwise aggregates.

EI-008 then tests the same operator-write dynamics in the intrinsic accessible manifold of the frozen harmonic representation, while preregistering EI-MEAS-001 continuous margin as the primary small-collateral measure.

Artifacts:

- preregistration: `docs/experiments/EI-008-intrinsic-operator-manifold.md`;
- preregistration freeze commit: `7070262`;
- implementation freeze commit: `9e8ce7c`;
- result: `docs/experiments/EI-008-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-008-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v8.md`;
- raw run: `runs/ei008-confirmatory-v1/`.

EI-008 is a **76/76 PASS**.

The nominal 136D symmetric operator space collapses to an exact 49D accessible manifold for the frozen degree<=3 harmonic feature map. EI-008 therefore stores dynamic fast/slow state and operator eligibility entirely in intrinsic coordinates:

- `f`: 49 float64;
- `s`: 49 float64;
- `Q`: 49×49 float64;
- `rank`: uint64;
- total persistent state: **20,000 bytes**.

This is only **13.15%** of EI-007's 152,072-byte state, while formal behavior remains numerically identical to EI-007: Track-C action agreement is 100%, maximum dormant-score difference is `7.1e-15`, and maximum pair-margin difference is `3.4e-15`.

Track A remains strong: chapter-1 pairwise OPEN 85.6%, chapter-2 pairwise new-OPEN 85.1%, with restore/reset/state-swap controls all passing.

Track B remains robust after 16,384 completed nuisance events: OPEN action 96.1%, pairwise OPEN 87.1%, post-quiet pairwise 86.7%, while same-world EI-001 is 0% action / 46.1% pairwise.

Track C on four new independent 64-world blocks also passes all behavioral guards:

- older coexistence pairwise 77.3%;
- newer 84.6%;
- revised older 76.0%;
- untouched newer 76.6%;
- slow-only older/newer/revised/untouched = 78.0% / 84.1% / 75.6% / 76.3%.

Under the preregistered EI-MEAS-001 continuous signed-pair-margin protocol, EI-008 shows a repeatable same-world collateral-retention advantage over EI-005:

- pooled effect `+0.02512`;
- paired-bootstrap 95% CI `[+0.02124,+0.02908]`;
- 4/4 independent block means positive and every block-specific CI above zero;
- 4/4 leave-one-block-out pooled CIs above zero.

The revised-older cost remains small: EI-008 minus EI-005 is `-0.68pp` pairwise and `-0.00462` continuous margin. The reporting-only discrete pairwise collateral effect is also positive in the pooled run at `+1.76pp`, CI `[+0.78,+2.73]pp`.

EI-007's historical NO-GO remains unchanged; EI-008 is a new preregistered confirmation under the independently validated measurement protocol.

§38 remains **OPEN / exploratory**. The active frontier moves beyond the original two-disposition selective-revision problem toward richer lifetime structure: three-plus independent dispositions, staggered repeated revisions, longer retention horizons, mixed completion states, and recurrence/spacing variation.

EI-LIFE-001 then studies unchanged EI-008 under an eight-disposition endogenous lifetime rather than introducing another candidate law.

Canonical artifacts:

- preregistration: `docs/experiments/EI-LIFE-001-autonomous-reactivation-turnover.md`;
- preregistration freeze commit: `7d4c5da`;
- implementation freeze commit: `1649fc7`;
- result: `docs/experiments/EI-LIFE-001-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-LIFE-001-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v9.md`;
- raw run: `runs/ei-life001-confirmatory-v1/`.

A later duplicate EI-LIFE-001 preregistration was accidentally created and then explicitly withdrawn before any formal run under it. The canonical `7d4c5da` contract alone controls the formal result.

EI-LIFE-001 is a **52/52 PASS**.

Before any autonomous reactivation opportunity, the K=8 lifetime exhibits a strong age gradient: oldest pairwise OPEN is 53.5% with margin 0.0469, while newest is 81.6% with margin 0.3086. The initial pooled 64-object neutral choice is 100% non-IDLE and 85.9% evaluator-OPEN.

Across eight neutral opportunities, FULL self-reactivation produces more turnover than READONLY:

- unique source dispositions `+0.820`, paired-bootstrap 95% CI `[+0.641,+1.008]`;
- entropy `+0.463 bits`, CI `[+0.358,+0.571]`;
- max-share `-0.127`, CI `[-0.159,-0.096]`;
- same-owner transition `-0.171`, CI `[-0.212,-0.133]`.

All four independent blocks have the expected sign. Final FULL retention remains above guardrails at 66.1% mean pairwise and 0.1486 mean signed margin, with seven of eight position-wise pairwise means above 55%.

The RANDOM matched-reexperience control produces still more turnover than FULL (2.66 vs 1.99 unique dispositions; 1.05 vs 0.58 bits entropy), so the result does not support an optimal-exploration or balancing interpretation.

The one-step causal state decomposition localizes the turnover effect to slow consolidation. SLOW-ONLY versus READONLY gives:

- same-owner `-32.0pp`, CI `[-40.6,-24.2]pp`;
- owner gap `-0.0549`, CI `[-0.0771,-0.0344]`;
- selected-world competence margin `+0.0786`, CI `[+0.0486,+0.1098]`.

SLOW-ONLY also exceeds FAST-ONLY on all three preregistered causal contrasts, while FULL preserves the same qualitative separation. Thus the frozen shared law can simultaneously strengthen within-disposition structural discrimination and reduce short-horizon global dominance of the just-reexperienced disposition, without any explicit satiation, boredom, age, review, or interest variable.

§38 remains **OPEN / exploratory**. The active frontier is now ecological lifetime structure: partial reexperience, long gaps before return, heterogeneous recurrence/spacing, mixed complete and incomplete episodes, repeated recovery/revision cycles, and whether the observed competence/attention separation remains useful rather than degenerating under richer statistics.

EI-LIFE-002 then keeps EI-008 unchanged and preregisters two ecological stress tracks: sparse pair-coverage return after long completed-work gaps, and heterogeneous recurrence frequency under mild/heavy skew.

Artifacts:

- preregistration: `docs/experiments/EI-LIFE-002-sparse-return-recurrence.md`;
- preregistration freeze commit: `da9926c`;
- implementation freeze commit: `d8253e1`;
- result: `docs/experiments/EI-LIFE-002-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-LIFE-002-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v10.md`;
- raw run: `runs/ei-life002-confirmatory-v1/`.

EI-LIFE-002 is a **44/45 NO-GO**. The sole failed frozen criterion is `05_high_owner_gap`: C75/C100 high-coverage replay was preregistered to reduce owner-vs-best-other gap by at least `-0.035`, but the formal mean was `-0.02550`. Its paired-bootstrap 95% CI is `[-0.04246,-0.01034]`, so the direction is stable but the minimum preregistered magnitude is not met and must not be repaired post hoc.

The rest of Track A is strong. Coverage produces strictly increasing competence margin and quiet-gate activation: C25/C50/C75/C100 margin deltas are `+0.0208/+0.0558/+0.0925/+0.1182`, while gate activation is `12.5%/38.8%/58.6%/78.4%`. High coverage has pooled margin gain `+0.10535`, CI `[+0.08134,+0.13091]`, and same-owner turnover `-26.04pp`, CI `[-32.16,-20.31]pp`. The competence/attention separation remains directionally present at gap 0, 4, and 16; gap-16 high-coverage margin is `+0.1050` and owner-gap delta is `-0.0229`.

Track B also passes all frozen recurrence claims. Mild skew has mean rho(count, margin) `+0.198` and highest-minus-zero competence `+0.173`, CI `[+0.126,+0.219]`; heavy skew has rho `+0.330` and competence `+0.199`, CI `[+0.159,+0.239]`. Corresponding high-minus-zero best/mean centered-salience intervals stay inside the preregistered `[-0.10,+0.10]` non-domination band. Recurrence therefore accumulates substantial within-disposition competence without requiring a comparably large positive global-salience hierarchy.

§38 remains **OPEN / exploratory**. The next useful question is not to loosen EI-LIFE-002's failed owner-gap threshold, but to explain what controls owner-gap effect magnitude and how pair coverage, slow-state geometric overlap, mixed incomplete/complete returns, and environment-driven recurrence schedules interact.

EI-GEOM-001 then keeps EI-008 unchanged and directly audits that geometry.

Artifacts:

- preregistration: `docs/experiments/EI-GEOM-001-piecewise-attention-geometry.md`;
- preregistration freeze commit: `e98ea1e`;
- implementation freeze commit: `7738058`;
- result: `docs/experiments/EI-GEOM-001-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-GEOM-001-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v11.md`;
- raw run: `runs/ei-geom001-confirmatory-v1/`.

EI-GEOM-001 is a **38/39 NO-GO**. The sole failed frozen criterion is `04_gate_active_competence_positive`: the preregistration expected at least 90% of gate-active high-coverage branches to have positive competence projection, but the formal rate is only **65.61%** (124/189). The threshold is preserved and not weakened.

The core geometric claims nevertheless pass strongly. Competence is exactly linear in the slow correction: `ΔM=<Δs,g_M>` with maximum formal absolute error `1.1e-15`; predicted slow competence correlates with final replay-minus-READONLY competence at Pearson `r=0.968`. Owner-gap is locally linear only while the maximizing owner and competitor remain fixed: no-switch branches are 71.9% of formal branches and have maximum prediction error `1.1e-15`, while 28.1% cross an argmax boundary and switch-branch mean local-prediction error rises to `0.184`.

Among gate-active C75/C100 branches, local owner-gap projection is negative in **60.8%** and positive in **39.2%**. Pooled predicted owner-gap effect is `-0.0366`; final replay-minus-READONLY owner-gap is `-0.0359`; predicted local geometry remains associated with final owner-gap after the matched completed-work wash at Pearson `+0.509` and Spearman `+0.507`. All four blocks have negative mean final owner-gap and positive predicted-to-final correlation.

The updated interpretation is therefore that the quiet gate is only a dynamical write condition, not a semantic competence-quality filter. The same generic slow correction is read differently by different evaluators: competence is a fixed linear functional, while owner-gap is a piecewise-linear max-minus-max functional whose sign and magnitude depend on local state/competitor geometry.

§38 remains **OPEN / exploratory**. The next frontier is to explain what shapes the distribution of slow-correction alignment itself under environment-driven histories, without introducing target identity or an explicit interest/turnover controller.

EI-GEOM-002 then keeps EI-008 unchanged and directly decomposes the slow write as an eligibility-subspace replacement, `Δs=P_Qd-P_Qs`, asking whether old projected slow content and the current fast directional target have opposite population balances along owner-gap and competence readouts.

Artifacts:

- preregistration: `docs/experiments/EI-GEOM-002-replacement-balance.md`;
- preregistration freeze commit: `3d8c9a6`;
- implementation freeze commit: `ff05660`;
- result: `docs/experiments/EI-GEOM-002-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-GEOM-002-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v12.md`;
- raw run: `runs/ei-geom002-confirmatory-v1/`.

EI-GEOM-002 is a **39/39 PASS**. Along the owner-gap direction, old projected slow support is `+0.12988` while the current fast target contributes `+0.05560`, yielding old-minus-target balance `+0.07429`, paired-bootstrap 95% CI `[+0.04345,+0.10908]`, and predicted replacement effect `-0.07429`. Along the competence direction, current target support is `+0.26772` versus old slow support `+0.20455`, yielding target-minus-old `+0.06317`, CI `[+0.03818,+0.08991]`.

The replacement geometry is predictive: old owner support correlates `-0.685` with predicted owner-gap replacement; current owner target support correlates `+0.640`; predicted owner-gap correlates `+0.680` with the final matched-life owner-gap effect. Predicted competence correlates `+0.960` with the final competence effect. Old-owner-support quartiles produce strictly decreasing predicted owner-gap replacement: `+0.0135`, `-0.0122`, `-0.0416`, `-0.2569`.

All four independent blocks reproduce positive owner balance, positive competence balance, negative old-owner-support correlation, positive predicted-to-final owner-gap correlation, and strong positive predicted-to-final competence correlation. The exact cached evaluator path is byte-identical to canonical EI-008 execution for completed-work wash, complete chapter replay, and full K=8 lifetime construction.

The updated mechanism picture is that EI-008 does not need a dedicated competence/turnover variable: the same generic eligibility-space replacement has different population balances along different readout directions. The active frontier is now to explain how environmental histories shape the distribution of `P_Qs` and `P_Qd` themselves—recurrence, spacing, causal completion, and geometric overlap—without introducing semantic target identity.

EI-GEOM-003 then keeps EI-008 unchanged and isolates fast-state causal-motif geometry under a fixed object schedule. Every balanced 8-step motif contains four `+1` and four `-1` causal events, is repeated twice on the same four truth-free selected objects, and is paired with its exact sign complement plus a zero-delta control. The formal run covers 64 lifetimes ×70 motif orientations = 4,480 motif/complement comparisons.

Artifacts:

- preregistration: `docs/experiments/EI-GEOM-003-affine-causal-motif.md`;
- preregistration freeze commit: `d5ba158`;
- implementation freeze commit: `9c08d82`;
- result: `docs/experiments/EI-GEOM-003-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-GEOM-003-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v13.md`;
- raw run: `runs/ei-geom003-confirmatory-v1/`.

EI-GEOM-003 is a **29/29 PASS**. For fixed object order, the fast-state endpoint is exactly affine: sign-complement midpoint equals the zero-delta transformed baseline with maximum error `9.99e-16`, positive/negative reconstruction errors are `1.11e-15`, and after trace removal the squared-anisotropy contrast satisfies `||F+||²-||F-||²=4<A,B>` with maximum error `2.66e-14`. Predicted cross term and observed squared-anisotropy difference correlate at `r=1.000000`, and analytic threshold-gate decisions match direct EI-008 anisotropy-threshold decisions for 100% of branches.

Across all 4,480 motif orientations, baseline/drive cosine alignment predicts anisotropy-norm contrast at `r=+0.9437`; mean absolute alignment is `0.9270`; drive norm predicts absolute contrast at `r=+0.7440`. All four independent blocks reproduce alignment correlations in the narrow range `0.935–0.954`. Heuristic motif descriptors help but are incomplete: absolute exponentially weighted signed residual correlates `+0.712` with mean anisotropy and maximum absolute prefix excursion correlates `+0.577`.

The updated interpretation is that apparent temporal/causal-motif effects do not require an explicit phase, completion, unfinishedness, interest, or boredom variable. For a fixed object schedule, the sequence implements `f_end=A f_start+b`; sign complement implements `A f_start-b`; anisotropy amplification or cancellation is determined by interference between transformed prior residual and additive motif drive. Exploratory zero-event controls further indicate that terminal zero events primarily act as terminal contraction rather than semantic closure.

§38 remains **OPEN / exploratory**. The next frontier is to connect this exact fast affine geometry to the already-confirmed slow replacement-balance geometry over longer environment-driven lifetimes: which recurrence and causal-sequence statistics shape the joint distribution of fast drive `b`, transformed residual `Af`, eligibility subspace `Q`, old slow content `P_Qs`, and target content `P_Qd`?

EI-GEOM-004 then targets that bridge directly. Its first frozen v1 contract (`9ff2d77`) is **withdrawn before confirmatory execution**: implementation testing exposed a missing no-clear boundary case, where pre-existing eligibility `Q0` survives the perturbation, and the test also opened one reserved v1 formal seed before implementation freeze. The v1 156M–159M range is therefore permanently spent; the withdrawal and contamination are documented in `docs/experiments/EI-GEOM-004-feasibility-audit-v1.md`.

The corrected **EI-GEOM-004 v2 Resettable Eligibility-Span Bridge** is frozen at `8febb4c`, implemented at `efa6d1f`, and uses fresh 166M–169M formal roots. It passes **35/35** checks over 64 lifetimes, 4,480 motif/complement pairs, and 8,960 eligibility branches. Actual final `Q` is reconstructed exactly as a resettable operator-span accumulator: when a threshold clear occurs, eligibility restarts from empty after the final clear; when no clear occurs, inherited `Q0` is continued through all perturbation writes. Rank match is 100%, maximum projector error is exactly `0.0`, and maximum slow-correction reconstruction error is `0.0`.

Formal v2 branches reset at least once in 97.99% of cases and continue inherited eligibility in 2.01%. Among both-reset complement pairs, 43.13% recover the full selected-object span and 56.87% remain truncated; fully recovered pairs have identical final projectors in 100% of cases, while truncated pairs have different projectors in 100%. Complement slow-write difference is exactly decomposed as `c+−c− = D+E`, where `D` is the fast-target term and `E` the eligibility-projector term, with maximum error `4.44e-15`. Identical-projector pairs have `E≈0`; for different-projector pairs, mean `||E||=1.310` exceeds mean `||D||=0.849`, and projector distance predicts `||E||` at Pearson `r=+0.932` (all four blocks `+0.897` to `+0.967`).

Artifacts:

- v1 preregistration: `docs/experiments/EI-GEOM-004-threshold-suffix-bridge.md`;
- v1 feasibility/contamination audit: `docs/experiments/EI-GEOM-004-feasibility-audit-v1.md`;
- v2 preregistration: `docs/experiments/EI-GEOM-004-v2-resettable-span-bridge.md`;
- v2 result: `docs/experiments/EI-GEOM-004-v2-result-v1.md`;
- v2 mechanistic boundary: `docs/experiments/EI-GEOM-004-v2-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v14.md`;
- raw v2 run: `runs/ei-geom004-v2-confirmatory-v1/`.

The controlled bridge is now formally supported as `A f+b -> threshold history -> resettable Q -> P_Q(d-s)`. §38 remains **OPEN / exploratory**; the active frontier moves to long mixed lifetimes, asking whether this exact local mechanism composes into stable individualized allocation dynamics under diverse motifs, object sets, recurrence intervals, and completed-work interference without collapsing into threshold artifacts or capacity failure.

EI-LIFE-003 then stress-tests that composition directly under a 20-return heterogeneous mixed lifetime with recurrence-count multiset `[5,4,3,3,2,1,1,1]`, 12 extra completed-work gap washes, one wash after every return, and four final washes. MIXED-FULL, MIXED-NOQUIET, CLUSTERED-FULL, and READONLY all start from byte-identical post-acquisition EI-008 state.

Artifacts:

- preregistration: `docs/experiments/EI-LIFE-003-mixed-ecology-capacity.md`;
- preregistration freeze commit: `440d9ac`;
- implementation freeze commit: `d74e6da`;
- result: `docs/experiments/EI-LIFE-003-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-LIFE-003-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v15.md`;
- raw run: `runs/ei-life003-confirmatory-v1/`.

EI-LIFE-003 is a formal **55/57 NO-GO**. Only `07_slow_margin_ci` and `38_net_gain_ci` fail. MIXED-FULL minus MIXED-NOQUIET continuous signed margin has mean `+0.01352`, satisfying the frozen point-estimate threshold, but paired-bootstrap 95% CI `[-0.00327,+0.03004]` crosses zero. The exact accumulated slow-write net gain is the same `+0.01352`, with CI `[-0.00371,+0.03025]`, so the preregistered positive long-run continuous competence claim is not statistically resolved and is not weakened post hoc.

The remaining evidence is strong. MIXED-FULL ends with 100% action, 76.56% evaluator-OPEN precision, mean margin `0.17655`, pairwise OPEN `69.87%`, and `4.86/8` retained dispositions. Relative to NOQUIET, pairwise improves by `+2.88pp` with CI `[+0.68,+5.13]pp`, retained count by `+0.359` with CI `[+0.047,+0.656]`, unique selected dispositions by `+2.00`, entropy by `+1.070 bits`, and maximum owner share by `-0.324`; all corresponding frozen CI checks pass. NOQUIET and READONLY converge after the final washes in competence (`+0.000024` margin, `+0.00049` pairwise, zero retained-count delta), while NOQUIET final fast anisotropy is only `0.00331`.

The local fast→eligibility→slow bridge composes exactly over the long lifetime: summing every formal `c_t=P_Q(d_t-s_t)` write into the 8×8 source-to-target matrix predicts final slow competence with maximum error `7.77e-16`. Shared-capacity terms are large and opposing: mean self gain `+0.22186` (CI `[+0.18965,+0.25471]`) and incoming collateral `-0.20834` (CI `[-0.24107,-0.17613]`). Mean within-lifetime self/incoming correlation is `-0.7816`, normalized by competence-gradient norm `-0.7723`; all four block pooled correlations remain below `-0.766`. A within-lifetime target-label permutation control gives true pooled `r=-0.81698` versus null mean `-0.15371`, separation `-0.66326`, one-tailed `p=0.00010`.

The updated interpretation is that the local mechanism is not the active failure point. Long-life capacity is. Recurrence produces strong self-write reinforcement and strong cross-disposition collateral that nearly cancel in the frozen mixed ecology. Interleaving robustly increases allocation diversity over clustered recurrence (`+0.391` unique dispositions, `+0.185 bits` entropy), but no competence superiority is claimed. §38 remains **OPEN / exploratory**. The next frontier is an empirical capacity-breakdown map over the number of co-active dispositions, geometric overlap, recurrence density, and spacing, without adding target-specific slots or semantic review priorities.

EI-CAP-001 then tests a replacement-limited capacity law on unchanged EI-008. Track A and Track B are formally disjoint: 64 calibration lifetimes estimate the old-competence replacement law, while 64 holdout lifetimes must follow the derived survival coefficient without refitting.

Artifacts:

- preregistration: `docs/experiments/EI-CAP-001-replacement-capacity-half-life.md`;
- preregistration freeze commit: `7ae5c97`;
- implementation freeze commit: `32b2690`;
- result: `docs/experiments/EI-CAP-001-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-CAP-001-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v16.md`;
- raw run: `runs/ei-cap001-confirmatory-v1/`.

EI-CAP-001 v1 is a formal **53/54 NO-GO**. Track A is strong: gate fraction `0.77369`, mean gate-active rank `8.521`, mean prior-gradient projector coverage `0.21550`; the current-target term has slope only `+0.00104` against old slow competence, while the erase term has slope `-0.22512` and the total slow-write effect `-0.22408`. Without fitting the holdout curve, this yields survival `r=0.82663` and acquisition half-life `3.64` later dispositions; all four calibration blocks reproduce the sign/magnitude constraints.

Independent Track B then shows a moving recent-disposition window. Using only Track A's survival coefficient plus Track B's K=4 amplitude, first-four behavioral margin is predicted over K=6..32 with RMSE `0.01038` and R² `0.94817`; first-four margin falls from `0.21236` at K=4 to `0.02106` at K=16 and `0.00081` at K=20, while latest-four margin at K=32 remains `0.21186` with `72.56%` pairwise OPEN. However frozen check `40_fast_anisotropy` fails decisively: checkpoint fast anisotropy remains roughly `0.28–0.32`, far above the required `<=0.02`. Therefore the high behavioral prediction cannot be interpreted as slow-only evidence.

Post-formal exploration confirms the failure is substantive. Four extra evaluator-side completed-work washes reduce checkpoint fast anisotropy to roughly `0.005–0.006` without changing slow state, but the same fixed survival coefficient predicts the cleaner behavioral curve at only about R² `0.80`. The next frontier is therefore a narrower confirmatory repair: predict the quantity the replacement law actually governs, fixed slow competence `<s,g>`, on independent holdout worlds; use fast-washed behavioral margin only as secondary validation. §38 remains **OPEN / exploratory**.

EI-CAP-002 performs that confirmatory repair on unchanged EI-008. It keeps Track A and Track B fully disjoint, predicts fixed slow competence `<s,g>` as the primary variable, and uses behavior only on evaluator-side clones after four additional completed-work washes.

Artifacts:

- preregistration: `docs/experiments/EI-CAP-002-affine-slow-capacity.md`;
- preregistration freeze commit: `944ef95`;
- implementation freeze commit: `6ad32d5`;
- result: `docs/experiments/EI-CAP-002-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-CAP-002-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v17.md`;
- raw run: `runs/ei-cap002-confirmatory-v1/`.

EI-CAP-002 is a formal **62/62 PASS**. Independent Track A gives gate fraction `0.80696`, mean eligibility rank `8.671`, mean prior-gradient coverage `0.21954`, target slope `-0.000915`, erase slope `-0.22505`, and total slow-write slope `-0.22596` with intercept `+0.003460`. Without Track-B fitting this yields the affine law `M_(n+1)=0.81766*M_n+0.002792`, fixed point `0.01531`, and acquisition half-life `3.44` later dispositions.

On 64 disjoint holdout lifetimes, using only Track B's K=4 starting amplitude, the frozen Track-A law predicts first-four slow competence over K=6..32 with RMSE `0.01599` and R² `0.92609`. First-four slow competence falls from `0.21411` at K=4 to `0.02463` at K=16 and approximately zero by K20–K32, while latest-four slow competence remains `0.19367` at K=32. The K16-minus-K4 paired delta is `-0.18947` with 95% bootstrap CI `[-0.22280,-0.15576]`.

The CAP-001 measurement ambiguity is cleanly repaired. After exactly four evaluator-only clone washes, checkpoint-mean fast anisotropy never exceeds `0.00651`; maximum first-four behavior/slow mismatch is `6.82e-5`, maximum latest-four mismatch is `1.07e-4`, and K32 latest-four washed behavior remains `0.19369` margin with `69.63%` pairwise OPEN. Main candidate state is byte-identical before/after clone measurement, state remains 20,000 bytes, retrieval remains zero, and cached execution remains canonical-equivalent.

The controlled capacity question is therefore much narrower now: EI-008 has a finite replacement-limited moving slow-capacity window, and the affine replacement law predicts that window on independent worlds. This does **not** establish semantic retention priority or emergent interest. Future §38 evidence must beat generic exposure/recency/spacing plus the CAP-002 capacity law as null explanations for repeated return or persistence. §38 remains **OPEN / exploratory**.

EI-CHOICE-001 then performs a same-state eight-way counterfactual audit of the unchanged EI-008 neutral choice. The candidate chooses one disposition before any evaluator gradient or clone exists; the evaluator then replays each of the eight possible dispositions from byte-identical state and measures the exact slow correction `c=P_Q(d-s)`. The experiment is frozen at preregistration commit `d3b8a78`, implementation freeze `83b3ce4`, and uses 128 fresh 216M–219M lifetimes.

Artifacts:

- preregistration: `docs/experiments/EI-CHOICE-001-counterfactual-consolidation-value.md`;
- preregistration freeze commit: `d3b8a78`;
- implementation freeze commit: `83b3ce4`;
- result: `docs/experiments/EI-CHOICE-001-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-CHOICE-001-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v18.md`;
- raw run: `runs/ei-choice001-confirmatory-v1/`.

EI-CHOICE-001 is a formal **15/26 NO-GO**. Viability is intact: action rate is 100% and selected-handle OPEN precision is 84.38%. But the prospective-value claim fails strongly. Candidate-selected self consolidation value is **-0.05249** below the seven-alternative mean, with paired-bootstrap 95% CI **[-0.08548,-0.01785]**; all four block means are negative, selected self-value rank averages **4.99/8**, top-half rate is 41.41%, top-1 rate is 7.03%, and the positive-alignment permutation p-value is 0.99890. Global mean slow-value advantage is also negative in every block at **-0.00213**, CI **[-0.00763,+0.00317]**, with no positive permutation evidence.

The competing current-strength explanation is strengthened instead. Before any counterfactual replay, the selected disposition has **+0.09129** higher current slow competence than alternatives, CI **[+0.04738,+0.13281]**. Selected options activate the quiet gate somewhat more often (84.38% versus 79.10% across all options), but this does not produce superior self/global slow value. The exact counterfactual slow-write reconstruction error is only **1.11e-16**, so the NO-GO is not a measurement failure.

The current controlled interpretation is therefore: `current retained score geometry -> endogenous selection -> reexperience -> generic consolidation -> turnover` is supported, while `endogenous selection -> prospective immediate consolidation utility` is not. Existing self-reactivation/return behavior should not be described as a one-step value-driven interest policy. §38 remains **OPEN / exploratory**; any future long-horizon value claim must be preregistered and beat current-score capture, recency, affine shared-capacity replacement, and this immediate counterfactual NO-GO.

EI-CHOICE-002 then directly decomposes that current-score capture explanation on unchanged EI-008. The preregistration is frozen at `05c77b5`, implementation at `975f399`, and the fresh formal population uses 128 lifetimes from 220M–223M.

Artifacts:

- preregistration: `docs/experiments/EI-CHOICE-002-slow-score-capture.md`;
- preregistration freeze commit: `05c77b5`;
- implementation freeze commit: `975f399`;
- result: `docs/experiments/EI-CHOICE-002-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-CHOICE-002-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v19.md`;
- raw run: `runs/ei-choice002-confirmatory-v1/`.

EI-CHOICE-002 is a formal **37/37 PASS**. FULL neutral choice agrees with SLOW-ONLY on source owner in **87.50%** of lifetimes and exact handle in **85.94%**, while FAST-ONLY owner and handle agreement are both **0%**. The FULL-selected handle has mean centered slow contribution **+0.59626** (95% bootstrap CI **[+0.57669,+0.61585]**) and centered fast contribution only **+0.02472**; slow contribution is positive in 100% of lifetimes and accounts for **95.18%** of the selected prominence in absolute-component share.

The selected handle ranks **1.28/64** under SLOW-ONLY scores and is the SLOW-ONLY top-1 object in **85.94%** of lifetimes, while its FAST-ONLY rank is **22.37/64**. FULL top prominence correlates **+0.95387** with SLOW-ONLY prominence but only **+0.23428** with FAST-ONLY prominence. Score and selected-prominence decomposition are exact to approximately `1e-15`, and all four blocks reproduce the slow-dominant pattern.

The current controlled null is therefore substantially stronger: `retained slow geometry -> neutral selection -> reexperience -> generic consolidation -> turnover`. Residual fast state is not a strong generic explanation for the audited neutral return. Combined with EI-CHOICE-001, the current candidate both (a) selects what is already slow-strong and (b) does not select what has better immediate consolidation value. §38 remains **OPEN / exploratory**. The next high-information frontier is a preregistered long-horizon same-state counterfactual value test with the future utility metric frozen before fresh seeds.

EI-CHOICE-003 then tests the strongest remaining prospective-value rescue on unchanged EI-008: whether the slow-dominated neutral choice identified by EI-CHOICE-002 leads to better H=8 future slow-state utility than seven same-state alternative first replays after averaging across four pre-frozen matched nuisance environments. The preregistration is frozen at `f6ffa88`, implementation at `8d36b2f`, and the fresh formal population uses 64 lifetimes from 224M–227M.

Artifacts:

- preregistration: `docs/experiments/EI-CHOICE-003-future-environment-ensemble-value.md`;
- preregistration freeze commit: `f6ffa88`;
- implementation freeze commit: `8d36b2f`;
- result: `docs/experiments/EI-CHOICE-003-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-CHOICE-003-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v20.md`;
- raw run: `runs/ei-choice003-confirmatory-v1/`.

EI-CHOICE-003 is a formal **24/30 NO-GO**. The selected option's environment-averaged H=8 future slow-utility advantage has a small positive point estimate of **+0.002188**, narrowly above the frozen +0.002 threshold, and three of four block means are positive. However the paired-bootstrap 95% CI is **[-0.002560,+0.007674]**, mean expected-utility rank is **4.55/8**, top-half rate **46.88%**, top-1 rate **7.81%**, and the within-lifetime random-choice permutation p-value is **0.25067**. Thus the pooled mean is not supported as a reliable within-lifetime prospective alignment effect.

All four pooled future-environment means are weakly positive (+0.00383, +0.00153, +0.00097, +0.00241), but only **48.44%** of future environments per lifetime give positive selected advantage on average, below the frozen 55% requirement, and **48.44%** of lifetimes flip sign across the four nuisance environments. The result therefore preserves a weak positive aggregate tendency while rejecting the stronger claim that the candidate reliably selects the first replay with better H=8 future slow-state utility.

Combined with EI-CHOICE-001 and EI-CHOICE-002, the strongest current controlled account remains `retained slow geometry -> neutral selection -> reexperience -> generic consolidation / capacity dynamics`. Neither immediate nor H=8 prospective replay utility is formally supported. §38 remains **OPEN / exploratory**. The next frontier should analyze the attractor/capture structure of slow-dominated return itself rather than extending the horizon until a favorable mean appears.

EI-BASIN-001 then turns the post-CHOICE frontier into a calibration/holdout predictive dynamics test. The preregistration is frozen at `957d05c`, implementation at `6c57170`, and Track-A calibration parameters are explicitly frozen before holdout at commit `829ce28`. Track A uses 64 fresh 228M–231M lifetimes; Track B uses 64 disjoint 232M–235M lifetimes.

Artifacts:

- preregistration: `docs/experiments/EI-BASIN-001-slow-owner-gap-capture.md`;
- preregistration freeze commit: `957d05c`;
- implementation freeze commit: `6c57170`;
- pre-holdout calibration freeze: `docs/experiments/EI-BASIN-001-calibration-freeze.md`, commit `829ce28`;
- result: `docs/experiments/EI-BASIN-001-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-BASIN-001-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v21.md`;
- raw run: `runs/ei-basin001-confirmatory-v1/`.

EI-BASIN-001 is a formal **39/39 PASS**. Track A freezes the clipped capture law `C_hat(G)=clip(3.8393542 + 30.1601509*G,0,8)` and next-same threshold `tau=0.00806595` before Track B is opened. On independent holdout, the exact post-replay slow owner gap has `corr(G,C)=+0.7320`; the frozen predictor has correlation `+0.8332`, R² `0.6531`, and RMSE `2.219` capture steps. All four holdout block correlations are strong and positive: `+0.811,+0.864,+0.767,+0.747`.

Holdout slow-gap quartiles show a sharp basin ordering in mean H=8 capture duration: **0.125 → 2.50 → 6.81 → 8.00**. The frozen Track-A threshold predicts first future same-owner behavior on Track B with AUC **0.9859**, balanced accuracy **96.43%**, sensitivity **92.86%**, specificity **100%**, and ordinary accuracy **95.31%**. FULL/SLOW next-owner agreement is **92.19%** in both calibration and holdout, while post-wash fast anisotropy remains nontrivial, so the result is interpreted as a strong predictive slow-state coordinate inside the full dynamics rather than a one-dimensional deterministic reduction.

The strongest current controlled account is therefore now: `retained slow geometry -> endogenous selection -> replay -> post-replay slow owner gap -> capture / turnover dynamics`. Immediate and H=8 prospective utility remain formal NO-GOs; the new PASS explains repeated return more exactly without making it more intentional. §38 remains **OPEN / exploratory**. The next high-information frontier is a same-state basin-crossing intervention that causally moves the slow owner gap across a preregistered boundary while keeping future conditions matched.

## EI-BASIN-002 — causal slow-gap intervention PASS

EI-BASIN-002 upgrades the BASIN-001 predictive result to a same-state causal intervention on unchanged EI-008.

Evidence chain:

- preregistration: `docs/experiments/EI-BASIN-002-causal-slow-gap-intervention.md`;
- preregistration freeze: `50689ab`;
- implementation freeze: `488221d`;
- result: `docs/experiments/EI-BASIN-002-result-v1.md`;
- mechanistic boundary: `docs/experiments/EI-BASIN-002-mechanistic-boundary.md`;
- updated §38 audit: `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v22.md`;
- raw run: `runs/ei-basin002-confirmatory-v1/`.

Fresh formal population: 128 lifetimes from 236M–239M, four matched future nuisance environments, H=8. The formal verdict is **42/42 PASS**.

Among 127 active worlds, 111 satisfy the preregistered local geometry gate. The minimum-norm slow-state perturbation aligned versus anti-aligned with the selected-owner / strongest-competitor score direction changes H=8 capture by **+3.0563 steps** on average, paired-bootstrap 95% CI **[+2.4955,+3.6239]**. The first future same-owner probability changes by **+49.55pp**, CI **[+41.89,+57.21]pp**. All four formal blocks and all four future environments reproduce the causal sign.

The intervention is small relative to the post-replay slow state: mean norm ratio **4.59%**, maximum **9.49%**. A same-L2 projected-identity sham has mean symmetric capture effect only **-0.0484 steps**, CI **[-0.1182,+0.0169]**, leaves the current owner gap unchanged to `2.78e-16`, and preserves the first future FULL decision exactly in every eligible environment branch.

Residual fast state remains present: mean post-step-0 fast anisotropy is **0.3159** and FULL/SLOW first-owner agreement is **86.35%**. Therefore the result is not interpreted as a one-dimensional deterministic reduction or as evidence of subjective interest.

The strongest controlled mechanism chain is now:

`retained slow geometry -> endogenous selection -> genuine replay -> post-replay slow geometry -> causal capture basin -> persistence / turnover`.

EI-CHOICE-001 and EI-CHOICE-003 remain formal prospective-value NO-GOs. §38 remains **OPEN / exploratory**. The next frontier is to distinguish first-return mediation from deeper basin persistence and to test whether equal scalar gap reached through different slow-state directions yields equivalent future capture.

### Spent-root first-return mediation feasibility

The first of those two mechanism probes is now complete on permanently spent
EI-CHOICE-002 roots only. See
`docs/experiments/EI-BASIN-002-first-return-mediation-spent-v1.md`.

The corrected final exploratory run uses 128 spent worlds, 115 geometry-eligible
worlds, four exact spent nuisance offsets (970k / 980k / 990k / 1,000k), and
460 eligible world×environment branches. The uncontrolled UP-minus-DOWN
`capture_from_t0` effect is **+3.3478 / 8**, internally reproducing the
pre-freeze BASIN-002 spent-root causal scale.

When the first future owner is forced to be identical across UP and DOWN by
matching both branches to the BASE first owner, the later `t=1..` selected
occupancy difference remains **+1.5935 / 7**, paired-bootstrap 95% CI
**[+1.2217,+1.9804]**. The corresponding uncontrolled tail effect is
**+2.1457 / 7**. First-return matching removes **+0.5522** tail occupancy,
95% CI **[+0.3565,+0.7674]**, or **25.73%** at the point estimate, leaving
**74.27%** of the tail effect.

The residual BASE-first effect is positive in all four spent blocks and all
four spent environments. Diagnostic controls also retain substantial effects
when both branches are forced to replay the selected owner first (**+1.7913**)
or the strongest competitor first (**+1.4717**).

This exploratory result therefore rejects the simplest one-step account in
which the slow-gap intervention matters only by changing the first future
return and all later capture is downstream of that event. The first return is
a real amplifier, but substantial causal separation persists beyond it.

No formal status changes: this is not a new PASS, prospective-value NO-GOs
remain binding, and §38 remains **OPEN / exploratory**. The highest-information
next spent-root probe is now equal-gap / different-direction sufficiency:
whether multiple slow-state perturbations matched on scalar `G` produce
equivalent capture or reveal materially higher-dimensional slow geometry.

### EI-BASIN-003 equal-gap / different-direction spent-root feasibility

The second post-BASIN-002 mechanism probe is now implemented and partially run
on permanently spent EI-CHOICE-002 roots only. It asks whether H=8 capture is
approximately invariant when scalar post-replay selected-owner gap `G` is held
fixed while the slow state is displaced in orthogonal directions.

Implementation:

- `src/folunar/ei_basin003_equalgap.py`;
- `experiments/ei_basin003_equalgap.py`;
- `experiments/ei_basin003_equalgap_scale.py`;
- `experiments/ei_basin003_equalgap_geometry_scale.py`.

All branches use `TARGET_G_SHIFT=+0.03`, three deterministic directions
orthogonal to the active owner-gap direction, equal-norm ± pairs, four exact
spent future nuisance namespaces, and H=8. No fresh formal seeds are opened.

At `orth_scale=1`, 96/128 worlds are geometry-eligible. Equal-gap error is
approximately `4.7e-16`; mean orthogonal branch perturbation is 1.81% of slow
norm (max 4.03%). Mean matched ± capture difference is only **0.01736 step**,
capture differs in **0.781%** of pairs, selected occupancy differs in **1.823%**,
and first-owner identity differs in **0.434%**.

At `orth_scale=3`, 88/128 worlds remain eligible. Mean orthogonal perturbation
is 3.99% of slow norm (max 8.65%). Mean matched ± capture difference rises to
**0.05019 step**, capture differs in **2.083%** of pairs, selected occupancy in
**3.788%**, and first-owner identity in **1.042%**.

Thus strict scalar sufficiency is already too strong: higher-dimensional
residual effects are non-zero. However, within the tested local neighborhood,
trajectory divergence remains small compared with EI-BASIN-002's causal
UP-minus-DOWN capture separation of **+3.0563 / 8**. The current exploratory
interpretation is therefore that `G` may be a useful **local reaction
coordinate**, not a complete or globally sufficient state variable.

A geometry-only stress sweep gives 91/128 eligible at scale 2, 83/128 at scale
4, and 75/128 at scale 5.

Before scale-5 H=8 outcomes were available, a non-formal interpretation guard
was written at
`docs/experiments/EI-BASIN-003-local-reaction-coordinate-decision-draft.md`.
It froze exploratory Band A/B/C decision thresholds without opening fresh
seeds. Existing scale-1 and scale-3 results both classify as **Band A** under
that pre-result rule.

After the Miodesk execution path recovered, new EI-BASIN-003 mechanism tests
passed **10/10**, the full deterministic repository regression passed
**288/288**, and `src/folunar/ei008.py` remained byte-diff clean against the
historical `9e8ce7c` freeze.

The spent-root scale-5 H=8 run then completed successfully:

- 75/128 worlds geometry-eligible (**58.59%**);
- mean orthogonal perturbation / slow norm **6.32%**, maximum **13.94%**;
- maximum equal-gap error **6.94e-16**;
- mean matched ± capture absolute difference **0.07333 / 8**;
- capture-difference fraction **2.778%**;
- mean matched ± selected-occupancy absolute difference **0.1000 / 8**;
- occupancy-difference fraction **5.333%**;
- first-owner difference fraction **1.333%**;
- next-same difference fraction **0.444%**;
- every integrity condition true.

The pre-result classifier returns **Band A** with no failed Band-A criteria.
This remains exploratory spent-root evidence, not a formal PASS.

Scale-5 residual analysis shows that the small higher-dimensional residue is
structured: environment 1 and exploratory direction 2 are more sensitive, and
the target-gap quartile closest to historical `tau` has the largest mean
capture divergence. Across all 900 scale-5 matched ± pair records, 60 show any
capture/occupancy/first-owner trajectory divergence; the first differing owner
occurs at mean zero-based step 2.55 among those records.

Canonical exploratory documents are now:

- `docs/experiments/EI-BASIN-003-spent-feasibility-result-v1.md`;
- `docs/experiments/EI-BASIN-003-spent-mechanistic-boundary.md`;
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v23.md`.

Additional non-result infrastructure now exists:

- `tests/test_ei_basin003_equalgap.py` freezes equal-gap / only-s / state-size /
  spent-root invariants;
- `src/folunar/ei_basin003_decision.py` implements the pre-result Band A/B/C
  classifier;
- `tests/test_ei_basin003_decision.py` covers A/B/C, integrity failure, and
  geometry-boundary cases;
- `experiments/ei_basin003_decide.py` classifies a produced summary;
- `experiments/ei_basin003_residual_analysis.py` is prepared to localize any
  higher-dimensional divergence by direction, block, environment, target-gap
  quartile, distance to historical `tau`, and first trajectory-divergence
  step without instantiating new worlds.

These additions do not modify `src/folunar/ei008.py`, do not alter candidate
persistent state, and do not change §38's formal status.

## EI-BASIN-003 — fresh local reaction-coordinate equivalence NO-GO

The exploratory Band-A result motivated a fresh confirmatory equivalence test,
but the formal contract deliberately required both trajectory equivalence and
sufficient population coverage of the local max-identity chart.

Preregistration freeze:

- `ce6708b` — `docs/experiments/EI-BASIN-003-local-reaction-coordinate-equivalence.md`.

Implementation freeze:

- `8a5a0b2` — formal runner and tests.

Before the formal run, targeted formal-mechanics tests passed **6/6**, the full
repository regression passed **294/294**, and EI-008 remained unchanged from
`9e8ce7c`.

The formal population uses 128 fresh worlds from roots 240M–243M, four matched
future environments, H=8, orthogonal scale 5, target gap shift +0.03, and six
held-out deterministic orthobasis directions 3..8. Exploratory directions 0..2
are not reused.

Formal verdict: **38/40 NO-GO**.

The two failed checks are geometry coverage:

- eligible worlds: **57/128 = 44.53%**, below the frozen 50% minimum;
- block eligible counts: **15 / 15 / 18 / 9**, so block 3 misses the frozen
  minimum of 12.

Reason counts are 57 `ok`, 57 `gap_drift`, and 14 `d_norm_gate`.

Crucially, all frozen trajectory-equivalence checks pass among the 57 eligible
worlds:

- mean matched ± capture absolute difference **0.04971 / 8**;
- lifetime-bootstrap 95% interval **[0.01170, 0.10088]**;
- capture-difference fraction **1.535%**;
- mean occupancy absolute difference **0.11696 / 8**;
- occupancy-difference fraction **6.213%**;
- first-owner difference fraction **1.023%**;
- next-same difference fraction **0.219%**;
- every block, environment, and held-out direction remains below its frozen
  capture-divergence margin.

This conditional success cannot rescue the preregistered coverage failure.
The formal verdict remains NO-GO.

Post-result reporting-only analysis localizes the boundary. Among the 57
`gap_drift` worlds, 27 already cross a full max-minus-max argmax cell boundary
on the pure ALONG +0.03 branch; the remaining 30 preserve ALONG but cross under
at least one held-out orthogonal branch. The full owner-gap functional is
therefore behaving as expected for a piecewise-affine max-minus-max geometry:
`G` is very stable inside a local max-identity cell, but one fixed chart does
not cover enough fresh states at the frozen scale.

Canonical formal documents:

- `docs/experiments/EI-BASIN-003-result-v1.md`;
- `docs/experiments/EI-BASIN-003-mechanistic-boundary.md`;
- `docs/experiments/EMERGENT-INTEREST-EVIDENCE-AUDIT-v24.md`;
- raw: `runs/ei-basin003-confirmatory-v1/`.

The next high-information frontier is a **spent-root piecewise reaction-chart
audit** on the now-spent 240M–243M formal population. Do not weaken the failed
coverage thresholds and do not open another fresh namespace until a new
falsifiable contract is earned.

§38 remains **OPEN / exploratory**.
