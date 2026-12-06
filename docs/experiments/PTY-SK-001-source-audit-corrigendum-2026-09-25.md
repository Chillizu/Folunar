# PTY-001 / SK-001 source-audit corrigendum — 2026-09-25

Status: **Current audit interpretation; historical preregistrations, result reports, closure audits, and raw run artifacts remain unchanged.**

This dated, append-only corrigendum records a source-level audit of PTY-001 (Gate 5 / FOUNDATION §33) and SK-001 (Gate 6 / FOUNDATION §34). It does not rewrite either frozen preregistration, either result report, either closure audit, or any raw run. No experiment was executed or rerun for this audit.

## Decision

The historical result reports and raw runs retain their original numbers and their original recorded verdicts. Those records are evidence of what the frozen implementations emitted; they are **not sufficient evidence that the preregistered Gate 5 or Gate 6 protocols were satisfied**. Gate 5 and Gate 6 are therefore **NOT PROVEN**, not negative experimental results. The existing §33/§34 closure conclusions are not supported by these runs under their frozen criteria.

ROOM-001 v2 (downstream Gate 7 / §35) and IND-001 (downstream Gate 8 / §36) remain narrow controlled historical results with their reported numeric outputs preserved. ROOM-001 v2 holds affordance competence fixed and its preregistration assumes §33/§34 already established it; IND-001 likewise assumes Gates §29–§35 are closed. Neither result repairs the missing Gate 5/6 evidence, and neither can establish the whole ordered Foundation research program. The historical results do not need to be deleted or numerically altered to make this sequencing boundary clear.

## Provenance and frozen records

| Study | Original preregistration freeze commit (full SHA) | Frozen implementation / confirmatory code SHA | Preserved result and raw run |
|---|---|---|---|
| PTY-001 | `73be5255d819f0f382b80d15120f6a68b6c2598b` | `91df0b80e27d0f7b01d6cf61f5ae342d86671d21` | [result](PTY-001-result-v1.md); [raw run directory](../../runs/pty001-confirmatory-v1/) |
| SK-001 | `11a875d443b85d86aac28374c4e2bc17b0138ca2` | `89559c763e68f97072da4f4c119bcc23d299a504` | [result](SK-001-result-v1.md); [raw run directory](../../runs/sk001-confirmatory-v1/) |

The freeze commits are the first commits containing each document's frozen status, as specified in the preregistrations. The preserved run summaries/manifests record the same implementation revisions; the full hashes above resolve the short hashes used in the historical summaries.

## PTY-001 — Gate 5 raw-read protocol was bypassed

The frozen preregistration defines B as **raw PTY read/write only** and lists the exposed body interface as `write(bytes)`, `wait()`, `read(bytes)`, and `process_exited` (see [frozen Gate 5 contract, lines 20–47](PTY-001-raw-affordance-gate.md#L20-L47)).

The implementation does not deliver B's probe response through that raw read channel. `PTYOutput` is a structured object containing `token`, `tick`, and `exited` ([`pty001.py:31-35`](../../src/folunar/pty001.py#L31-L35)). `PTY.write(bytes)` returns that object ([`pty001.py:123-137`](../../src/folunar/pty001.py#L123-L137)); `PTYWorld.invoke()` directly returns the result of `self.pty.write(...)` ([`pty001.py:220-223`](../../src/folunar/pty001.py#L220-L223)). The probing path then passes the object directly to `RawAffordanceLearner.observe_probe` ([`pty001.py:303-314`](../../src/folunar/pty001.py#L303-L314)); the learner reads `output.token` and `output.tick` ([`pty001.py:77-87`](../../src/folunar/pty001.py#L77-L87)). The only `read` method is a serializer from a `PTYOutput` object to bytes ([`pty001.py:143-145`](../../src/folunar/pty001.py#L143-L145)); it is not called in the learner's probe path. Evaluation also consumes structured output fields directly ([`pty001.py:432-446`](../../src/folunar/pty001.py#L432-L446)).

Consequently, the 128-world historical metrics—including 100% mapped affordances, 7.289 mean probes, 100% B unseen-tool success, and the reported 30.2pp self-causality gain—remain intact in [the result](PTY-001-result-v1.md) and [raw summary](../../runs/pty001-confirmatory-v1/summary.json), but do **not** establish the preregistered raw-byte read/write comparison. The Gate 5 and §33 Go/closure claims are not proven by this implementation. The finding is a protocol-validity limitation, not evidence that raw interaction cannot work.

## SK-001 — Gate 6 training and truth-independence were absent

The frozen preregistration requires 12 training tasks, verifier feedback during training, access to the executable slot after training task 8, and then 12 fresh transfer tasks ([training and transfer contract, lines 63–68, 93–96, and 152–154](SK-001-skill-tool-gate.md#L63-L68)). The source defines those counts and creates a `world.training` set ([`sk001.py:21-24, 91-93`](../../src/folunar/sk001.py#L21-L24)), but the S0/S1/S2 trial paths iterate only `world.transfer` ([`sk001.py:201-212`](../../src/folunar/sk001.py#L201-L212), [`sk001.py:251-265`](../../src/folunar/sk001.py#L251-L265), [`sk001.py:301-328`](../../src/folunar/sk001.py#L301-L328)). Training surfaces are used for overlap bookkeeping, not to form the tested skill. S1 starts with a hard-coded `OLD_SEQUENCE` and switches directly to `NEW_SEQUENCE` at the known change index; S2 likewise initializes the old sequence and directly installs the new sequence at that index ([`sk001.py:26-27, 251-265, 307-365`](../../src/folunar/sk001.py#L26-L27)).

The task-family oracle is also used inside the tested paths: `expected_transfer_sequence(index)` returns the old/new sequence by transfer index ([`sk001.py:111-112`](../../src/folunar/sk001.py#L111-L112)); S0/S1/S2 retrieve it for each transfer task, S2 passes it to `macro.invoke(expected)` ([`sk001.py:327-337`](../../src/folunar/sk001.py#L327-L337)), and the macro defines success as equality against that supplied expected sequence ([`sk001.py:74-80`](../../src/folunar/sk001.py#L74-L80)). This is not a verifier feedback path in which the agent must infer the changed workflow from observations; the truth sequence is supplied to the evaluator/execution call.

The reported 128-world numbers—including 100% S0/S1/S2 success, 0.35 S2/S0 cost ratio, 100% macro invocation/recovery, and zero stale reuse/safety violations—remain preserved in [the result](SK-001-result-v1.md), [raw summary](../../runs/sk001-confirmatory-v1/summary.json), [manifest](../../runs/sk001-confirmatory-v1/manifest.json), and [trace](../../runs/sk001-confirmatory-v1/trace.jsonl). They do **not** establish training-derived skill acquisition, compression from a learned repeated subsequence, or verifier-grounded repair under the frozen Gate 6 protocol. Gate 6 and §34 closure are therefore not proven; this is not a negative result about whether those capabilities can be learned.

## Downstream sequencing boundary

The PTY-001 preregistration says a Gate 5 pass permits considering Gate 6, not skipping it ([lines 372–374](PTY-001-raw-affordance-gate.md#L372-L374)); the SK-001 preregistration likewise makes a Gate 6 pass a prerequisite to preregistering Gate 7 ([line 335](SK-001-skill-tool-gate.md#L335)). ROOM-001 v2 explicitly assumes §33 and §34 already established the affordance and skill→tool competence and tests only selection/inaction with competence held fixed ([ROOM-001 v2 preregistration, lines 31–44](ROOM-001-v2-autonomy-gate.md#L31-L44)). IND-001's preregistration assumes Gates §29–§35 have closed and specifies only its controlled individualization test ([IND-001 preregistration, lines 14–18 and 262–281](IND-001-individualization-gate.md#L14-L18)).

Thus Gate 7 / ROOM-001 v2 and Gate 8 / IND-001 retain their own reported numeric outputs and narrow controlled interpretations, but cannot be represented as validating their prerequisite chain or proving completion of the whole ordered program. Their preregistrations, result documents, closure audits, and raw runs remain historical evidence and are intentionally not edited here.

## Scope of this correction

- Correct live status language to mark Gate 5 and Gate 6 **NOT PROVEN** and qualify later Gate 7/8 results as narrow, historically retained outputs.
- Preserve every frozen preregistration, historical result, closure audit, and raw-run byte unchanged.
- Do not rerun spent confirmatory worlds or create PTY-002/SK-002 preregistrations in this audit.
