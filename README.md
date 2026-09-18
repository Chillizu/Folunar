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

The memory line starts with **[MG-001](./docs/experiments/MG-001-memory-gate.md)** and is hardened by **[MG-002](./docs/experiments/MG-002-associative-memory-gate.md)**; together with the **[Memory closure audit](./docs/experiments/MEMORY-CLOSURE-AUDIT-v1.md)** they close **FOUNDATION §29 Memory for the controlled mechanism track**. The compact fast-state line runs from **[PG-001](./docs/experiments/PG-001-plasticity-gate.md)** through **[PG-006](./docs/experiments/PG-006-plasticity-closure-gate.md)**; **[PG-006 result v1](./docs/experiments/PG-006-result-v1.md)** plus the **[Plasticity closure audit](./docs/experiments/PLASTICITY-CLOSURE-AUDIT-v1.md)** close **FOUNDATION §30 Plasticity**. **[MM-001](./docs/experiments/MM-001-metamemory-gate.md)** and its **[closure audit](./docs/experiments/METAMEMORY-CLOSURE-AUDIT-v1.md)** close **FOUNDATION §31 Metamemory**. **[EX-001](./docs/experiments/EX-001-forgetting-pressure-externalization.md)** and the **[Externalization closure audit](./docs/experiments/EXTERNALIZATION-CLOSURE-AUDIT-v1.md)** close **FOUNDATION §32's primary causal criterion**. **[PTY-001](./docs/experiments/PTY-001-raw-affordance-gate.md)** then shows raw byte-level acquisition of an unseen executable affordance and minimal self-causality under background interference; **[PTY-001 result v1](./docs/experiments/PTY-001-result-v1.md)** plus the **[PTY closure audit](./docs/experiments/PTY-CLOSURE-AUDIT-v1.md)** close **FOUNDATION §33 for the controlled mechanism track**. The next gate is **Skill → Tool §34**.
