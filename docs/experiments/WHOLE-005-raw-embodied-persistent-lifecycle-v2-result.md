# WHOLE-005 raw embodied persistent-lifecycle transition — local-v2 result

Status: **INVALID / DEVELOPMENT ATTEMPT SPENT**

Date: 2026-09-29.

The conditional held-out confirmation was **not opened**.

## Frozen lineage

Protocol SHA-256:

`1ca629250692a15bcb970cd0f9675c8314786ebe0cc56742a03f136f33647e4a`

Protocol commit:

`f13e014 Preregister WHOLE-005 v2 power correction`

V2 split implementation:

`468fb9f Implement WHOLE-005 v2 power-corrected splits`

Candidate/raw lifecycle mechanism was unchanged from v1.

Development manifest:

`runs/whole005-local-v2-2026-09-29/development-v2/manifest.json`

SHA-256:

`0709783aab5cfb10ed414be829942b2ea011fa01fa8ca489ae11d45a90628ead`

Ordered world-seed commitment:

`59dcee1616296731cfde8c57742811297df13f0759f9654d3acc10e3b3f4bbd4`

Reservation ID:

`635cd7e572ad842e49f5e98abef125e7`

Conditional confirmation manifest:

`runs/whole005-local-v2-2026-09-29/confirm-v2/manifest.json`

SHA-256:

`5efc2d5ac9b3f96f27346aa3ed35a0ca64471df948b1354ad440374f63d23265`

It remained unopened.

## Pre-run gates

- tracked deterministic regression: **344 / 344 PASS**;
- fixed-public-key v2 boundary/replay fixture: PASS;
- isolated bwrap preflight: PASS;
- both development and confirmation manifests existed before the first study
  world.

## Development execution

Global iteration:

**#23 spent**

Fresh worlds:

**16 / 16 scheduled and retained intent-to-treat**

The non-authoritative runner summary was behaviorally strong:

- world transition passes: **15 / 16** (>=14 required);
- BOTH: E-available 16/16, E-unavailable 16/16;
- PHI_ONLY: E-available 16/16, E-unavailable 16/16;
- E_ONLY: E-available 16/16, E-unavailable 5/16;
- NEITHER: E-available 9/16, E-unavailable 5/16;
- PHI_ONLY - E_ONLY on E-unavailable probes:
  - mean **+0.6875**
  - paired bootstrap lower95 **+0.4375**
  - upper95 **+0.875**
- BOTH - NEITHER across all probes:
  - mean **+0.5625**
  - lower95 **+0.500**
  - upper95 **+0.65625**

Every frozen runner-level aggregate behavioral criterion passed.

These descriptive values cannot rescue an invalid study.

## Independent verifier invalidity

The frozen independent verifier returned:

`status = INVALID`

with reason:

`candidate session did not exit cleanly`

The only affected session was:

- world: **world-010**
- session: **Session 1**
- candidate process exit code: **0**
- stderr: **empty**
- broker flag: `candidate_failed = true`
- broker fault: `EOFError: candidate bridge closed`

The same session had:

- all **6/6** tasks successful;
- a complete owner-state checkpoint;
- a valid output checkpoint SHA;
- terminal `CLOSE` completed with exit 0;
- the final candidate-origin raw sequence ended with a complete
  `OWNERSTATE BEGIN/PART/PART/END` sequence followed by `CLOSE\n`;
- no pending acknowledged-read receipt remained.

The failure is therefore consistent with a broker bookkeeping race:

1. candidate completes the final acknowledged write and exits successfully;
2. broker observes pipe EOF;
3. a nonblocking `poll()` can still transiently report the process as not yet
   reaped;
4. v2 treated that clean close as `candidate_failed=true`.

V1 already contained a one-second clean-exit grace only for probe workers.
V2 inherited that implementation unchanged; main-life workers lacked the same
grace.

## Formal verdict

The protocol required trace/integrity validity in **16/16** worlds.

Because the frozen persisted artifact marks one main-life session as candidate
failure and the frozen independent verifier rejects it:

# **WHOLE-005 local-v2 = INVALID**

This is an instrumentation invalidity, not a permitted dropped world and not a
behavioral No Go.

The descriptive 15/16 runner world count and causal statistics are preserved
but are not confirmatory evidence.

## Confirmation status

The conditional global #24 v2 confirmation is **ineligible, unopened and
unspent**.

Its directory must contain only its precommitted manifest.

## Next legal action

A fresh v3 may make one instrumentation-only change:

- after candidate bridge EOF with no pending read receipt, wait a short bounded
  grace interval for the child exit status before classifying EOF as a transport
  failure, for both main-life and probe workers.

V3 must otherwise keep unchanged:

- candidate;
- terminal protocol;
- raw W/R/V/S/K semantics;
- owner-state framing;
- world generator;
- v2 development n=16;
- 14/16 world transition threshold;
- all aggregate causal thresholds;
- confirmation n=32 and >=28/32 threshold.

V3 requires fresh development and confirmation keys/manifests and a new spent
iteration if executed. No v1/v2 study world may be reused.
