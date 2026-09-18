# Current Status

Updated: 2026-09-18

## Generation

- New research generation: `Chillizu/Folunar`, branch `main`.
- Historical generation: `Chillizu/Folunar-Echo`, archived and preserved.
- The old PEDA/CaSolis-era evidence is lineage, not baggage; negative results
  must remain available for comparison.

## Migration

The migration completed successfully, but exposed a v2 migration-script bug:
the script moved the checkout before copying `FOUNDATION.md`, invalidating the
old absolute `SCRIPT_DIR`. The local migration copy was repaired to stage the
foundation before the move and to resume safely from an empty initialized
destination repository.

## Scientific phase

**P0: reproducible research substrate.**

No Folunar cognitive architecture has been implemented in this generation yet.
That is intentional. The first scientific gates are:

1. Memory — does old experience still alter behavior under bounded context?
2. Plasticity — can deployment-time experience change behavior beyond cache/RAG?
3. Metamemory — can the system distinguish known / forgotten / unknown / conflict?

Only after those gates should embodiment, externalization, skills/tools, and
longitudinal autonomy become primary implementation targets.

## First implementation slice

The repository now starts with an append-only, schema-versioned JSONL research
trace. This is infrastructure, not a claim about cognition. It exists to make
later causal claims inspectable.

Next recommended slice:

- freeze `MG-001` (Memory Gate) generator, baselines, and verifier;
- implement a tiny randomized Room-Continuum micro-world;
- run deterministic no-memory and bounded-context baselines before adding any
  learned memory mechanism.
