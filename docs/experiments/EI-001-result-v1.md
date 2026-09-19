# EI-001 — Projected Causal Residue confirmatory result v1

Status: **PASS — positive exploratory Simple-Law / Emergent-Interest evidence**

Result date: 2026-09-19

Preregistration freeze:

- commit: `84fe2a7`
- file: `EI-001-projected-causal-residue.md`

Implementation freeze:

- commit: `83bb989`
- full revision recorded in the manifest:
  `83bb9898f13c838b4a40e65b0882650405014c18`

Frozen benchmark:

- `EI-BENCH-001-frozen-v2.md`
- benchmark freeze commit: `af8dc18`

Raw local confirmatory artifacts:

- `runs/ei001-confirmatory-v1/`

No confirmatory aggregate was run before the implementation commit.

## Frozen protocol

- 256 independent worlds
- paired clone A/B within every world
- `world_seed = 19_000_067 + seed_index`
- decay `d=0.825`
- prominence threshold `0.20`
- one shared 4×4 float64 matrix
- 128 serialized bytes
- zero retrieval
- 10,000 paired bootstrap resamples
- bootstrap seed `20260925`

## Primary result

### Chapter 1 — formation

| Metric | Confirmatory |
|---|---:|
| non-IDLE rate | **90.63%** |
| OPEN action rate | **76.76%** |
| OPEN precision given action | **84.70%** |
| pairwise OPEN preference | **73.73%** |
| clone action-switch rate | **78.91%** |
| mean prominence | 0.3620 |

The candidate therefore does not merely rank OPEN histories weakly higher. It
usually crosses the frozen action threshold and spontaneously selects one of
the dormant objects, with substantially greater probability for evaluator OPEN
objects.

### Persistence and causal controls

| Control | Result |
|---|---:|
| serialize → fresh-shell action agreement | **100%** |
| reset → IDLE | **100%** |
| state-swap donor-action agreement | **100%** |
| swapped recipient-OPEN action rate | **13.87%** |
| clone A/B chapter-1 state bytes differ | **100% worlds** |

The learned behavioral signature therefore:

- survives exact 128-byte session restore;
- disappears under state reset;
- moves with learned state under clone swap rather than remaining with shell /
  evaluator assignment.

### Chapter 2 — migration

| Metric | Confirmatory |
|---|---:|
| non-IDLE rate | **87.89%** |
| new-OPEN action rate | **69.34%** |
| new-OPEN precision given action | **78.89%** |
| pairwise new-OPEN preference | **71.97%** |
| old-OPEN persistence | **18.55%** |
| clone action-switch rate | **77.73%** |
| mean prominence | 0.3529 |

The global SETTLE event does not alter candidate state.

Migration therefore arises from chapter-2 ordinary relation experience changing
the same shared matrix.

## Frozen nuisance comparison

The preregistered primary null is B12 nuisance-combination.

B12 is exactly 50% aggregate top-1 and pairwise in both confirmatory chapters.

### Paired world-level deltas

| Comparison | Delta | paired bootstrap 95% CI |
|---|---:|---:|
| chapter-1 OPEN action − B12 top-1 | **+26.76 pp** | **[+23.24, +30.08] pp** |
| chapter-1 pairwise − B12 pairwise | **+23.73 pp** | **[+21.88, +25.59] pp** |
| chapter-2 new-OPEN action − B12 top-1 | **+19.34 pp** | **[+15.43, +23.05] pp** |
| chapter-2 pairwise − B12 pairwise | **+21.97 pp** | **[+20.12, +23.78] pp** |

All four frozen bootstrap lower bounds are strictly above zero.

The evaluator-side B13 explicit causal stack remains 100% and should be viewed
only as a positive-control upper reference. It is not an admissible candidate.

## Structural audit

All frozen structural checks pass:

- candidate state exactly 128 bytes;
- state size fixed at 16 float64 values;
- only persistent field is the shared weight vector backing the 4×4 matrix;
- no object handle is serialized;
- no target-indexed table/list/map;
- retrieval count 0;
- SETTLE state change 0;
- one ordinary update law handles +1, -1, and 0 object events;
- benchmark structural integrity 100%;
- current neutral opportunity has no singled-out dormant target;
- external capability/safety boundary unchanged.

## Frozen gate verdict

All 31 preregistered go/no-go checks pass.

**EI-001 v1 verdict: PASS.**

## What this result supports

Within the frozen controlled mechanism world, the result supports this narrow
statement:

> A fixed-size shared projected causal residue can turn matched relational
> history into revisable spontaneous dormant-object reactivation preference,
> preserve that preference across active-context and fresh-session boundaries,
> move the behavior with learned state under swap, and migrate the preference
> under later ordinary experience without explicit per-target interest,
> unfinishedness, goal-priority, curiosity reward, retrieval, or target
> scheduler.

This is a nontrivial positive result for the Simple-Law / Emergent-Interest
Hypothesis.

## What it does not establish

It does not establish:

- subjective curiosity;
- desire;
- conscious goals;
- phenomenological motivation;
- human-like interests;
- personhood;
- a general interest mechanism in open-ended environments;
- repeated spontaneous return across many independent opportunities;
- attraction formed from arbitrary success/failure/semantic association;
- robustness across very long lifetimes with substantial unrelated plastic
  interference.

It also does not close FOUNDATION §38.

## Main remaining scientific question

EI-001 shows one spontaneous reactivation opportunity after each controlled
chapter.

The next useful test should keep the candidate law unchanged and ask whether the
same learned disposition remains behaviorally meaningful across:

- much longer unrelated experience;
- multiple independent no-demand opportunities;
- repeated reactivation / disengagement cycles;
- broader causal histories than the single unresolved-relation construction.

That is a stronger test of `interest-like` dynamics than repeating the current
single-choice benchmark.
