# Folunar

Folunar is a research project about **persistent developmental intelligence**: a system with bounded active context whose lifetime experience can durably change future behavior.

The current research baseline, design principles, hypotheses, failure criteria, and experimental program live in **[FOUNDATION.md](./FOUNDATION.md)**. The previous generation is preserved as **Folunar-Echo** and archived rather than rewritten, so its experiments and negative results remain part of the research lineage.

## Current phase

The new generation starts with research infrastructure rather than a new cognitive architecture. The immediate sequence is **Memory Gate → Plasticity Gate → Metamemory Gate**. Embodiment, spontaneous externalization, skill/tool emergence, and long-running autonomy come only after those earlier claims survive their baselines and ablations.

See **[CURRENT_STATUS.md](./CURRENT_STATUS.md)** for the live handoff and **[AGENTS.md](./AGENTS.md)** for repository/research discipline.

## First research primitive

`src/folunar/trace.py` provides an append-only, schema-versioned JSONL event trace for observations, actions, predicted/actual outcomes, memory retrievals, fast-state checkpoints, permissions, and artifact changes. It is intentionally simple: later claims about lifetime learning should be reconstructable from evidence rather than model narration.

Run the dependency-free test suite with:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The first frozen experiment is **[MG-001](./docs/experiments/MG-001-memory-gate.md)** with **[MG-001 result v1](./docs/experiments/MG-001-result-v1.md)**. The first compact fast-state experiment is **[PG-001](./docs/experiments/PG-001-plasticity-gate.md)** with **[PG-001 result v1](./docs/experiments/PG-001-result-v1.md)**. Its counterfactual revision weakness led to **[PG-002](./docs/experiments/PG-002-revision-gate.md)** and **[PG-002 result v1](./docs/experiments/PG-002-result-v1.md)**: a fixed recency-weighted update repairs much of that failure without adding a new cognitive module. The active research line remains inside Plasticity, with shared-state interference still unresolved.
