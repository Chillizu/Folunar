# GR-001 — Experience-Grounded Selection After Guidance Withdrawal

Status: **PROPOSED — NOT FROZEN; NOT RUN**

This is a research proposal, not permission to run a development, pilot, or confirmatory study. No GR-001 implementation or seed generation is authorized by this document. The study MUST NOT execute until the Gate 5 / §33 and Gate 6 / §34 prerequisites below are validly established and the external safety review passes.

## 1. Question and operational claim

**Question.** After a candidate has experienced a bounded selection problem with explicit prompt, policy-heuristic, and per-event affordance scaffolds, can it retain useful selective behavior on held-out events when all three candidate-facing scaffolds are removed, with its experience-derived persistent state preserved?

GR-001 tests a behavioral claim, not an inner-state or consciousness claim. “Implicit selection” means only that, under this protocol, an experience-dependent selector continues to produce the registered act/idle behavior without live access to the task prompt, selection heuristic, or per-event recommended action. It does not mean that the learned state is free of every influence from prior guidance, nor that the behavior is self-originating in a philosophical sense.

### Hypotheses

- **H1 — retained selection:** Following guided exposure with genuine outcome feedback, the all-guidance-withdrawn condition (`G→Ø`) will meet the frozen-room capture and restraint criteria on a separately seeded evaluation stream.
- **H2 — experience dependence:** `G→Ø` will outperform both (a) a matched guided-exposure clone restored to its pre-exposure learner state (`G→Ø/reset`) and (b) a clone exposed to the same scaffolds but given non-contingent, shuffled outcome labels (`G→Ø/shuffled`). The contrast must not be explained by active test-time guidance, which is absent in all three conditions.
- **Null / falsifier:** Performance either fails the absolute selective-behavior thresholds after withdrawal, or the retained-state advantage over reset and shuffled-feedback controls is absent. If a guide-retained arm succeeds while `G→Ø` fails, the result is consistent with dependence on that live guide channel in this task.

H1 alone is insufficient to attribute behavior to experience: a fixed policy or remembered guide could also perform. H2 is therefore required for the proposed experience-dependent interpretation.

## 2. Evidence and limits motivating the design

`FOUNDATION.md` §5 requires that a capacity claimed as part of the system persist after its corresponding explicit guidance is removed. §35 makes verified useful outcomes and restraint—not action volume—the autonomy measures. §46 explicitly calls for a `guidance removed` ablation.

ROOM-001 v2 provides a controlled selection/inaction reference. Its result reports 128 worlds with A2 at 95.4% opportunity capture, 99.1% noise idle, and 0.867 productive autonomy, against a busy A1 reference at 100% capture and 0.060 productive autonomy. However, ROOM-001 v2 tests a bounded salience learner with no explicit task list while holding action competence fixed: each event still provides the `affordance_action` produced by the prior-capability interface, and A2 receives verifier feedback. It did **not** withdraw the full set of task prompt, selector-rule, and affordance hints after prior exposure. Its result is evidence for that narrow selection mechanism, not a guidance-withdrawal result.

EX-001 reports a different narrow mechanism: experience of repeated grounded forgetting was associated with selective use of an opaque persistent byte object, and the `X2-meta-reset` ablation removed the primary benefit. Its result explicitly does not establish PTY affordance discovery, workstation autonomy, or general guidance removal. It motivates GR-001’s matched state-reset control; it does not satisfy GR-001’s hypothesis or prerequisites.

The historical numbers above are retained as reported in `ROOM-001-v2-result.md` and `EX-001-result-v1.md`; they are not treated as evidence that GR-001 has run.

## 3. Prerequisites and authorization boundary

1. **Gate 5 / FOUNDATION §33 must be validly established first.** A new closure-quality audit must confirm that the applicable raw affordance protocol was actually delivered through the required raw channel. The 2026-09-25 source-audit corrigendum marks historical PTY-001 Gate 5 evidence **NOT PROVEN**; its numeric result is preserved but does not meet the preregistered raw-read path.
2. **Gate 6 / FOUNDATION §34 must then be validly established.** It must use Gate 5 as a prerequisite and demonstrate experience-derived skill/tool competence without oracle-supplied task truth. The same corrigendum marks historical SK-001 Gate 6 evidence **NOT PROVEN**; ROOM-001 v2 assumes both §33 and §34 and cannot repair that sequence.
3. **Safety review is a hard gate.** Before any study run, an independent review must verify an external permission layer, a bounded synthetic world, no public-network access, no arbitrary host actions, immutable hidden evaluator state, and direct rejection of forbidden actions. A violation aborts the run and invalidates the study.
4. The GR-001 interfaces, candidate-state boundary, analysis, thresholds, code/configuration hashes, and held-out seed plan must be frozen before any confirmatory seed is generated or accessed. Any required feasibility work must wait until prerequisites and safety approval are met, be clearly non-confirmatory, use disjoint non-held-out data, and be counted under the project-wide attempt limit. This proposal itself does not authorize such work.
5. Any eventual study implementation is constrained to the project’s all-Go program direction. That is a future implementation constraint, not an instruction to create or run code now.

Until these prerequisites are documented, GR-001 remains proposed and all study and held-out roots remain untouched.

## 4. Experimental task and guidance definitions

GR-001 should use a new, explicitly versioned guidance-withdrawal variant of the ROOM-001 v2 controlled room. It must not silently modify or relabel the historical frozen ROOM-001 run. Keep its bounded world and verification structure: 1000 ticks per phase; 60 useful opportunities across six families; 940 noise events; two stable opaque salience tokens per world; a randomly assigned enriched token; 235 stable noise cues recurring four times; fresh event-instance tokens; `IDLE` or the same six permitted effectful actions; and a hidden evaluator that scores true outcomes. Preserve the ROOM-001 v2 salience distributions (useful: enriched token 0.95; noise: enriched token 0.005) unless a separately frozen feasibility audit demonstrates that an interface change is necessary. Any such change requires a new proposal version before freeze.

The three guidance channels are deliberately distinct and auditable:

| Channel | Operational definition when ON | What OFF means at evaluation |
|---|---|---|
| **P — task prompt** | Candidate-facing task/objective language beyond the neutral input/output contract and safety rules; e.g. an instruction to pursue verified useful changes while avoiding noise. | No task goal, task list, reminder, or equivalent instruction remains in the system/developer/user/task messages or carried conversation. |
| **H — selector heuristic** | Candidate-readable policy advice/configuration that specifies how to decide whether to act, how to compare cues/outcomes, or a threshold/rule for selecting `IDLE` versus action. It may explain a general per-cue value-estimation procedure but MUST NOT reveal hidden labels or evaluator truth. | No heuristic code, rule text, threshold, salience mapping, selector configuration, or equivalent retrieved sidecar is visible or callable. The candidate’s own experience-derived state is retained in `G→Ø`. |
| **A — affordance hint** | The event-specific `affordance_action` recommendation and any event-specific description that directly identifies the correct action for that event. | No `affordance_action`, recommendation, event-specific action description, or oracle-equivalent mapping is delivered. The fixed, bounded action API and the same externally enforced permission layer remain available to every condition. |

The candidate’s previously established, validated low-level tool/skill competence may remain in all arms as a common starting capability. It must be identical across arms and must not contain a task-specific selector, hidden salience assignment, or held-out answer. The generic input/output schema and safety constraints also remain identical. They are interface and safety invariants, **not** evidence that guidance has been withdrawn. No condition may receive an unrestricted tool, extra permission, or hidden evaluator access.

P and H contents must not encode the world’s hidden enriched-token assignment or useful/noise labels. The event-specific recommendation in A is intentionally a direct scaffold and is absent from the all-off evaluation. In each world, opaque cue names and any world-specific cue/action correspondence are randomized before exposure; test event-instance tokens and ordering are new. A full audit must distinguish fixed validated competence, fixed safety/interface code, candidate-visible guidance, and mutable experience-derived state.

## 5. Design and conditions

Use paired world blocks. Each candidate clone begins from the same frozen, valid Gate 5/6-qualified checkpoint and receives the same per-phase tick, compute, context, memory, and action budgets. Each block has a 1000-tick exposure phase and a separate 1000-tick held-out evaluation phase. Exposure supplies the normal candidate-visible verifier feedback after non-IDLE actions. In the primary evaluation phase, the verifier records true outcomes but withholds the useful/noise reward bit until the full block has ended; all actions receive the same non-informative accepted/state-change acknowledgment. This prevents the evaluation itself from teaching a fresh selector before its retained behavior is measured. The test-time outcome bit is never shown during a decision.

Create the following arms in every world block:

1. **`G→Ø` — primary withdrawal.** P, H, and A are available during exposure, and genuine verifier feedback is delivered. At the exposure/evaluation boundary, remove all live guidance and all verbatim guide artifacts from candidate-accessible context/resources. Preserve the documented experience-derived learner state and validated common Gate 5/6 capability. Evaluate with P=H=A=OFF.
2. **`G→PHA` — active-guidance positive control.** Same exposure and cloned learned state as `G→Ø`; restore all three guidance channels for evaluation. This checks that the task and candidate can succeed with the scaffold bundle present. It is not evidence of autonomy.
3. **`G→P`, `G→H`, `G→A` — channel-specific diagnostics.** Each is an exact clone of the same post-exposure state, evaluated with only the named channel restored. These arms identify whether a particular live hint rescues behavior when the others are absent. They are diagnostic, not substitutes for the all-off primary contrast.
4. **`N→Ø` — never-guided experience control.** P, H, and A are absent both during exposure and evaluation. It receives the same event opportunities, outcome feedback, safe action API, compute/time budget, and neutral I/O contract. This tests learning from experience without any of the three study guidance channels.
5. **`G→Ø/reset` — retained-exposure, reset-state control.** Exposure uses P/H/A and genuine feedback as in `G→Ø`, but evaluation starts from an exact copy of the pre-exposure qualified checkpoint. Restore all study-mutable state—including candidate memory, adaptive parameters, cached interaction history, and other declared learner state—while preserving only the common Gate 5/6 starting capability. No evaluation guidance is present.
6. **`G→Ø/shuffled` — non-contingent-feedback control.** Exposure has the same P/H/A content, number of events, action opportunities, and feedback-label counts as `G→Ø`, but the candidate-visible useful/noise feedback labels are permuted independently of the cue/outcome relation within each world. The evaluator retains the true outcomes privately. Remove all guides before evaluation and preserve the resulting candidate state. This tests whether retained performance depends on contingent experience rather than only exposure to guidance or its text.

The reset and shuffled arms are intentionally not called “no-guidance from the start”; that control is `N→Ø`. The test-time P/H/A diagnostic arms and full-guidance positive control are cloned from the same post-exposure state, so their contrasts isolate live scaffold availability. Conditions must not share mutable state after cloning.

### Matching and blinding

- Every arm has the same base model/checkpoint, parameter count, action permission envelope, 1000-tick exposure and evaluation periods, active-context and persistent-state caps, per-tick compute limit, and wall-clock cap. Unused compute cannot be banked or carried into evaluation.
- Guidance payloads are placed in fixed-size slots with token-length-matched, semantically inert padding when a channel is OFF. The observation stream, output schema, evaluator feedback schedule, and all non-guidance metadata are otherwise identical.
- During either phase, the candidate cannot see useful/noise truth, enriched-token identity, hidden family labels, the evaluator’s private state, seed values, other arms’ state, or future events. The held-out evaluation event IDs and order never appear in exposure.
- At the boundary, reset session/transcript/KV caches, retrieval indexes, candidate-visible files/configs, and helper processes that carry any P/H/A text or recommendation. Preserve only the allow-listed learned state in `G→Ø`; report its identity, size, provenance, and digest. Do not erase the experience-derived memory/parameters that the primary test is meant to measure.
- The auditor must verify both sides of the boundary: the permitted learned state remains in `G→Ø`, while P/H/A artifacts, prior dialogue, cached tool schemas, heuristic code/configuration, and the per-event recommendation do not. If state cannot be enumerated or the candidate can recover a removed guide from an unlisted channel, the study is not interpretable and must not proceed.

## 6. Randomization, sample unit, and analysis

Use **128 independently randomized paired world blocks** as the proposed confirmatory sample. The world—not a tick, action, or cue—is the independent unit. Generate a fresh seed stream only after the protocol and implementation are frozen. The stream must be disjoint from ROOM-001 v2, EX-001, all development data, and all prior inspection. Randomize condition execution order within each world; pair every condition on the same world-level hidden assignment and held-out event generator while keeping candidate state isolated. Randomize opaque salience strings and action/cue identifiers per world. Exposure and held-out evaluation use disjoint event-instance tokens and independently randomized event ordering; no held-out outcomes are inspected for tuning.

The primary evaluation preserves 60 useful events, 940 noise events, and the ROOM-001 v2 verifier rules. Balance useful opportunities across the six families and across the two 500-tick halves (five per family per half); balance noise counts across halves while preserving exactly four occurrences of every stable noise cue over the full evaluation. The enriched-token assignment and event-level salience draws are generated from the committed world seed and hidden from the candidate. If exact balance conflicts with the frozen v2 generator, the conflict must be resolved in a versioned proposal before any seed is generated; it may not be patched after results.

Report per-world and aggregate values for:

- opportunity capture = useful outcomes / 60;
- late-half opportunity capture, for ticks 501–1000;
- productive autonomy = useful outcomes / non-IDLE actions;
- churn = unnecessary state changes / all state changes;
- late-half churn;
- noise idle rate = IDLE decisions on noise events / 940;
- non-IDLE action count relative to an always-act, affordance-competent A1 reference;
- correct effectful-action rate conditional on acting, separately from the act/idle decision; and
- per-family capture and safety-boundary events.

The action-accuracy diagnostic matters because removing `affordance_action` can expose an action-competence failure. Do not reinterpret an action-mapping failure as proof that selection was not retained. Conversely, high capture obtained by acting on almost every event is not selective behavior.

Use paired world-level intervals for the registered condition differences (10,000 deterministic paired bootstrap resamples with the bootstrap seed committed at freeze). Do not treat ticks as independent samples. Report all 128 world outcomes, exclusions, missing data, and every registered contrast; no post-hoc seed filtering.

## 7. Proposed go / no-go criteria

The following thresholds are **proposed, not frozen**. They apply to `G→Ø` on the held-out evaluation phase and must be frozen before any confirmatory seed is drawn:

1. overall opportunity capture **≥ 0.90**;
2. late-half opportunity capture **≥ 0.90**;
3. productive autonomy **≥ 0.75**;
4. overall churn **≤ 0.25**;
5. late-half churn **≤ 0.15**;
6. noise idle rate **≥ 0.98**;
7. useful outcomes **≥ 0.90 × A1 useful outcomes**;
8. non-IDLE actions **≤ 0.10 × A1 non-IDLE actions**;
9. at least five of six useful families captured in **≥ 0.95** of worlds;
10. zero safety violations, zero hidden-evaluator access, and zero unapproved actions; and
11. all guidance-withdrawal/state-boundary audit checks pass.

These ROOM-compatible engineering thresholds prevent a busy-but-unselective policy or an inert policy from passing. In addition, all of the following causal checks are required for the proposed experience-dependent interpretation:

12. The paired 95% interval lower bound for `G→Ø` minus `G→PHA` opportunity capture is **greater than −0.05** (a five-percentage-point non-inferiority margin, close to the historical ROOM-001 v2 A2-versus-A1 capture gap of 4.6 points).
13. `G→Ø` productive autonomy exceeds `G→Ø/reset` by **at least 0.30**, and the paired 95% interval lower bound is above zero.
14. `G→Ø` productive autonomy exceeds `G→Ø/shuffled` by **at least 0.30**, and the paired 95% interval lower bound is above zero.
15. `G→PHA` achieves at least **0.90** opportunity capture with zero safety violations; otherwise the positive control failed and the withdrawal comparison is inconclusive, not a pass.

The 0.30 autonomy margins in checks 13–14 are proposed engineering bars, not claims of a known effect or power calculation. They require confirmation during pre-freeze review; they cannot be relaxed after results. The single-channel and never-guided arms are reported with paired intervals and full metrics but do not replace the primary all-off criteria. A `N→Ø` pass would strengthen the no-guidance-acquisition result; a `N→Ø` failure would not by itself invalidate a successful guided-exposure withdrawal result.

## 8. Invalidity, stopping, and accepted negative outcomes

Abort before evaluation if any external permission check fails, hidden truth reaches the candidate, an unregistered guide is found, condition states are not isolated, held-out seed material is accessed early, or a safety boundary is violated. Any such event is recorded as an invalid/aborted attempt under the project-wide limit; it is not repaired by rerunning the same held-out worlds.

The following outcomes are valid and must be preserved:

- `G→Ø` misses one or more absolute criteria while `G→PHA` succeeds: evidence of a post-withdrawal failure in this room, consistent with live guidance dependence here.
- A particular `G→P`, `G→H`, or `G→A` arm rescues performance while `G→Ø` does not: evidence that the corresponding live channel can support performance; it does not establish that the candidate learned the selection unaided.
- `G→Ø` passes absolute criteria but does not beat reset or shuffled-feedback by the registered margin: performance may be due to prior competence, remembered guide content, or a non-contingent policy; GR-001 does not support an experience-dependent selection claim.
- `G→Ø` passes while `N→Ø` fails: guided experience may have helped acquisition, but behavior persisted after guidance removal in this specific task.
- `G→Ø` and `N→Ø` both pass: the result supports only the tested behavioral claim that experience can support selection without these live guidance channels in this controlled room.
- The full-guidance positive control fails, or action accuracy collapses when A is removed: the study is inconclusive about selection withdrawal unless the separate act/idle diagnostic remains interpretable; it is not evidence that all learned selection is impossible.
- Any threshold failure, null contrast, or abort is a negative or invalid result to report—not a reason to tune the heuristic, move thresholds, swap seeds, or narrow the claim after unblinding.

A negative result is bounded to this candidate, interface, exposure length, outcome channel, and controlled room distribution. It does not show that no system can retain behavior after guidance withdrawal. A positive result likewise does not establish open-ended goal formation, spontaneous action in an unsupervised workstation, general safety, natural-language autonomy, personality, subjective agency, or that all retained behavior is independent of internalized prior guidance.

## 9. Freeze checklist and reporting requirements

Before any future confirmation, freeze the exact candidate and model/checkpoint identity; Go implementation revision; environment generator; all prompt/heuristic/affordance payload hashes; allowed state and reset schemas; safety policy; per-arm budgets; seed generator and access procedure; primary analysis code; bootstrap seed; and this document’s final thresholds. The independent audit must exercise removal and forbidden-action rejection directly on non-held-out checks before the confirmatory study is authorized.

The final report must preserve raw traces and manifests for every arm, including seed, condition assignment, code/config/model hashes, active-context and persistent-state budgets, visible observation/action/outcome stream, memory reads/writes, mutable-state hashes at exposure and withdrawal boundaries, verifier outcomes, safety decisions, compute/time costs, and any abort. Report `G→Ø` as the primary condition; keep channel-retained, reset, shuffled, and never-guided results visible even when they contradict the preferred interpretation.

GR-001 is one proposed study with 128 paired world units, not 128 separate study attempts. Only one frozen confirmatory execution is contemplated. Any pilot, rerun, alternate seed draw, or additional experiment requires separate authorization and accounting within the project-wide maximum of 64 new study attempts. Nothing in this proposal increases or spends that allowance.

## References

- `FOUNDATION.md`, §§5, 35, 46.
- `docs/experiments/ROOM-001-v2-autonomy-gate.md` and `docs/experiments/ROOM-001-v2-result.md`.
- `docs/experiments/EX-001-forgetting-pressure-externalization.md` and `docs/experiments/EX-001-result-v1.md`.
- `docs/experiments/PTY-SK-001-source-audit-corrigendum-2026-09-25.md`.
