# Current Status

Updated: 2026-09-18

## Generation

- New research generation: `Chillizu/Folunar`, branch `main`.
- Historical generation: `Chillizu/Folunar-Echo`, archived and preserved.
- The old PEDA/CaSolis-era evidence is lineage, not baggage; negative results
  must remain available for comparison.

## Scientific phase

**P0: reproducible research substrate → first gate completed.**

No custom Folunar cognitive architecture has been implemented in this generation
yet. That remains intentional.

The research sequence is:

1. Memory — **MG-001 v1 passed for the frozen external episodic baseline**.
2. Plasticity — next scientific target.
3. Metamemory — only after Plasticity has a clean result.

Embodiment, externalization, skills/tools, and longitudinal autonomy remain
out of scope until those earlier gates earn them.

## MG-001 Memory Gate v1

Preregistration was frozen before implementation/results:

- freeze commit: `6b6fb35`;
- implementation commit: `eef5a9d`;
- 128 independent worlds per delay;
- delays: 100 / 1,000 / 10,000 / 100,000;
- B0: recent context 16;
- B1: recent context 64;
- B2: recent context 16 + deterministic episodic top-1 retrieval.

Primary 100k-step result:

- B0: `69/128 = 53.9%`;
- B1: `69/128 = 53.9%`;
- B2: `128/128 = 100%`;
- B2 delta: `+46.1pp`;
- paired-bootstrap 95% CI: `[+37.5pp, +54.7pp]`;
- B2 false intrusion: `0`;
- target exposure absent from active context in every evaluated trial.

Frozen numeric/leakage checks pass. See
`docs/experiments/MG-001-result-v1.md`.

Interpretation is deliberately narrow: the result validates the mechanism
benchmark and establishes simple persistent external episodic retrieval as a
strong baseline. It is **not** evidence of neural lifetime plasticity or
human-like memory.

## Research infrastructure now present

- append-only schema-versioned JSONL trace;
- trace schema v2 includes external verifier results and still reads v1;
- deterministic randomized Room-Continuum v0 generator;
- external behavioral verifier;
- frozen B0/B1/B2 baseline policies;
- Wilson interval + deterministic paired-bootstrap analysis;
- smoke and confirmatory experiment CLI;
- raw runs isolated under ignored `runs/`.

## Next recommended slice

Start **PG-001 / Plasticity Gate preregistration** before implementing any fast
state.

The key question should be stricter than MG-001:

> after a small number of deployment-time experiences, can behavior remain
> improved after the original episodes leave active context **without explicitly
> retrieving those episodes at decision time**, while old capabilities remain
> intact?

The first Plasticity implementation should still avoid custom backbones. Compare
a frozen/no-plastic baseline, external episodic retrieval, and the smallest
checkpointable fast-state candidate before considering learned update rules.

## Validation

Current deterministic suite: 13 unit tests passing.

Optional `ruff` validation was attempted through `uv`, but the dev dependency
is not installed in the environment; no lint result is claimed from that
attempt.
