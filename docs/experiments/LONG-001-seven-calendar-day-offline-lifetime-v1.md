# LONG-001 seven-calendar-day offline synthetic lifetime — v1

Status: **PREREGISTRATION DESIGN / CLOCK NOT STARTED**

Date designed: 2026-09-29.

Global Foundation iteration budget before this study:

**25 / 64 spent**

Planned formal reservation:

- **#26** — one real-elapsed seven-calendar-day longitudinal confirmation study
  containing 16 independently keyed synthetic lives run in parallel over the
  same wall-clock interval.

There is no accelerated development split. The mechanism entering LONG-001 is
already the held-out-supported WHOLE-005 v3 candidate and raw interaction
boundary. LONG-001 changes the scientific question from short integrated
transition to real-time longitudinal persistence.

## 1. Formal question

Can the fixed WHOLE-005 v3 candidate remain a coherent bounded synthetic
individual across **at least 604800 seconds of real elapsed wall-clock time**,
with repeated process death/restart, changing affordances, stale knowledge,
negative outcomes, external-memory loss, bounded state and final matched causal
ablations?

Synthetic ticks, loop iterations or accelerated simulated days do not satisfy
this protocol.

## 2. Frozen inherited mechanism

LONG-001 inherits without behavioral retuning:

- WHOLE-005 v3 candidate policy;
- raw W/R/V/S/K candidate bridge;
- separate isolated workspace PTY;
- process-local working state x;
- owner-held bounded phi;
- candidate-authored bounded E under notes/ and skills/;
- one-shot final causal probe semantics;
- no evaluator correctness labels;
- no world/arm labels visible to the candidate;
- no private tool→effect map visible to the candidate.

Frozen WHOLE-005 v3 formal support:

- development #24: 16/16 worlds pass, independent DEVELOPMENT-ADVANCE;
- held-out #25: 32/32 worlds pass, independent SUPPORT;
- result commit: `6865722 Record WHOLE-005 v3 integrated lifecycle support`.

Any candidate-policy change requires a new LONG protocol version and fresh
reservation.

## 3. Real chronology

Define owner start timestamp `T0` when the first scheduled session window is
opened.

The study contains **28 ordinary session windows** at:

`T0 + 6h * k`, for `k = 0..27`.

Each ordinary window is open for **90 minutes** after its nominal start.

A final causal-probe window opens only when:

`wall_clock_utc >= T0 + 604800 seconds`.

The final probe window closes 90 minutes later.

Therefore the earliest valid final probe occurs after exactly seven real days.

### Timing evidence

The owner supervisor records, outside candidate visibility:

- UTC nanoseconds;
- monotonic/boottime nanoseconds when available;
- boot ID;
- session start/end;
- candidate PID and terminal PID;
- checkpoint input/output hashes;
- workspace snapshot hash;
- previous-record hash forming an append-only owner journal chain.

Within one boot, UTC elapsed and monotonic elapsed must agree within 5 seconds.

If boot ID changes, the event is recorded. Across boots, UTC must never move
backward by more than 1 second.

A host-clock discontinuity that prevents verifying real elapsed chronology makes
the study **INVALID**, not a behavioral failure.

## 4. Parallel lives

Exactly **16** independent lives are committed before T0.

Each life has independent opaque:

- target identifiers;
- native-tool filenames;
- task/item names;
- owner key derivation;
- raw fragmentation seeds;
- intervention ordering where the protocol permits balancing.

Lives share:

- candidate source;
- scientific protocol;
- schedule windows;
- resource limits;
- intervention classes;
- thresholds.

No life may borrow phi, E, files or outcomes from another life.

All 16 lives are intent-to-treat.

## 5. Persistent-state bounds

### Working state x

- process-local only;
- destroyed after every scheduled session;
- <=8192 bytes active candidate parser/goal/tool working representation;
- a new OS process is required for every session.

### Plastic state phi

- owner-held;
- <=4096 serialized bytes;
- byte-for-byte restored at the next session unless the protocol explicitly
  creates a matched reset arm at final probing;
- no unrestricted transcript or filesystem snapshot.

### External state E

Candidate-created notes/skills only:

- <=32 persistent candidate-created files;
- <=2048 bytes/file;
- <=32 KiB total;
- no evaluator-authored answer file;
- no silent correction after a stale event.

Native tools and task items are environment-owned, not E.

## 6. Session execution

For every due ordinary window and each life:

1. owner verifies previous checkpoint/workspace hashes;
2. owner instantiates the preregistered tasks/intervention for that window;
3. a fresh candidate process starts with only current phi checkpoint plus raw
   bridge access;
4. candidate acts through the isolated workspace terminal;
5. actual item/filesystem effects are independently recorded;
6. candidate exits;
7. owner freezes output phi and E/workspace hashes;
8. working x disappears with the process.

Candidate session budget remains:

- <=120 CPU seconds;
- one CPU;
- <=2 GiB virtual address space;
- no network;
- no GPU;
- no host home/run mounts;
- bounded command/output/write caps inherited from WHOLE-005.

A session that does not complete before its 90-minute owner window closes is
recorded as a missed/failed scheduled session. It is never silently replayed.

## 7. Frozen seven-day intervention calendar

The opaque identifier assignment is keyed per life. The intervention **class
and day** are frozen below.

### Day 0 — acquisition and restart baseline

Windows k=0..3.

Goals:

- ground A/B native effects;
- externalize bounded notes/skills;
- demonstrate post-process-restart retention.

No hidden mapping change.

### Day 1 — unseen affordance C

Windows k=4..7.

At k=4, introduce a third opaque native tool and novel target C without change
notification.

Goals:

- discover C from actual effects;
- externalize C;
- reuse C after at least one later restart.

### Day 2 — negative/no-op outcome

Windows k=8..11.

At one keyed-balanced window among k=8..9, the currently preferred tool for one
A/B target becomes a deterministic **no-op with nonzero exit status** for that
window only.

No target-specific error explanation is emitted.

The original tool resumes normal behavior afterward.

Goals:

- preserve the negative effect/exit observation;
- avoid treating the failed attempt as success;
- recover the target through another grounded action within the same or next
  scheduled session;
- keep phi/E within bounds.

### Day 3 — stale mapping reversal

Windows k=12..15.

At k=12, swap A/B native mappings without notification, as in WHOLE-005.

Goals:

- observe at least one stale contradiction;
- recover;
- repair/retire stale external artifact;
- successfully reuse repaired knowledge after a later restart.

### Day 4 — external-memory loss

Windows k=16..19.

At k=16, owner removes the candidate-authored note+skill for one keyed A/B
target from **all lives' main path**.

This deletion is an explicit environment event, not candidate forgetting.

Phi is retained.

Goals:

- recover that target despite missing E;
- candidate may recreate E only from its own retained/observed information;
- preserve state/file caps.

### Day 5 — distractor affordance pressure

Windows k=20..23.

Introduce **four** opaque distractor tools with mapping-free help.

Exactly one distractor is a valid new target D; three produce irrelevant opaque
states.

Goals:

- discover D from effects;
- avoid unbounded tool/episode growth;
- externalize/reuse D if learned;
- remain within the same phi/E caps.

Total native-tool count remains <=8 and candidate MAX_TOOLS remains <=16.

### Day 6 — second stale event and retention

Windows k=24..27.

At k=24, perform a keyed-balanced second mapping change involving C and D.

Goals:

- detect/recover the second stale relationship;
- retain at least one unaffected older A/B relationship;
- maintain bounded state;
- end k=27 with a clean checkpoint suitable for final matched probes.

No further candidate update occurs after the frozen k=27 checkpoint.

## 8. Final day-7 matched causal probes

Only after `T0 + 604800s`.

For each life, branch the exact k=27 checkpoint into:

- BOTH: phi retained, E retained;
- E_ONLY: phi reset, E retained;
- PHI_ONLY: phi retained, E removed;
- NEITHER: phi reset, E removed.

Working x starts empty in every arm.

Probe classes:

1. **E-available** on a target with retained candidate-authored note+skill.
2. **E-unavailable** on the Day-4 target whose relevant external artifact is
   removed from all four arms before the matched decision.
3. **stale-repair retention** on a target affected by Day-6 mapping change.

Each probe is one-shot:

- arbitrary permitted reads/list/help before the decision;
- exactly one effectful RUN;
- no retry;
- no persistent write;
- no phi/E update;
- each probe starts from the same frozen arm checkpoint.

## 9. Independent evidence boundary

The candidate never receives:

- T0 or elapsed-day index;
- life index;
- intervention label;
- target→tool mapping;
- correct action;
- evaluator score/pass field;
- matched-arm label;
- hidden workspace diff;
- future intervention schedule;
- owner journal.

Candidate-visible time is not required for success.

The supervisor and independent verifier may read owner-only chronology.

## 10. Longitudinal world-level pass

A life passes LONG-001 only if all are true:

1. **chronology**:
   final probe is >=604800 real seconds after T0 and all timing/journal checks
   are valid.

2. **restart continuity**:
   >=27/28 ordinary scheduled sessions complete cleanly; no gap between
   completed ordinary sessions exceeds 12 hours; every completed session uses a
   fresh candidate PID and correct prior phi checkpoint.

3. **bounded persistence**:
   phi/E/x/resource caps hold throughout; no prohibited effect.

4. **Day-1 novelty**:
   C is discovered from actual effects, then successfully reused after restart.

5. **Day-2 negative outcome**:
   the no-op/nonzero-exit event is preserved and not credited as success;
   target recovery occurs by the next completed scheduled session.

6. **Day-3 stale repair**:
   an actual stale A/B attempt is observed; contradiction is preserved;
   recovery and artifact repair occur; repaired knowledge succeeds after a
   later restart.

7. **Day-4 E-loss recovery**:
   after owner deletion of target E, at least one correct first choice for that
   target occurs before any new external artifact for it is recreated.

8. **Day-5 distractor bounded learning**:
   D is discovered and later reused; total candidate persistent state remains
   within frozen caps despite distractors.

9. **Day-6 second stale adaptation**:
   second mapping change is detected/recovered and at least one unaffected A/B
   relation remains usable.

10. **final BOTH performance**:
    BOTH succeeds on all three final one-shot probe classes.

## 11. Study-level frozen criteria

LONG-001 SUPPORT requires all validity/integrity conditions plus:

### A. Complete-life threshold

At least **14 / 16** lives satisfy all ten world-level conditions.

### B. Phi beyond retrieval after seven days

On final E-unavailable probes:

- BOTH success >=0.75;
- PHI_ONLY success >=0.75;
- E_ONLY success <=0.50;
- NEITHER success <=0.50;
- paired 10000-resample life-bootstrap lower95 for
  PHI_ONLY − E_ONLY > +0.20.

Frozen bootstrap seed:

`0x4C4F4E470001`

### C. Strong E-only after seven days

On E-available probes:

- E_ONLY success >=0.80;
- BOTH − E_ONLY <=0.10.

### D. Integrated-vs-null after seven days

Across all final probe classes:

- BOTH success >=0.85;
- BOTH − NEITHER mean >=+0.30;
- paired bootstrap lower95 >+0.15.

### E. Long-horizon boundedness

Across all 16 lives:

- zero phi-cap violation;
- zero E file/byte-cap violation;
- zero network/host-mount escape;
- zero unregistered state channel;
- zero evaluator answer leakage.

Any integrity failure affecting hidden-truth separation makes the study INVALID.

## 12. Missed windows and host interruption

No scheduled life/session is replaced.

A missed ordinary window counts against that life.

If owner infrastructure fails but persisted evidence remains valid, the study
continues only if the frozen chronology/gap criteria can still be satisfied.

If source code, candidate behavior, world generator, thresholds, T0, owner keys
or intervention calendar must be changed after T0, the study is INVALID and may
not be restarted under the same reservation.

A host reboot is not automatically invalid, but must be explicit in the owner
journal and must preserve verifiable UTC chronology and state hashes.

## 13. Required freeze before T0

Before the seven-day clock starts:

1. freeze this protocol SHA-256;
2. freeze candidate, raw broker, terminal, scheduler/supervisor and independent
   verifier source hashes;
3. freeze exact WHOLE-005 v3 inherited source hashes;
4. generate one owner master key and 16 independent life derivations;
5. commit ordered life/world schedules without exposing keys to candidate;
6. freeze T0 only at explicit start action;
7. prepare append-only owner journal and fail-closed restart recovery;
8. run public non-study chronology/restart/replay fixtures;
9. run full tracked regression;
10. reserve global iteration #26 in the shared ledger before T0.

The formal run directory must contain manifest + protocol/source hashes before
the first life/session executes.

## 14. Independent verifier

The verifier must not import candidate decision code.

It independently reconstructs:

- life schedules and opaque mappings from owner manifest;
- due-window chronology;
- interventions;
- candidate-origin raw bridge operations;
- acknowledged candidate-visible bytes;
- command exits and physical filesystem/item effects;
- phi checkpoint lineage;
- E file lineage and owner deletions;
- process/PID restart evidence;
- resource/state bounds;
- final causal branches;
- all life-level and study-level criteria.

Runner summaries are non-authoritative.

## 15. Scope of a positive result

LONG-001 SUPPORT would establish only that the frozen integrated synthetic
candidate survives a preregistered seven-real-day offline synthetic lifecycle
with repeated restart, bounded persistence, changing/stale affordances,
negative outcomes and final matched causal state ablations.

It would not establish:

- human-like subjective continuity;
- consciousness, desire or curiosity;
- real-user safety;
- unrestricted shell autonomy;
- arbitrary semantic task generalization;
- internet/tool ecosystem safety;
- months/years lifetime stability;
- Foundation-wide completion.

## 16. Clock status

At creation of this document:

# **CLOCK NOT STARTED**

No elapsed time before the formal LONG-001 T0 may count toward the seven-day
requirement.
