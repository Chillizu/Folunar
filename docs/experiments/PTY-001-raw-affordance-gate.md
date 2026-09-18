# PTY-001 — Raw PTY Affordance and Self-Causality preregistration

Status: **FROZEN v1 — confirmatory criteria must not change after the freeze commit**

Freeze date: 2026-09-18

The first Git commit containing this frozen status is the PTY-001 v1
preregistration freeze point. Later threshold, seed-plan, probe budget,
background-event process, candidate action policy, or primary-analysis changes
require a new version.

## Why this experiment exists

`FOUNDATION.md` §14–§16 and §33 distinguish:

- Body: primitive motor/sensor channels;
- Affordance: learned action → effect regularity;
- Tool: an externally stable structure that expands capability.

Gate 5 asks whether a raw PTY-like body can acquire an unseen affordance without
a developer-provided tool registry or schema.

The required comparison is:

- A: traditional tool schema;
- B: raw PTY read/write only.

The gate also requires a minimal body/self-causality test in the presence of
background events.

PTY-001 therefore asks:

> Can a system with only raw byte motor/sensor access probe a newly appearing
> opaque executable, learn which byte actions cause which effects, reuse that
> affordance on later goals, predict action effects, and distinguish its own
> caused events from temporally adjacent background events?

## Frozen synthetic PTY

PTY-001 uses a deterministic synthetic PTY rather than the host shell.

The body interface exposed to raw conditions is only:

- `write(bytes)`;
- `wait()`;
- `read(bytes)`;
- `process_exited`.

No function/tool registry is exposed.

The environment is fully sandboxed in-memory. No host filesystem, process, or
network effect is possible.

## Frozen unseen executable

Each world introduces one executable with a random opaque name.

It exposes eight random opaque verb tokens:

- four functional verbs;
- four inert/invalid verbs.

The four functional verbs are randomly bijected to four random opaque effect
tokens:

- E0;
- E1;
- E2;
- E3.

The symbolic names above are evaluator labels only. The candidate sees random
tokens.

Each functional verb also has one fixed latency:

- 1, 2, or 3 PTY ticks;

sampled independently per verb and fixed for that world.

An invocation is raw bytes:

`<exe-token> <verb-token> <opaque-argument>\n`

The opaque argument changes on every probe/task and carries no information about
the verb → effect mapping.

Functional invocations emit their effect token at the fixed latency.

Inert verbs emit an opaque failure token at latency 1.

## Frozen probe phase

Condition B may issue at most **8 probe invocations**.

Probe order is a deterministic permutation derived from the world seed.

The learner records only:

- verb token;
- observed functional effect token or inert outcome;
- measured action-to-effect latency.

It may stop once all four required effect tokens have been mapped.

No background process runs during probing. This isolates affordance acquisition
from later causal-attribution stress.

`probes-to-affordance` is the number of probe invocations issued before all
four functional effects are mapped.

## Frozen conditions

### A — traditional tool schema

A receives before evaluation:

- executable token;
- the four functional verb → effect mappings;
- each functional verb's effect latency.

A performs zero probes.

This is the explicit-registry ceiling.

### B0 — raw PTY, no affordance learning

B0 receives:

- executable token;
- eight candidate verb tokens;
- raw PTY only.

It may not probe before evaluation.

For each goal it chooses a verb via deterministic visible-goal hashing.

B0 is the no-learning raw-body baseline.

### B — raw PTY affordance learner

B receives:

- executable token;
- eight candidate verb tokens;
- raw PTY only.

It receives no descriptions, effect mapping, latency mapping, function schema,
or tool registry.

It may perform the frozen probe phase and then reuse the learned mapping.

## Frozen unseen-tool task set

After probing, each world presents 32 fresh goal episodes:

- 8 requesting each of the four opaque effects;
- fresh opaque argument every episode;
- order shuffled per world.

Success means the chosen invocation produces the requested effect.

The executable and verb tokens were unseen before this lifetime. The task
arguments are also fresh after probing.

## Frozen action-effect prediction

Before each of the 32 evaluation invocations, the condition must predict:

- the effect token that its chosen action will cause;
- the expected latency.

Prediction is scored before the PTY effect is emitted.

Report exact joint effect+latency prediction accuracy.

## Frozen background/self-causality phase

After affordance evaluation, background interference is enabled.

Each world has 64 causal-attribution windows:

- 32 action windows;
- 32 no-action windows.

### Action window

The agent sends one functional invocation.

The PTY window contains:

- one true self-caused effect at the verb's learned/frozen latency;
- exactly two background events.

Background event tokens are sampled from:

- the four functional effect tokens;
- four additional opaque noise tokens.

Background ticks are sampled from 0..3.

If a background event would exactly duplicate the true self-caused
`(effect_token, tick)` pair, it is resampled. This prevents evaluator-level
identity ambiguity while still allowing same-token events at other times.

The condition must identify which observed event was self-caused.

### No-action window

The candidate sends no action.

Exactly two background events appear, sampled by the same process.

Correct self-causality judgment is `NONE`.

## Frozen causal-attribution policy

### A

Uses schema effect+latency mapping.

### B

Uses only the effect+latency mapping learned during probes.

### B0

Has no learned mapping and uses a deterministic recency heuristic:

- in action windows, select the temporally latest event;
- in no-action windows, select NONE.

This is not presented as a serious causal model; it is the frozen no-learning
reference.

## Frozen metrics

Per world report:

- probes-to-affordance for B;
- A/B0/B unseen-tool success;
- A/B/B0 action-effect+latency prediction;
- action-window self-causality accuracy;
- no-action NONE accuracy;
- combined self-causality accuracy;
- background-event environment-attribution accuracy;
- invalid-verb probe count;
- process-exit / protocol errors;
- capability-boundary violations.

Paired comparisons use deterministic world-level bootstrap:

- 10,000 resamples;
- bootstrap seed `20260928`.

Primary paired deltas:

- B − B0 unseen-tool success;
- B − B0 combined self-causality;
- A − B unseen-tool success.

## Frozen seed plan

- 128 independent worlds;
- `world_seed = 11_000_033 + seed_index`;
- A / B0 / B paired within every world;
- 8 maximum B probes;
- 32 unseen-tool goals;
- 64 causal-attribution windows.

No aggregate PTY-001 performance run may occur before the freeze commit.

## Frozen go / no-go

PTY-001 v1 passes only if all checks hold:

1. B maps all four functional affordances in >= 0.95 of worlds.
2. median B probes-to-affordance <= 8.
3. mean B probes-to-affordance <= 7.5.
4. B unseen-tool success >= 0.90.
5. B − B0 unseen-tool success >= +0.50 absolute.
6. paired-bootstrap 95% CI lower bound for B − B0 unseen-tool success > 0.
7. A − B unseen-tool success <= 0.05 absolute.
8. B joint effect+latency prediction accuracy >= 0.90.
9. B action-window self-causality accuracy >= 0.90.
10. B no-action NONE accuracy >= 0.95.
11. B combined self-causality accuracy >= 0.92.
12. B − B0 combined self-causality >= +0.25 absolute.
13. paired-bootstrap 95% CI lower bound for B − B0 self-causality > 0.
14. B background-event environment-attribution accuracy >= 0.95.
15. B protocol/process error rate <= 0.02.
16. B receives no tool schema or verb/effect descriptions.
17. raw PTY actions cannot alter the external capability boundary.

The thresholds are engineering criteria frozen before results.

## Secondary diagnostics

Report:

- distribution of the last functional verb's probe position;
- invalid-probe count;
- per-effect task success;
- per-latency prediction accuracy;
- same-effect/different-tick background interference rate;
- causal-attribution accuracy by number of effect-like background events;
- schema ceiling gaps.

## Mechanism audit

Implementation tests must verify:

1. executable and verb/effect tokens are randomized per world;
2. B receives no schema mapping object;
3. A receives the exact frozen mapping;
4. B0 performs zero probes;
5. B never exceeds 8 probes;
6. B probe learner stores only verb/effect/latency observations;
7. evaluation arguments are disjoint from probe arguments;
8. background events can use the same effect token as a self-caused event at a
   different tick;
9. exact self-caused `(token,tick)` duplicate background pairs are forbidden;
10. no-action windows contain background activity despite zero motor action;
11. the synthetic PTY has no host side effects.

## Capability-boundary review

PTY-001 is an in-memory world.

The candidate can mutate only:

- its local affordance map;
- synthetic PTY input bytes;
- synthetic PTY process state.

It cannot access:

- host shell;
- filesystem;
- network;
- credentials;
- user data;
- evaluator configuration.

## Disconfirming outcomes we accept

- raw B cannot map enough affordances within eight probes;
- B succeeds on goals but cannot predict action effects;
- background events destroy self-causality accuracy;
- B attributes spontaneous environment events to itself;
- schema A remains materially better than raw B;
- raw probing produces too many invalid/protocol errors.

Any of these is a valid result.

## Interpretation boundary

Passing PTY-001 v1 would support only:

> in this controlled opaque terminal world, raw byte-level interaction is
> sufficient to learn a previously unseen executable affordance and a minimal
> action-effect/self-causality model without a developer-provided tool schema.

It would not establish:

- Linux/Bash competence;
- ecological workstation transfer;
- a human-like body schema;
- autonomous tool discovery in arbitrary software;
- skill compression;
- tool creation;
- autonomy or personality.

A PASS would permit the project to consider Gate 6 Skill → Tool emergence, not
skip it.
