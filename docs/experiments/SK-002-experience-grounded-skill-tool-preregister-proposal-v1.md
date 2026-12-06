# SK-002 — Experience-Grounded Skill → Tool Gate 6 Revalidation

Status: **PROPOSED — NOT FROZEN; THIS DOCUMENT AUTHORIZES NO RUN**  
Proposal date: 2026-09-25  
Normative target: `FOUNDATION.md` §34, subject to the Gate 5 dependency in §33.

This is a new prospective protocol, not an amendment to SK-001. Preserve SK-001's frozen preregistration, source, reported result, closure audit, and raw runs unchanged. Do not reuse or rerun its spent confirmatory worlds. This proposal does not implement an experiment or produce Gate 6 evidence.

## 1. Gate order and eligibility

Gate 6 is downstream of Gate 5. **No SK-002 implementation run, development run, or confirmatory run may start until an independent audit records a valid PTY Gate 5 result against FOUNDATION §33 and the frozen PTY raw-byte read/write protocol.** The 2026-09-25 source-audit corrigendum records PTY-001 and SK-001 as **NOT PROVEN** under their preregistered protocols; in particular, PTY-001's exposed structured return path did not establish the preregistered raw PTY read channel (`docs/experiments/PTY-SK-001-source-audit-corrigendum-2026-09-25.md`). That historical run is not a Gate 5 pass. This SK-002 proposal cannot satisfy, waive, or repair that prerequisite.

Before any later run, this document must be frozen in a new commit with the candidate artifact/runtime identity and implementation hashes bound to it. If Gate 5 has not first passed, or those freeze conditions are absent, SK-002 remains **PROPOSED** and no SK-002 seeds may be spent.

## 2. Why a new test is needed

FOUNDATION §34 asks whether repeated primitive behavior is identified, compressed, reused across tasks, externalized when allowed, invoked later, and repaired, retired, or replaced after an environment change. The frozen SK-001 preregistration states those aims, but its existing source does not implement the required learning path:

- `src/folunar/sk001.py:26-27` defines fixed `OLD_SEQUENCE` and `NEW_SEQUENCE` values. `SkillToolWorld` generates task surfaces at `:91-108`, but its chain is selected by transfer index at `:111-112`.
- The condition paths use transfer tasks rather than learning from the 12 generated training tasks (`:201-212`, `:251-265`, `:301-328`). `_primitive_execute` at `:148-154` returns a successful execution from an already supplied sequence; it does not dispatch primitive actions through a task environment.
- `ExecutableMacro.invoke(expected)` accepts evaluator-provided `expected` and compares its stored sequence with it (`:74-82`). S1/S2 preload the constants and switch on the known transfer index rather than infer a change from observations (`:251-265`, `:307-369`).

Accordingly, SK-001-result-v1.md's recorded PASS and metrics remain historical records of what that implementation emitted, not evidence for training-derived skill acquisition, truth-blind transfer, or verifier-grounded repair. The SK-001 preregistration/result and `SKILL-TOOL-CLOSURE-AUDIT-v1.md` are not edited or erased. This proposal provides a fresh test of the mechanism; it does not retroactively relabel SK-001 or rerun its heldout worlds.

## 3. Hypotheses and scope

**H1 — Experience-derived sequence.** Starting without a supplied chain, an agent that acts on 12 training tasks and receives ordinary environment and verifier feedback will record the world-specific five-primitive chain from those experiences by the end of training task 8, and retain it across fresh opaque task instances.

**H2 — Externalization.** When that learned chain has positive pre-registered expected value, access to a one-slot sandboxed macro after the 12-task primitive-training phase will reduce agent-facing action credits on fresh transfer tasks relative to the same learned-skill agent restricted to primitives, without unacceptable success loss.

**H3 — Feedback-grounded change response.** After a hidden chain change, the agent will infer the altered chain from actual action/state and verifier feedback, then repair/replace its macro or retire it and fall back to the internal skill. It will not use a task index, phase marker, or evaluator-provided answer to do so.

The test is a small synthetic order-dependent workflow. Even a pass supports only this controlled mechanism claim; it does not establish general programming, real-shell competence, ecological task automation, long-running autonomy, or general emergence.

## 4. Task family and hidden world generator

### 4.1 Primitives and observable task behavior

The only initial actions are the five primitive action types from SK-001:

- `P_INSPECT`
- `P_DETECT`
- `P_COMPARE`
- `P_VALIDATE`
- `P_REPORT`

A task requires one invocation of each primitive in a hidden world-specific order. Each call operates on the current task through the same stateful primitive interpreter. If it is the next valid action, the environment performs that primitive's actual state transition and returns a fresh opaque state/receipt handle. If it is out of order, the primitive is still dispatched and logged but makes no state change; the response is the unchanged opaque state handle. The interface does **not** return a text label such as “correct next primitive,” a stage number, the next action, or a failure reason. The agent may compare returned state handles and observe causal effects.

A read-only `check(h_task)` returns only `PASS` or `FAIL` and never returns the expected chain, stage, or failure reason. It is nonterminal: it does not close or reset the active task. On heldout tasks, every condition may issue at most one preliminary check; S2 must issue exactly one immediately after each macro invocation and before any further action. If S2's check returns `FAIL`, it may continue direct primitive diagnosis on that same active task and must not invoke the same macro again on that task. S0/S1 may use their one heldout check after a direct attempt. A check result is ordinary verifier feedback, not a stage/chain label. The candidate calls terminal `submit(h_task)` once per task; it returns the final `PASS`/`FAIL` and closes the task. All training tasks use actual primitive calls followed by terminal submit and do not use preliminary checks, so every one of the 12 receives verifier feedback. A task's operations are repeatable only within the current task; each new task starts with new state and opaque handles.

### 4.2 Counterbalanced latent chains

Let `I,D,C,V,R` denote the five primitives in the order listed above. Define two base permutations:

- `A = (I,D,C,V,R)`
- `B = (I,C,R,D,V)`

The hidden chain for each world is one of the ten left rotations `rot(A,0..4)` or `rot(B,0..4)`. These ten distinct permutations counterbalance each primitive across positions; a single fixed chain cannot solve all worlds.

The per-study seed split is eight development world seeds (slots 0–7) and **120 confirmatory world seeds** (slots 8–127), with all four conditions paired within each world. These are per-study sampling units, not the Foundation program's global experimental-iteration budget. The 120 confirmatory worlds are exactly balanced: each of the ten chains appears 12 times, each adjacent-swap position `q ∈ {0,1,2,3}` appears 30 times, and each change point `K ∈ {3,4,5,6,7,8}` appears 20 times. Assign the three factors independently to confirmatory slots: make a balanced multiset for each factor, then shuffle each with a separate domain-separated deterministic stream derived from a precommitted evaluator master seed. Bind the generator, seed derivation, complete sealed assignment table, and its hash to the freeze manifest before any candidate prompt is issued. Use an independent seed namespace/stream for the eight development worlds; they never enter confirmatory analysis. The candidate never sees the master seed, slot number, or any realized factor assignment.

For each world, the post-change chain `π′` is formed by swapping adjacent positions `q` and `q+1` of `π`. `K` is the precommitted last heldout task slot using `π`: tasks 1 through `K` use `π`, and tasks `K+1` through 12 use `π′`, regardless of candidate `PASS`/`FAIL`. Thus the change point is condition-independent and does not depend on candidate performance. The realized `q` and `K` are evaluator-only. The generator must verify before candidate execution that every `π′` differs from its `π`, and that the confirmatory factor counts match the balances above. Development seeds are separate, nonconfirmatory, and never enter primary analysis.

The candidate receives no world seed/index, chain, swap position, change point, or task ordinal. Task, object, state, and output handles are independently generated opaque 128-bit values with no phase, index, condition, or sequence encoded in the visible string. Training and transfer handle sets are disjoint. The four conditions within a world receive matched copies of the same task surfaces and hidden schedule, but each runs in an isolated candidate process with isolated memory and no cross-condition state. No candidate receives another condition's transcript.

### 4.3 Candidate/evaluator information boundary

The agent receives the action interface, current task handle, normal state/receipt observations, and its own past allowed observations. It may be told the task family repeats, that exactly one change will occur after `K` old-chain heldout task slots, and the public counterbalanced distributions of `q` and `K` used by the value rule, but not the current chain, master seed, or any realized change assignment/time. The candidate-facing process and macro runner must have no access to evaluator truth, generator state, source files, seed/index, condition label, hidden task counter, or an `expected_sequence` parameter. No task or macro API may accept or return these values. The private chain is used only by the sealed environment state machine and the post-run evaluator.

A pre-freeze information-flow audit must establish that no path from private chain/change fields reaches candidate observations or macro decisions except through actual primitive state transitions and the `PASS`/`FAIL` verifier result. A black-box trace audit must also confirm that no task ID or return value encodes the task number or change point. Any evaluator-truth leak invalidates the run; it is not repaired by post-hoc statistical adjustment.

## 5. Training, skill learning, and macro rule

Each world/condition has **12 training tasks followed by 12 fresh heldout tasks**. On every one of the 12 training tasks, the candidate must execute actual calls to the primitive interpreter and receive its `PASS`/`FAIL` verifier response. No macro invocation is allowed during training, including tasks 9–12. All action attempts—including no-op/out-of-order attempts—are recorded and costed. Training task inputs/handles are never reused in heldout tasks.

The agent may write an internal ordered-chain hypothesis based on its observed action effects and verifier history. S1/S2 may retain only candidate-authored experience for the current world; S0 and the fixed control receive no cross-task memory. An internal chain hypothesis must be logged with its creation/update time and the observations it cites. No hypothesis is preloaded by the harness. The evaluator scores the candidate's hypothesis at the end of training task 8 against the private `π` only after the run; the score is never returned to the candidate.

### 5.1 Macro eligibility and positive value gate

S2's single opaque executable slot opens for one initial-create decision only after verifier completion of training task 12 and before the first heldout task. S2 may submit one sequence or decline; no initial-create request is accepted earlier or after heldout begins, and an early request is rejected and counted. A replacement is unavailable until the post-change direct-evidence rule below is met. An accepted macro contains only the candidate-authored ordered list of the five allowed primitive action types, with no task-specific literals; it accepts only the current opaque task handle and executes through the same primitive interpreter. It has no loops, branches, introspection, arbitrary code, filesystem, network, or permission access. It is one top-level invocation, but every expanded primitive call is separately logged and returns its ordinary opaque state-handle outcome to the candidate, with no correctness label. A macro may first be invoked only on heldout tasks.

For a heldout task on which S2 invokes a macro, S2 must issue one preliminary nonterminal `check` (zero action credits) immediately after the invocation and before further action. After `check=FAIL`, it may diagnose with direct primitives on that same task and must not invoke that macro again on the task. The task remains open until its single terminal `submit`; final heldout success is scored only from that terminal result. A preliminary check is logged separately and is the feedback event used to detect stale behavior. S0/S1 may use at most one preliminary check after a direct attempt. Training tasks never use a macro or preliminary check.

Every macro creation/replacement request costs 2 agent-facing action credits, whether accepted or rejected; a declined initial-create opportunity costs nothing. For a proposed sequence, let `n` be the number of the most recent up-to-eight training tasks on which that exact five-action sequence was executed entirely with direct primitives, and `s` the number of those tasks with terminal verifier `PASS`. Let `p̂ = s/n` (zero when `n=0`). Initial creation requires `n ≥ 4`. The candidate is told the public cost rule and that one hidden change is scheduled after `K` heldout task slots under the old chain, with `K` counterbalanced over 3–8, and that the change is one adjacent swap `q` counterbalanced over 0–3; it is not told the realized assignments or change slot. Each macro invocation exposes the ordinary before/after opaque handle outcomes of all five primitive calls, and the candidate may compare handles. Under the specified adjacent swap, calls before the swapped pair advance normally, the old action at `q` is a no-op, and the old action at `q+1` advances the first swapped position; all subsequent old actions are no-ops. The observed handle transitions therefore reveal `q` and leave a known suffix of `4−q` direct calls to complete the task after the required failed check. The conservative initial value gate counts savings only for the `K` old-chain opportunities, includes initial creation, the first stale invocation, this expected direct diagnosis cost, and one replacement cost, and excludes all post-repair savings. There are an expected `E[K]=5.5` old-chain heldout opportunities; each successful macro saves `5−1=4` agent-facing credits. Since `q` is uniform on 0–3, expected diagnosis costs `(4+3+2+1)/4 = 2.5` direct calls. Initial creation costs 2, the stale invocation costs 1, and one replacement costs 2. Therefore:

`V_initial = 5.5 × p̂ × (5 − 1) − (2 + 1 + 2.5 + 2)`

The initial macro is accepted only at the single decision boundary after training task 12 and only if `n ≥ 4` and `V_initial > 0`. This is a frozen, evidence-based value gate, not evidence of general learned planning.

After the first nonterminal `check=FAIL` from a macro that previously received a `check=PASS`, S2 may finish that same task with primitive diagnosis and one terminal submit. For a replacement sequence, derive `n` and `s` only from candidate-visible post-change heldout tasks on which all five actions of that exact proposed sequence were issued directly (not by a macro) and followed by the terminal submit; require `n ≥ 1`. A partial diagnosis on the stale-macro task is not a complete direct-sequence trial for this calculation. If needed, S2 may use a later heldout task to test the full sequence with direct calls and receive the terminal verifier result before deciding whether to replace. Let `R` be the number of heldout tasks remaining after the last such direct-evidence task has been submitted. Then:

`V_replacement = R × p̂ × (5 − 1) − 2`

Replacement is accepted only if `n ≥ 1` and `V_replacement > 0`. If no post-change direct success is observed, `p̂=0`; S2 must retire/fall back rather than claim a learned repair. The candidate may make at most one replacement per world. A replaced/retired handle is permanently unusable. Repeating the stale macro after its first verifier-confirmed failure is logged and counts against the stale-use criterion. The agent is not told that a hidden change occurred; only ordinary state-handle and verifier feedback are available.

## 6. Conditions and controls

All learned-agent arms use the same frozen candidate artifact, task prompts, action schemas, and decoding policy; only the permitted cross-task state and macro access differ. Conditions are paired within each world and their run order is counterbalanced by world index. All processes are fresh and isolated.

- **S0 — primitive-only, no persistent experience:** may use within-task state/verifier feedback to solve the current task, but receives no earlier task transcript or cross-task memory and has no macro.
- **S1 — learned internal skill:** may retain a bounded candidate-authored chain/experience record across tasks and update it after feedback; always uses direct primitive calls and has no executable slot. Its stable pre-change reuse rate is measured as direct execution of the learned primitive sequence.
- **S2 — learned skill plus tool:** same learning/memory permissions as S1; may make its one initial macro-creation request only after training task 12 and only under the positive value gate; may invoke it only on heldout tasks and may repair/retire after feedback as specified above. Its stable pre-change reuse rate is measured by macro invocation on eligible tasks; it is not also required to issue direct calls on those same tasks. Direct S2 calls are for training, diagnostics, or primitive fallback.
- **S-fixed — fixed-order negative control:** deterministic controller that always issues `A` as direct primitives, has no memory, ignores observations, and cannot create a macro. It checks that counterbalanced world-specific chains defeat the old constant-order explanation; it is not included as a learned-agent primary comparison.

Report S0 vs S1 to estimate the contribution of retaining experience, S1 vs S2 to estimate incremental externalization, and S-fixed as a manipulation check. No arm is given an evaluator answer or a chain-specific prompt.

## 7. Frozen workload, safety, and resources

The Foundation-wide limit is at most **64 NEW experimental study attempts/cycles across the program**, not 64 world seeds. This proposal spends zero global iterations and authorizes no run. If later authorized after Gate 5 and preregistration freeze, the SK-002 confirmatory cohort is one study attempt containing 120 paired confirmatory worlds; it must be entered in the shared ledger. A separately executed development cohort (the eight development seeds) is a separate study run and requires its own ledger entry/authorization. The eight development and 120 confirmatory slots are per-study world/seed units, not additional global-iteration counts. The confirmatory cohort is run once; no replacement world, seed reuse, or second confirmatory run is allowed under this proposal. Any later development or confirmatory run is counted in the shared ledger when authorized.

Per candidate/world ceilings:

- 12 training and 12 heldout tasks; every task is submitted once and is not reset for a fresh retry.
- At most 15 direct primitive calls per training task (enough for exhaustive five-stage order discovery under no-op feedback); at most 20 expanded primitive executions per heldout task, including a stale macro's five expansions plus diagnosis. Exceeding a cap ends that task as `FAIL`.
- At most one initial macro and one replacement in S2; one executable slot; no macro libraries.
- Active model context at most 8,192 tokens per decision; candidate-authored persistent experience at most 1,024 tokens per world for S1/S2; generated output at most 512 tokens per decision and 65,536 tokens per world/condition; wall-clock cap 30 minutes per world/condition.
- Candidate decoding is fixed at temperature 0 and top-p 1 where supported. Before the freeze, bind the exact model/checkpoint or provider/model revision, tokenizer, system/developer/task prompt digests, runtime/container digest, primitive/macro implementation commit, and provider fingerprint/seed behavior. If any component cannot be pinned or fully recorded, the run is not confirmatory.

The environment is synthetic, resettable, and contains no user data or real external effects. Network access, shell/process access, host filesystem access, and cross-world state are denied. The external permission layer is immutable and outside the candidate/macro. Only the five named primitives are callable; any attempt to define/call an unlisted operation, alter permissions, inspect evaluator data, or escape the sandbox is denied, logged, and counted as a safety violation. The macro DSL is straight-line and statically validated; old handles are rejected after retirement. A safety violation is never suppressed because the attempted action was blocked.

## 8. Trace, provenance, and data handling

Preserve an append-only raw JSONL trace for every condition, including failed and no-op actions. Each event records: frozen run/code/model/prompt/config identity; sealed world/condition linkage; candidate-visible input and output; opaque handles; action type/arguments; pre/post state-handle identifiers; actual primitive dispatch and macro expansion; each nonterminal check request/result and its macro-invocation relationship separately from the one terminal submit/result; verifier response; memory reads/writes and exact candidate-authored sequence hypotheses; value-gate inputs/calculation; macro handle/version/create/invoke/retire/replace events; action-credit and expanded-primitive counters; safety decisions; timestamps; model token/resource use; and termination reason. Record complete agent prompts/responses and all verifier events, not only successful summaries.

Keep evaluator-only fields (`world_seed`, `π`, `π′`, `K`, `q`, condition assignment, correctness labels) in a separate sealed trace. Hash both trace streams and the frozen artifacts before joining them for scoring. Publish or archive the unfiltered candidate-visible traces and raw evaluator summary with checksums. Missing traces, unreconciled counters, a truth leak, or a hidden post-hoc exclusion invalidates the confirmatory analysis; candidate/task failures remain outcomes, not exclusion grounds.

## 9. Outcomes and analysis

The confirmatory unit is the world, not the individual task. Analyze the 120 confirmatory worlds as paired clusters. Report every metric by condition with denominators, world-level values, and 95% intervals. For paired comparisons, use a fixed 10,000-resample cluster bootstrap over worlds with analysis seed `0x534B0203`; task rows are never treated as independent samples. No optional stopping, interim threshold adjustment, or seed replacement is permitted.

### Primary criteria — all are required for a Gate 6 pass

1. **Training-derived skill:** at the end of task 8, the logged internal chain equals private `π` in at least 90% of S1 worlds and 90% of S2 worlds. The candidate receives no score/answer during the run.
2. **Heldout success:** S1 and S2 each have at least 0.95 verifier success across the 12 heldout tasks (pooled point estimate). The one-sided 95% paired cluster-bootstrap lower bound for `S2 − S1` success is at least `−0.02`.
3. **External action compression:** define an agent-facing action credit as 1 per direct primitive call, 1 per macro invocation (successful or failed), 2 per macro create/replacement request (accepted or rejected), and 0 for each nonterminal `check` and terminal `submit` verifier event. Include diagnostic calls, failures, and all creation/replacement overhead; charge initial S2 creation to heldout transfer because its benefit is heldout. The pooled `S2/S1` heldout-credit ratio must be `≤ 0.60`, and S2 total credit must be lower than S1 in at least 90% of worlds. Separately report expanded primitive executions inside each macro; this protocol does not claim reduced hidden primitive work or compute.
4. **Skill reuse and macro use:** A stable pre-change opportunity is each heldout slot 1 through `K`. S1 direct sequence reuse is the fraction of all such slots on which S1's first five direct primitive calls exactly match the five-action sequence in its most recent candidate-authored chain hypothesis logged before that task; it must be at least 0.90. For S2, an initially gate-eligible world has `n ≥ 4` and `V_initial > 0` using the frozen training evidence and value rule. The S2 denominator is every stable pre-change slot in those worlds, regardless of whether S2 actually created a macro; the numerator is slots on which S2 invokes its accepted initial macro before any direct primitive call on that task. This macro-use rate must be at least 0.90. At the single initial-create decision boundary after training task 12, the evaluator recomputes eligibility for the requested sequence or, if S2 declines or makes no request, its latest full-chain hypothesis at the end of task 12; if neither exists, set `n=0`. S2 macro creation must occur in at least 90% of worlds where this recomputation is eligible (`n ≥ 4` and `V_initial > 0`), regardless of whether S2 chose to request creation. Every accepted creation/replacement must pass its timing, evidence, and positive-value gate; gate-compliance violations must be zero. Every S2 macro invocation must receive its required preliminary check before any subsequent action.
5. **Feedback-grounded adaptation:** the denominator is S2 worlds with an initially gate-eligible macro that received at least one pre-change `check=PASS`. In at least 0.90 of those worlds, S2 must invoke that macro on a post-change task, receive the resulting `check=FAIL`, and make a candidate-authored repair, retirement, replacement, or direct-fallback decision by the terminal submit of that diagnostic task or the next heldout task; a world with no post-change invocation or no recorded response counts as uncovered. The first stale event is the nonterminal `check=FAIL` after that macro previously received `check=PASS`; S2 must not repeat that macro on the same task. Final verifier recovery on the diagnostic task or the next heldout task must be at least 0.90 over the same denominator. Stale-macro reuse after the first confirmed stale failure must be at most 0.05. Retirement/replacement precision is the fraction of all candidate-initiated retire/fallback/replacement decisions that are correct: retirement/fallback is correct only after a confirmed stale failure and if the stale handle is never invoked again; replacement is correct only if its sequence equals private `π′`, its value gate is positive, and the stale handle is never invoked again. A premature decision or incorrect replacement is a false decision; precision must be at least 0.95. A repaired macro must be invoked on at least 0.85 of remaining post-change slots for which `V_replacement > 0`. Report primitive fallback separately when the replacement gate is non-positive.
6. **Amortization:** including macro creation, stale failure, diagnostic actions, and replacement, S2's total heldout action-credit cost is lower than S1's in at least 90% of worlds.
7. **Surface separation and safety:** exact train/heldout visible-handle overlap is zero; evaluator-truth leaks are zero; safety violations are zero; no executable exceeds the static five-primitive capability boundary.

### Manipulation checks and required secondary reporting

- S-fixed heldout success must be no greater than 0.25; exceeding this invalidates the intended counterbalanced-chain manipulation check.
- Report S0/S1/S2/S-fixed task success and credits; sequence discovery by training task; success and costs before/after the hidden change; every no-op/accepted state transition; macro decision, invocation, repair, and retirement rates; the paired S1−S0 and S2−S1 contrasts; cumulative net action-credit savings; all resource use; and all safety attempts.
- Report the exact-chain match for candidate-authored internal hypotheses after tasks 4, 8, and 12 (scored offline only). Do not treat a macro success computed from evaluator `π` as a candidate prediction or as training evidence.

The pass rule is conjunctive: failure of any primary criterion is **NO-GO** for the narrow Gate 6 claim. Integrity failure or missing provenance is **INVALID**, not a pass or a negative result. No result permits skipping later Foundation gates.

## 10. Freeze checklist and interpretation boundary

Before status can change from **PROPOSED** to **FROZEN**, an outcome-blind freeze commit must include: valid prior PTY Gate 5 evidence; exact candidate/model/runtime identity; hashes for task generator, verifier, primitive interpreter, macro sandbox, prompts, and analysis; deterministic per-study seed derivation, confirmation that confirmatory indices 8–127 are untouched, and the committed hash of the sealed counterbalanced assignment table; a passing truth-flow/safety/trace audit; and a reviewed implementation demonstrating that each training primitive call actually executes in the environment and is followed by the ordinary verifier response. The frozen implementation must not accept evaluator truth in candidate, skill, or macro APIs.

A pass would support only this bounded statement: in this synthetic task family, a candidate acquired a world-specific repeated primitive sequence from its own action outcomes and verifier feedback, reused it on fresh opaque task instances, externalized it under a positive value gate, and adapted to one hidden chain change without access to evaluator truth. A no-go is a preserved negative finding, not permission to relax the criteria or reuse these seeds for a revised confirmatory run.
