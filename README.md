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

The memory line starts with **[MG-001](./docs/experiments/MG-001-memory-gate.md)** and is hardened by **[MG-002](./docs/experiments/MG-002-associative-memory-gate.md)**. MG-002 gives equal retrieval budgets to sparse-vector top-k and one-hop spreading activation; under a 100k-step alias/near-neighbor benchmark, spreading recovers the old causal rule while direct top-k does not. **[MG-002 result v1](./docs/experiments/MG-002-result-v1.md)** plus the **[Memory closure audit](./docs/experiments/MEMORY-CLOSURE-AUDIT-v1.md)** close **FOUNDATION §29 Memory for the controlled mechanism track**. The compact fast-state line runs through **[PG-001](./docs/experiments/PG-001-plasticity-gate.md)** to **[PG-006](./docs/experiments/PG-006-plasticity-closure-gate.md)**; **[PG-006 result v1](./docs/experiments/PG-006-result-v1.md)** and the **[Plasticity closure audit](./docs/experiments/PLASTICITY-CLOSURE-AUDIT-v1.md)** close **FOUNDATION §30 Plasticity for the controlled mechanism track**. The next gate is **Metamemory §31**; later externalization/autonomy work remains blocked until it is frozen and passed.
