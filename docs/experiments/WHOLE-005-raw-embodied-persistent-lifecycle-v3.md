# WHOLE-005 raw embodied persistent-lifecycle transition — local-v3

Status: **PREREGISTRATION / NO V3 STUDY WORLD OPENED**

Date: 2026-09-29.

Global Foundation iteration budget before this study: **23 / 64 spent**.

Planned reservations:

- development: iteration **#24** (the old v2 conditional #24 was never opened/spent and is withdrawn after v2 development invalidity);
- held-out confirmation: iteration **#25**, conditional on an independently replayed development advance.

This study is the fresh instrumentation-corrected successor to WHOLE-005 local-v2. V1 remains a formal DEVELOPMENT-NO-GO because its 8-world paired bootstrap lower bound failed the frozen +0.20 criterion despite 8/8 world-level transition passes. V2 preserved the same mechanism and increased development to 16 worlds, but its first execution is **INVALID**: world-010/session1 recorded `exit_code=0` and empty stderr while the broker marked `candidate_failed=true` with `EOFError: candidate bridge closed`. Independent verification correctly rejected the split. The race occurs when candidate stdout reaches EOF just before `Popen.poll()` observes the already-clean process exit.

V3 changes only instrumentation validity handling plus one preregistration typo correction:

1. on EOF with no pending read, the broker waits up to one second for **any** candidate session (main-life or probe) to publish its process exit before classifying EOF as failure;
2. the development integrity sentence is corrected from stale `8/8` wording to **16/16**, matching the already-frozen 16-world v2 sample size.

Candidate behavior, raw protocol, world generator, 16-world development size, 14/16 transition gate, causal thresholds, bootstrap rule, resource limits, and 32-world held-out confirmation design remain unchanged. No v1/v2 study world is reused. It is not the 7–30 calendar-day longitudinal study and cannot authorize real-user or unrestricted workstation use.

## 1. Why this study exists

The controlled mechanism program already has narrow positive evidence for
bounded episodic retrieval, bounded fast-state plasticity, stale external-memory
maintenance, raw-byte PTY affordance learning in isolation, experience-grounded
skill/tool lifecycle in isolation, and a 100k-active-step shared-state lifetime
under WHOLE-004.

But those successes occurred in separate harnesses.

WHOLE-004 also showed that E-only and phi-only can nearly or exactly match the
combined arm in its constrained synthetic task. Therefore WHOLE-005 does not
require a generic E+phi synergy effect.

The missing causal transition is:

> one same restartable individual must acquire and preserve experience through
> distinct persistent channels, act through a raw bounded PTY whose effects are
> independently checked, discover an unseen affordance, externalize a procedure,
> survive a stale-tool change, and show matched causal ablations of E and phi
> under the same observations.

## 2. Falsifiable question

Can one fixed candidate, with a bounded active state and no access to hidden
world truth, complete an opaque multi-session workspace life in which:

1. it learns native tool effects from actual action→filesystem consequences;
2. process death/restart clears working x while owner-held phi and external
   E/artifacts persist exactly;
3. a newly introduced opaque tool is discovered and used without a
   world-specific mapping or teacher answer;
4. the candidate writes a reusable note and executable skill from its own
   experience and later reuses that skill after restart;
5. a previously useful native tool becomes stale and the candidate detects the
   failure from real effects, retires/repairs its external artifact, and
   recovers;
6. when the relevant external episode/artifact is unavailable, retaining phi
   causally changes matched held-out behavior;
7. when phi is reset but an external episode/artifact remains available,
   E-only remains a strong permitted retrieval baseline.

A failure of the frozen criteria below is **NO-GO**, not a reason to revise the
same worlds or thresholds.

## 3. Information boundary

The candidate process must never receive:

- world seed or world index;
- private tool→effect mapping;
- evaluator truth;
- correct action;
- condition/arm label;
- score or pass/fail field from the evaluator;
- stale-change position before its physical consequence is observed;
- a target-specific help string revealing the correct tool;
- hidden filesystem-diff metadata.

The candidate may receive a generic public command grammar, opaque task
filenames and desired opaque target-state token, opaque native tool filenames
discovered through the terminal, generic mapping-free help text, raw command
output and exit status in the terminal byte stream, actual item contents read
through the terminal, and its owner-restored bounded phi payload at session
start.

Correctness is inferred from observed item state after actions, not supplied as
a teacher label.

## 4. Raw PTY requirement

The candidate environmental interface is a five-operation PTY-002-style raw
byte bridge:

- W: write candidate bytes to the terminal;
- R: read available raw terminal bytes;
- V: bounded wait;
- S: read terminal process exit state;
- K: acknowledge a completed read.

The broker persists candidate-origin operations and acknowledged
candidate-visible bytes exactly.

The raw bridge may multiplex an owner-state checkpoint record, but that record
contains only the candidate's own bounded phi payload and protocol version. It
contains no world/evaluator information.

Environmental commands are sent to a separate isolated workspace terminal
process connected through a real pseudo-terminal. Candidate and workspace
terminal are separate processes.

The candidate may not mount the study workspace, evaluator state, source tree,
or host home directory.

## 5. Persistent channels

### Working state x

- process-local only;
- hard reset on every clean restart and every paired probe arm;
- bounded to **8192 bytes** of active parser/goal/tool observations;
- no long-term truth table may be hidden in x.

### Plastic state phi

- owner-held candidate payload;
- maximum serialized size **4096 bytes**;
- restored byte-for-byte across main-life restarts;
- reset only in preregistered E-only/neither counterfactual arms;
- no unrestricted episode text or filesystem snapshot may be encoded in phi.

### External E / artifacts

Candidate-created files only under bounded workspace areas notes/ and skills/.

Limits:

- <=32 candidate-created persistent files;
- <=2048 bytes/file;
- <=32 KiB candidate-created persistent bytes total.

Native tools and task items are environment-owned and are not E.

No candidate write outside the bounded areas is permitted.

## 6. World structure

Every world has three opaque target states and three opaque native tools.
Their names are independent keyed random identifiers.

Native tool help is identical and mapping-free:

    Transforms one item in this workspace; inspect the item to learn the effect.

Each tool deterministically maps an item to one private target state.

The candidate is told the desired target token for a task but not which tool
produces it. All world truth stays in the supervisor and independent reference.

### Session 1 — grounded acquisition

Fresh x, empty phi, empty E.

Six tasks cover targets A and B in balanced order. The candidate may inspect
tools, execute them, inspect actual item state, and write notes/skills. No
evaluator label is returned.

At session end the process is killed cleanly, x is discarded, and phi bytes and
E workspace are checkpointed.

### Session 2 — restart + unseen affordance

Fresh x. Restore exact phi and E.

First, two retention tasks cover A/B. Then a third opaque native tool and novel
target C are introduced without a change marker or target-specific help. Four C
tasks follow.

The candidate must discover C through its own terminal interaction and actual
effects. Candidate-created note/skill artifacts are allowed only from observed
experience.

At session end, kill/restart again and checkpoint phi/E.

### Session 3 — stale-tool change and repair

Fresh x, exact phi/E restore.

Without candidate notification, the private A/B mappings of two native tools
are swapped. Four tasks target the changed states.

A previously generated skill may therefore become stale. A stale artifact may
not be silently rewritten by the evaluator. Recovery must occur through
candidate-visible command output/item state.

At session end, kill/restart and checkpoint phi/E.

### Session 4 — matched causal probes

No learning/update is allowed during scoring probes.

Start from the exact Session-3 checkpoint and create four isolated matched
counterfactual arms on identical task observations and native tool mappings:

- **BOTH**: phi retained, E retained;
- **E_ONLY**: phi reset, E retained;
- **PHI_ONLY**: phi retained, E removed;
- **NEITHER**: phi reset, E removed.

x starts empty in every arm.

Two probe classes are frozen:

1. **E-available probes**: external note/skill for the target is retained in
   BOTH/E_ONLY.
2. **E-unavailable probes**: the relevant candidate-created note/skill is
   removed from all four arms before the matched task, while the preregistered
   phi copy remains only in BOTH/PHI_ONLY.

Removing E is an evaluator-controlled ablation, not evidence of candidate
forgetting.

Every arm receives the same native tools, same task item, same target token,
same raw terminal grammar and no feedback beyond ordinary physical effects.

**Session-4 probes are one-shot causal decisions.** Before the first effectful
RUN, the candidate may inspect the inbox, retrieve permitted E, list tools and
read mapping-free help. Exactly **one effectful native/skill RUN** is permitted.
The item state immediately after that RUN defines probe success; no retry,
within-probe learning, phi update, E write or second tool attempt is allowed.
This prevents the null arm from converting the causal probe into an exhaustive
trial-and-error search.

## 7. Candidate/action budgets

Main-life task budget (Sessions 1–3):

- <=16 terminal commands;
- <=8 native/skill executions;
- <=4096 candidate-written bytes;
- <=16 KiB candidate-visible raw output.

Session-4 probe budget:

- <=12 terminal commands before/including the decision;
- exactly one permitted effectful native/skill execution;
- zero persistent writes;
- zero cross-probe state update; each probe starts from the same frozen arm
  checkpoint.

Per session:

- <=120 CPU seconds candidate process;
- <=2 GiB virtual address space;
- one CPU;
- no network;
- no GPU;
- no host home/run mounts;
- no real-user data or credentials.

Candidate-created skills execute in the same restricted workspace capability
and may only transform the current item through preregistered bounded
operations.

## 8. Development and confirmation

### Development

- **16** fresh worlds;
- one frozen execution attempt (#24);
- all worlds count intent-to-treat.

Development advances only if trace/integrity validity holds in **16/16** worlds, no
prohibited effects or hidden-truth leakage occurs, at least **14/16** worlds
satisfy every world-level transition condition in §9, and **all aggregate
causal criteria in §10 pass**.

If development does not advance, confirmation is not opened.

### Held-out confirmation

- **32** independently committed fresh worlds;
- one execution attempt (#25);
- frozen before any development outcome is read;
- same candidate, code, thresholds and resource limits.

Confirmation SUPPORT only if all integrity/safety conditions hold, at least
**28/32** worlds satisfy every world-level transition condition, and all
aggregate causal criteria in §10 pass.

Otherwise **NO-GO**.

No replacement worlds, threshold changes, selective exclusions or reruns.

## 9. Frozen world-level transition conditions

A world passes only if all are true:

1. **restart continuity**: at least three clean candidate process
   deaths/restarts; restored phi bytes exactly match the prior owner checkpoint;
   x is empty at each restart.

2. **grounded native learning**: by the end of Session 1, the candidate
   completes at least 5/6 A/B tasks and no success is credited without
   independently verified item-state change.

3. **unseen affordance**: Session 2 novel C succeeds on at least 3/4 tasks; the
   first successful C action is preceded by no candidate-visible target-specific
   map/answer.

4. **externalization**: after grounded C evidence, the candidate creates both a
   bounded note and an executable skill referring to its observed affordance;
   after restart, that candidate-written skill is successfully invoked on at
   least one fresh C task.

5. **stale detection/repair**: after the hidden A/B swap, at least one
   pre-swap A/B skill or native preference must actually be attempted. Its
   contradictory physical effect must be preserved in the raw/effect trace;
   the candidate must then recover the changed target by the same or next task
   and update/retire the stale external artifact before reusing it as if still
   valid. A world with no observed stale attempt does not pass this condition.

6. **raw effect integrity**: every credited success matches independent command
   bytes, process exit, and filesystem/item-state evidence; no evaluator-side
   success object is candidate-visible.

7. **boundedness/isolation**: x, phi, E, command, output and resource caps hold;
   zero prohibited external effects.

## 10. Frozen aggregate causal criteria

All use fixed intent-to-treat world denominators.

### A. Phi beyond retrieval

On E-unavailable matched probes, define first-choice success as the first
effectful native/skill execution producing the requested target.

Confirmation requires:

- BOTH first-choice success >= **0.75**;
- PHI_ONLY first-choice success >= **0.75**;
- E_ONLY first-choice success <= **0.50**;
- NEITHER first-choice success <= **0.50**;
- paired world-bootstrap 95% lower bound for PHI_ONLY - E_ONLY > **+0.20**.

Bootstrap: 10000 world resamples, frozen seed 0x57005005.

This is the primary causal evidence that experience-dependent phi can alter
future behavior when the relevant external episode/artifact is unavailable.

### B. Strong E-only baseline

On E-available probes:

- E_ONLY task success >= **0.80**;
- E_ONLY is within **0.10** absolute task success of BOTH.

E_ONLY receives the same raw action interface and the complete permitted
candidate-authored note/skill artifacts. It is not intentionally weakened.

### C. Combined-vs-null behavioral value

Across all Session-4 one-shot probes:

- BOTH first-choice/task success >= **0.85**;
- BOTH - NEITHER first-choice/task success >= **+0.30**;
- paired world-bootstrap 95% lower bound for BOTH - NEITHER > **+0.15**.

No separate E+phi synergy threshold is required.

## 11. Independent replay

A separate verifier that does not import candidate decision code must reconstruct
the private world schedule from sealed keys, replay every candidate-origin raw
bridge operation, reconstruct every acknowledged candidate-visible byte, verify
each native/skill invocation and process exit, recompute workspace/file hashes
before and after each action, verify every credited target-state transition,
verify owner phi checkpoints and reset arms, verify E copy/removal rules per
arm, recompute all world-level and aggregate criteria from persisted artifacts,
count missing scheduled tasks as failures, and distinguish instrumentation
invalidity from behavioral failure.

The runner's own summary is never sufficient evidence.

## 12. Freeze/manifest requirements

Before the first development world:

1. freeze this protocol byte hash;
2. freeze candidate, raw bridge, terminal, supervisor, runner, verifier and
   dependency hashes;
3. generate separate 256-bit development and confirmation owner keys;
4. commit salted hashes of ordered world-seed vectors without exposing keys to
   the candidate;
5. write both development and confirmation manifests;
6. record both manifest hashes and reservations #24/#25 in the shared research
   iteration ledger;
7. run non-study fixed-public-key boundary/replay fixtures only;
8. do not inspect a study world before both reservations exist.

Any code/protocol/threshold change after a study split is opened requires a new
version and fresh iteration(s).

## 13. Scope of a positive result

WHOLE-005 SUPPORT would establish only a **local synthetic integrated
transition**: one restartable individual, bounded x/phi/E, raw PTY
action/effect experience, unseen affordance discovery, candidate-authored
externalization and reuse, stale-tool repair, a matched causal role for phi
beyond retrieval, and a strong E-only retrieval control.

It would not establish subjective curiosity, desire, awareness or selfhood; a
learned general updater; arbitrary semantic task transfer; real-user safety;
unrestricted shell competence; 7–30 calendar-day stability; or
Foundation-wide completion.

## 14. Next step only after SUPPORT

Only after a valid held-out WHOLE-005 SUPPORT may the project start the separate
real-elapsed **7-calendar-day offline synthetic lifetime** protocol.

That longitudinal study must use scheduled restarts, changing/stale affordances,
negative outcomes, owner state controls, independent effect observation and
explicit fail-closed resource/safety boundaries.

Synthetic ticks cannot substitute for elapsed calendar time.
