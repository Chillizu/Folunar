# Current Status

Updated: 2026-09-18

## Generation

- New research generation: `Chillizu/Folunar`, branch `main`.
- Historical generation: `Chillizu/Folunar-Echo`, archived and preserved.
- The old PEDA/CaSolis-era evidence is lineage, not baggage; negative results
  must remain available for comparison.

## Scientific phase

**P0: reproducible research substrate / Memory Gate benchmark hardening.**

No Folunar plastic cognitive architecture has been implemented in this
generation yet. That remains intentional.

The gate order is still:

1. Memory — does old experience still alter behavior under bounded context?
2. Plasticity — can deployment-time experience change behavior beyond cache/RAG?
3. Metamemory — can the system distinguish known / forgotten / unknown / conflict?

Only after those gates should embodiment, externalization, skills/tools, and
longitudinal autonomy become primary implementation targets.

## Completed P0 slices

### Event-sourced trace

The repository has an append-only, schema-versioned JSONL research trace.
Schema v2 adds the external verifier result required by MG-001 while retaining
v1 read compatibility.

### MG-001 v1 preregistration and baseline ladder

- Preregistration frozen before implementation/results at commit `6b6fb35`.
- Room-Continuum v0 + B0/B1/B2 implementation committed at `eef5a9d`.
- B0 = recent 16 events; B1 = recent 64 events; B2 = recent 16 + deterministic
  episodic top-1 retrieval.
- 13 dependency-free unit tests pass.
- Full frozen run completed: 4 delays × 128 worlds × 3 baselines = 1,536
  externally verified decisions.
- At 100k delay: B0=0.539, B1=0.539, B2=1.000; paired B2 improvement
  `+0.461 [0.375, 0.547]`.

## Research verdict

**Do not mark the Foundation Memory Gate passed.**

MG-001 v1 passes its own frozen numeric checks, but it only proves that exact
persistent episodic retrieval beats bounded recent context in this controlled
world. `FOUNDATION.md` sets the stronger direction that the eventual memory
mechanism should beat long-context / vector-retrieval baselines.

The run also exposed a benchmark weakness: the target is an effectively unique
nearest neighbor, so B2's perfect score does not test serious retrieval
competition. Long delay alone is not enough when the lookup key stays unique.

See `docs/experiments/MG-001-verdict.md`.

## Next recommended slice

Stay inside the Memory Gate and harden the benchmark before adding a smarter
mechanism:

- preserve MG-001 v1 unchanged as evidence;
- create a new preregistration for interference/ambiguity;
- add versioned, conflicting, and stale causal episodes so exact overlap is not
  an oracle;
- keep B0/B1/B2 as reference baselines;
- freeze the new success criterion before implementing/running a candidate
  memory mechanism.

Do not start Plasticity, metamemory, personality, autonomy, or tool emergence
until this stronger Memory Gate earns the transition.
