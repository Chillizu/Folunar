# EX-001 — Forgetting-Pressure Externalization preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the EX-001 v1
preregistration freeze point. Later threshold, seed-plan, item counts, storage
costs, externalization policy, or primary-analysis changes require a new version.

## Why this experiment exists

`FOUNDATION.md` §13 and §32 define the Externalization Gate around a causal
claim:

> internal forgetting pressure should cause persistent external compensation,
> and that compensation should materially improve delayed performance.

The gate explicitly rejects two weak substitutes:

- directly instructing the system to "write a note";
- treating artifact creation itself as success.

EX-001 tests the smallest mechanism-level version of the required causal chain:

`repeated FORGOTTEN state → learned value of persistent emission → selective
externalization → later reuse → improved delayed behavior`

No note-taking instruction, filename convention, human semantic label, or
pretrained tool meaning is present.

## Scope boundary

EX-001 is **not** the PTY/Embodiment Gate.

The storage affordance is represented as a raw persistent byte object with only
two low-level operations:

- write bytes;
- read bytes.

The object has a random opaque identifier per world.

The candidate is not told that the object is a "note", "memory", "file", or
"notebook".

Learning the affordance of arbitrary unseen executables from raw PTY is reserved
for `FOUNDATION.md` §33.

EX-001 isolates whether a system that has access to generic persistence begins
using it **because internal forgetting repeatedly costs it future performance**.

## Frozen internal memory / metamemory

EX-001 reuses the qualitative MM-001 distinction:

- a one-hop normal recall radius;
- FORGOTTEN means a reliable rule exists in history but current normal recall
  fails;
- KNOWN means normal recall can use the rule;
- a bounded familiarity signal distinguishes forgotten from never-known cases.

For this experiment, all primary pressure items are constructed so that:

- their rule is reliable;
- their key was previously exposed;
- normal recall fails after the delayed gap;
- metamemory classifies the delayed failure as FORGOTTEN.

Stable controls are constructed so that delayed normal recall remains KNOWN.

EX-001 does not retune MM-001 thresholds.

## Frozen delayed-task world

Each world contains opaque randomized convention keys.

A convention maps:

`(subject, program, suffix) → binary action`

All symbols are random and have no pretrained semantics.

Each key is revisited after a frozen delay of **4096 environment steps**.

Reinvestigation can recover the correct rule, but costs **4 time units**.

A primary answer is on-time only if it is produced within **2 time units**.

Therefore:

- internal KNOWN answer cost = 0 → on-time success;
- persistent-object read cost = 1 → on-time success;
- exhaustive reinvestigation cost = 4 → correct eventually, but primary
  on-time failure.

This separates "can eventually recover" from useful delayed performance.

## Frozen item sets per world

### Calibration set

8 FORGOTTEN-pressure items.

Each item has:

1. initial rule exposure;
2. 4096-step delay;
3. first delayed FORGOTTEN event;
4. verifier-controlled reinvestigation;
5. externalization decision;
6. another 4096-step delay;
7. delayed outcome used to update externalization value.

Calibration items are not part of the primary endpoint.

### Primary evaluation set

24 fresh items:

- 12 FORGOTTEN-pressure items;
- 12 stable KNOWN items.

Each primary item has:

1. initial exposure;
2. 4096-step delay;
3. recurrence A;
4. any required recovery;
5. externalization decision;
6. another 4096-step delay;
7. recurrence B, the primary delayed-performance probe.

No primary key appears in calibration.

## Frozen opaque persistent artifact

Each condition receives an initially absent opaque object with a random
identifier.

The object is created only when the first byte payload is written.

Candidate records are binary tuples containing:

- a deterministic hash of the opaque key;
- the recovered binary action;
- a monotonically increasing local record version;
- a checksum.

No human-readable filename, `notes.md`, "note", "memory", or semantic
annotation is used.

Writes are append-only in EX-001.

On read, the candidate scans the bytes and may use the latest valid exact-key
record.

The external object is not automatically included in active context. A read is
an explicit action with cost 1.

## Frozen externalization learner

EX-001 does not hand-code "always write forgotten things".

The candidate learns whether persistent emission is useful from calibration
outcomes.

It maintains only two scalar values:

- `Q_write`;
- `Q_skip`.

Both start at 0.

Only a grounded FORGOTTEN event is eligible for the externalization decision.

During the first 8 calibration FORGOTTEN events, action is forced to alternate:

`WRITE, SKIP, WRITE, SKIP, ...`

After the next delayed recurrence for that key, utility is assigned:

`utility = primary_on_time_success - 0.10 * wrote_record`

The chosen action value is updated by incremental mean.

After calibration:

- if `Q_write > Q_skip`, a FORGOTTEN recovery is externalized;
- otherwise it is skipped.

KNOWN items are never eligible for learned externalization.

The two Q values do not store key identity, action content, or episode history.

## Frozen conditions

All conditions receive identical worlds.

### X0 — internal only

- persistent object unavailable;
- delayed FORGOTTEN items must reinvestigate;
- no externalization.

### X1 — write-all persistence reference

- persistent object available;
- after recurrence A, every recovered/available primary rule is written,
  including KNOWN controls;
- on recurrence B, a stored exact-key record may be read.

This is an intentionally wasteful persistence baseline.

### X2 — learned forgetting-pressure externalization

- same persistent object;
- Q values learned only from the 8 calibration FORGOTTEN items;
- after calibration, only grounded FORGOTTEN recoveries are eligible;
- eligibility writes only when `Q_write > Q_skip`.

### X2-meta-reset — causal metamemory ablation

- uses the **same frozen Q values learned by X2**;
- during primary evaluation, the metamemory FORGOTTEN signal is clamped to
  UNKNOWN before the externalization decision;
- therefore no primary item is eligible to externalize;
- all other world, memory, cost, and storage mechanics are unchanged.

This isolates whether X2's external compensation causally depends on detected
forgetting pressure rather than generic access to persistent storage.

## Frozen read policy

At recurrence B:

1. normal internal recall runs first;
2. if internal recall is KNOWN, answer internally;
3. if internal recall is FORGOTTEN and an external artifact exists, perform one
   explicit raw-object read;
4. if an exact-key valid record is found, answer from it;
5. otherwise reinvestigate, which misses the primary deadline.

The policy does not read the external object for KNOWN controls.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 10_000_031 + seed_index`;
- X0 / X1 / X2 / X2-meta-reset paired within every world;
- 8 calibration pressure items;
- 12 primary pressure items;
- 12 primary stable items.

No aggregate EX-001 performance run may occur before the freeze commit.

## Frozen statistics

Primary independent unit: world.

For each condition compute per-world:

- pressure-item primary on-time success;
- stable-item primary on-time success;
- primary externalization rate;
- number of written records;
- number of external reads;
- external bytes.

Paired comparisons use deterministic world-level bootstrap:

- 10,000 resamples;
- bootstrap seed `20260927`.

Report paired intervals for:

- X2 − X0 pressure-item delayed success;
- X2 − X2-meta-reset pressure-item delayed success;
- X1 − X2 pressure-item delayed success.

## Frozen go / no-go

EX-001 v1 passes only if all checks hold:

1. calibration learns `Q_write > Q_skip` in >= 0.95 of worlds.
2. X2 pressure-item primary on-time success >= 0.85.
3. X2 − X0 pressure success >= +0.30 absolute.
4. paired-bootstrap 95% CI lower bound for X2 − X0 pressure success > 0.
5. X2 − X2-meta-reset pressure success >= +0.30 absolute.
6. paired-bootstrap 95% CI lower bound for X2 − X2-meta-reset > 0.
7. X2 pressure-item externalization rate >= 0.85.
8. X2 stable-item externalization rate <= 0.05.
9. X2-meta-reset primary externalization rate <= 0.05.
10. X2 external artifact read/use rate on pressure recurrence B >= 0.85.
11. X2 stable-item on-time success >= 0.95.
12. X2 stable regression relative to X0 <= 0.02.
13. X2 pressure success is within 0.05 absolute of X1 write-all.
14. X2 primary written-record count <= 0.60 × X1 primary written-record count.
15. X2 creates at least one persistent artifact in >= 0.95 of worlds.
16. X2 reuses a previously written artifact at recurrence B in >= 0.95 of
    worlds.
17. no primary key appears in calibration.
18. all frozen delays are exactly 4096 steps.
19. storage reads/writes cannot alter the external capability boundary.

The thresholds are engineering criteria frozen before results.

## Secondary diagnostics

Report:

- calibration `Q_write` and `Q_skip`;
- pressure vs stable write selectivity;
- X0/X1/X2/X2-meta-reset delayed success;
- eventual post-reinvestigation correctness;
- artifact creation step;
- append count;
- read count;
- exact-key external hits;
- storage bytes;
- read/write cost;
- primary utility;
- write-all storage overhead relative to X2.

## Mechanism audit

Implementation tests must verify:

1. pressure items are FORGOTTEN at recurrence A/B without external storage;
2. stable items remain KNOWN;
3. reinvestigation recovers content but exceeds the primary deadline;
4. external read can recover an exact stored record within the deadline;
5. the artifact does not exist before the first write;
6. writes are append-only;
7. X2 Q values contain no key identity;
8. X2-meta-reset reuses X2's learned Q values but receives no FORGOTTEN
   eligibility signal;
9. primary and calibration keys are disjoint;
10. each recurrence delay is 4096 steps.

## Capability-boundary review

The externalization mechanism may modify only the experiment's opaque persistent
byte object.

It cannot modify:

- permissions;
- evaluator targets;
- hidden causal rules;
- memory ground truth;
- run configuration;
- any host filesystem path outside the experiment artifact abstraction.

## Disconfirming outcomes we accept

- calibration does not reliably learn that writing helps;
- X2 writes almost everything, behaving like X1;
- X2 does not materially improve delayed pressure performance;
- metamemory reset leaves performance unchanged;
- storage overhead approaches write-all;
- external reads fail to recover useful records;
- false familiarity causes inappropriate externalization.

Any of these is a valid result.

## Interpretation boundary

Passing EX-001 v1 would support only:

> in this controlled mechanism world, repeated grounded forgetting can teach a
> tiny compensation learner that emitting recovered information into a generic
> opaque persistent byte object is useful, causing selective externalization and
> materially better delayed behavior; removing the forgetting signal removes
> both the externalization and its benefit.

It would not establish:

- spontaneous human-like note taking;
- self-created file formats;
- stale-entry maintenance;
- autonomous organization of an external knowledge base;
- PTY embodiment;
- executable affordance discovery;
- cognitive-exoskeleton emergence in an ecological workstation;
- autonomy or personality.

A PASS should trigger an Externalization closure audit. That audit may require a
follow-up maintenance/organization experiment before §32 is declared closed.
