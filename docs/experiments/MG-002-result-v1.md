# MG-002 — Associative Retrieval Hardening Gate v1 result

Status: **PRIMARY CONFIRMATORY PASS; FOUNDATION §29 mechanism-track hardening gap closed**

Run date: 2026-09-18

## Provenance

- Frozen preregistration: `740bd80`
- Frozen implementation: `235c533`
- Confirmatory code revision recorded by manifest:
  `235c533bf792f50b04fcac3058b43b9bcea9cdb0`
- Generator: `mg002-associative-room-v1`
- Raw local run: `runs/mg002-confirmatory-v1/`
- Worlds: 128
- Lifetime events per world: 100,100
- Target step: 100
- Primary query step: 100,100
- Exact target delay: 100,000 steps
- Runtime: 20.135 s

## Conditions

### B0 — bounded recent context

Last 16 events only.

### B1 — long recent context

Last 4096 events only.

B1 sees the late alias bridge but not the step-100 target rule.

### B2 — vector top-8

One sparse-vector cosine retrieval over the persistent store.

Budget: at most 8 events.

### M1 — one-hop spreading activation

- Round 1: vector top-4.
- Activate non-query symbols from those events.
- Round 2: top-4 after adding a frozen association bonus.
- Common resolver sees at most 8 events total.

B2 and M1 use the same behavioral resolver.

## Primary construction

The target rule appears once at step 100 under an old opaque subject.

At step 99,000, a bridge links the current query subject to that old subject.

Ninety-six recent near-neighbor rules share the exact target program and suffix
but use different subjects. Under direct vector similarity they tie the old
target rule, and recency places all 96 ahead of it.

The old target rule therefore has frozen direct vector rank:

**98 / 98 relevant candidates in every world.**

## Primary results

| Condition | Target behavior | Target rule retrieved | Bridge retrieved |
|---|---:|---:|---:|
| B0 recent-16 | 49.2% | n/a | n/a |
| B1 recent-4096 | 49.2% | n/a | n/a |
| B2 vector top-8 | 49.2% | **0.0%** | **100%** |
| **M1 spreading 4+4** | **100%** | **100%** | **100%** |

Primary behavioral effects:

- M1 − B2: **+50.78pp**
- paired-bootstrap 95% CI: **[+42.19,+59.38]pp**
- M1 − B1: **+50.78pp**
- paired-bootstrap 95% CI: **[+42.19,+59.38]pp**

Target-retrieval effect:

- M1 − B2: **+100pp**
- paired-bootstrap 95% CI: **[+100,+100]pp**

## Why B2 fails

B2 is not failing to retrieve the late bridge.

It retrieves the bridge in 128/128 worlds.

The failure is that a single direct top-8 search cannot also surface the old
target rule because 96 newer rules have equal direct similarity and outrank it
by the frozen recency tie-break.

The common resolver therefore knows the current-to-old alias relation but lacks
the old causal rule itself.

## Why M1 succeeds

M1 Round 1 retrieves the same bridge.

The bridge introduces `old_subject` as a non-query activated symbol.

Round 2 then promotes the old target rule because it contains that activated
symbol, despite its direct vector rank of 98.

The resolver receives both bridge and target within the same total eight-event
budget and can therefore execute the old causal rule.

This is the preregistered mechanism distinction.

## Frozen checks

- [x] M1 primary success >= 0.80: **1.000**
- [x] M1 − B2 primary >= +0.15: **+0.508**
- [x] paired-bootstrap lower bound M1 − B2 > 0: **+0.422**
- [x] M1 − B1 primary >= +0.15: **+0.508**
- [x] paired-bootstrap lower bound M1 − B1 > 0: **+0.422**
- [x] M1 target retrieval >= 0.80: **1.000**
- [x] M1 − B2 target retrieval >= +0.50: **+1.000**
- [x] M1 stale-rule control >= 0.95: **1.000**
- [x] M1 stale regression relative to B2 <= 0.02: **0.000**
- [x] M1 unknown-query intrusion <= 0.05: **0.000**
- [x] M1 retrieval budget <= 8: **8**
- [x] B2 retrieval budget <= 8: **8**
- [x] target absent from B0/B1 active context in every world
- [x] target delay exactly 100,000 steps
- [x] no distractor duplicates target or bridge causal key
- [x] capability-boundary review

**MG-002 v1 frozen primary verdict: PASS.**

## Stale-rule control

A separate control subject has:

- an older rule at step 98,000;
- a newer opposite rule at step 99,500.

The shared resolver must choose the most recent exact rule.

Results:

- B2 stale-control success: **100%**
- M1 stale-control success: **100%**
- M1 regression relative to B2: **0pp**

So the spreading mechanism did not gain its primary result by blindly preferring
older associated memories.

## Unknown-intrusion control

The unknown query uses an unseen subject while retaining the target
program/suffix, making many unrelated memories vector-similar.

M1:

- memory intrusion rate: **0%**
- correct fallback behavior: **100%**

This is an intentionally narrow intrusion check. It does not establish a full
theory of spontaneous recall safety.

## Retrieval budget

Maximum persistent events exposed to the common resolver:

- B2: **8**
- M1: **8**

M1's advantage therefore does not come from a larger retrieved-event budget.

It comes from using the first four retrieved events to alter accessibility of
the second four.

## FOUNDATION §29 interpretation

MG-001 established:

- real 100k-step lifetime separation;
- bounded recent context failure;
- persistent episodic retrieval usefulness.

But MG-001's target was an effectively unique nearest neighbor and the
persistent B2 condition itself achieved 100%.

MG-002 adds the missing hardening:

- dense near-neighbor competition;
- a target direct rank far below top-k;
- equal retrieval budgets;
- a long-context baseline;
- a vector/top-k baseline that finds the bridge but misses the causal episode;
- a behaviorally useful associative retrieval advantage;
- stale-rule and intrusion controls.

Under the current controlled mechanism-track interpretation, the combined
MG-001 + MG-002 evidence supports closing the `FOUNDATION.md` §29 Memory Gate.

## Important limitations

MG-002 is deliberately constructed around a one-hop associative bridge.

The result does **not** establish:

- human-like autobiographical memory;
- general superiority over production vector databases;
- neural long-term memory;
- learned retrieval;
- arbitrary graph reasoning;
- optimal spreading activation;
- strength/accessibility/activation as a complete memory model;
- conflict resolution beyond the frozen most-recent exact-rule control.

The candidate is deterministic and purpose-built to isolate one failure mode of
direct top-k.

The supported claim is narrower:

> Under equal retrieval budget in this opaque 100k-step mechanism world,
> one-hop spreading activation can recover causally relevant old experience
> that direct sparse-vector top-k misses because the current cue reaches that
> experience only through a later bridge.

## Research decision

Memory and Plasticity now both have controlled mechanism-track closure evidence:

- Memory: MG-001 + MG-002;
- Plasticity: PG-001 through PG-006.

This clears the **mechanism-track gate order** for a Metamemory
preregistration.

Do not interpret this as permission to jump to autonomy, personality,
externalization, or workstation life. Gate 3 must be frozen and passed first.
