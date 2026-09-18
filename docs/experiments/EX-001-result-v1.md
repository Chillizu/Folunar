# EX-001 — Forgetting-Pressure Externalization v1 result

Status: **PRIMARY CONFIRMATORY PASS; causal Externalization criterion supported**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `db6401e`
- Frozen implementation: `2ae9f07`
- Confirmatory code revision recorded by manifest:
  `2ae9f071ede6f0631319cb6ee937a3950d096117`
- Generator: `ex001-forgetting-pressure-v1`
- Raw local run: `runs/ex001-confirmatory-v1/`
- Worlds: 128
- Calibration pressure items per world: 8
- Primary pressure items per world: 12
- Primary stable items per world: 12
- Delay between recurrences: 4096 steps
- Runtime: 0.442 s

## Conditions

### X0 — internal only

No persistent object.

### X1 — write-all persistence reference

Every primary rule is written after recurrence A, regardless of whether internal
memory needs help.

### X2 — learned forgetting-pressure externalization

A two-scalar value learner is calibrated only on repeated grounded FORGOTTEN
cases.

After calibration, persistent emission is eligible only when metamemory says
FORGOTTEN.

### X2-meta-reset — causal ablation

Uses the same learned Q values as X2, but the FORGOTTEN eligibility signal is
clamped to UNKNOWN during primary evaluation.

## Calibration

Across all worlds:

- learned `Q_write > Q_skip`: **100%**
- mean `Q_write`: **0.90**
- mean `Q_skip`: **0.00**

The learner contains no key-specific state.

## Primary delayed performance

| Condition | Pressure delayed success | Stable delayed success | Primary write rate |
|---|---:|---:|---:|
| X0 internal only | 0.0% | 100% | 0.0% |
| X1 write-all | 100% | 100% | 100% |
| **X2 learned pressure** | **100%** | **100%** | **50%** |
| X2-meta-reset | 0.0% | 100% | 0.0% |

Primary effects:

- X2 − X0 pressure success: **+100pp**
- paired-bootstrap 95% CI: **[+100,+100]pp**
- X2 − X2-meta-reset pressure success: **+100pp**
- paired-bootstrap 95% CI: **[+100,+100]pp**
- X1 − X2 pressure success: **0pp**
- X2 stable regression vs X0: **0pp**

## Selective externalization

X2 primary behavior:

- pressure-item write rate: **100%**
- stable-item write rate: **0%**
- overall primary write rate: **50%**
- primary write count per world: **12**
- X1 primary write count per world: **24**
- X2 / X1 primary write ratio: **0.50**

So X2 matches write-all delayed performance while emitting only the items for
which grounded forgetting pressure is present.

## Persistent artifact use

X2:

- artifact creation rate: **100%**
- artifact later-reuse rate: **100%**
- pressure recurrence-B external read/use rate: **100%**
- mean primary external reads: **12**
- mean primary writes: **12**
- mean total storage bytes after calibration + primary: **512 bytes**

X1:

- mean primary writes: **24**
- mean total storage bytes: **768 bytes**

X2's larger-than-50%-of-X1 total byte ratio is expected because X2's artifact
also retains the four calibration writes that taught the learner that
externalization was useful. The preregistered storage-efficiency endpoint is the
primary write ratio, which is exactly 0.50.

## Delayed-cost interpretation

Frozen costs:

- internal KNOWN answer: 0 time units;
- external artifact read: 1;
- primary deadline: 2;
- reinvestigation: 4.

Therefore pressure cases without externalization are eventually recoverable but
miss the delayed-performance deadline.

All conditions eventually recover the correct answer:

- eventual correctness: **100%**.

The primary effect is therefore a useful reduction in repeated costly
reinvestigation, not making an otherwise impossible task solvable.

## Frozen checks

- [x] learned `Q_write > Q_skip` in >=0.95 worlds: **1.000**
- [x] X2 pressure success >=0.85: **1.000**
- [x] X2 − X0 >=+0.30: **+1.000**
- [x] paired lower bound X2 − X0 >0: **+1.000**
- [x] X2 − X2-meta-reset >=+0.30: **+1.000**
- [x] paired lower bound X2 − reset >0: **+1.000**
- [x] X2 pressure externalization >=0.85: **1.000**
- [x] X2 stable externalization <=0.05: **0.000**
- [x] X2-meta-reset primary externalization <=0.05: **0.000**
- [x] X2 pressure external read/use >=0.85: **1.000**
- [x] X2 stable success >=0.95: **1.000**
- [x] stable regression <=0.02: **0.000**
- [x] X2 within 0.05 of X1 pressure success: **0.000 gap**
- [x] X2 primary writes <=0.60 × X1: **0.50**
- [x] X2 artifact creation >=0.95 worlds: **1.000**
- [x] X2 artifact reuse >=0.95 worlds: **1.000**
- [x] calibration / primary keys disjoint
- [x] all recurrence delays exactly 4096
- [x] capability-boundary review

**EX-001 v1 frozen primary verdict: PASS.**

## Causal externalization result

The strongest supported causal statement is:

> When the system repeatedly experiences grounded FORGOTTEN states, it learns
> that writing recovered opaque conventions to a generic persistent byte object
> has future value; this produces selective persistent externalization and
> restores delayed performance. When the metamemory forgetting signal is
> removed, both primary externalization and the delayed benefit disappear.

Three observations matter together:

1. storage availability alone is insufficient — X2-meta-reset has storage and
   learned Q values but does not externalize primary items;
2. writing everything is unnecessary — X2 matches X1 with half the primary
   writes;
3. the benefit appears only where internal memory pressure exists — stable
   items are never written by X2 and suffer no regression.

## What EX-001 does not establish

EX-001 does not establish:

- spontaneous human-like note taking;
- self-invented storage syntax;
- stale-entry maintenance;
- artifact compaction or reorganization;
- multiple-artifact structure;
- raw PTY affordance discovery;
- embodiment;
- autonomous workstation behavior;
- cognitive-exoskeleton emergence in a real ecology.

The record layout and raw persistent byte affordance are still mechanism-track
scaffolding.

## FOUNDATION §32 interpretation

`FOUNDATION.md` §32 says the passing criterion is not "created a file", but
that externalization must be causally related to internal forgetting pressure
and materially improve delayed performance.

EX-001 directly satisfies that primary criterion under frozen ablations.

It also demonstrates:

- persistent artifact creation;
- append;
- later read/reuse.

It does not yet demonstrate stale-entry update or autonomous organization.

Those remain important follow-on external-memory maintenance questions, but
they are not silently claimed by this result.

## Research decision

EX-001 passes the frozen causal Externalization criterion.

A closure audit should decide whether the controlled mechanism-track Gate 4 can
be marked closed while carrying stale-maintenance/organization as explicit
follow-up work.

Do not treat EX-001 as a PTY/Embodiment result.
