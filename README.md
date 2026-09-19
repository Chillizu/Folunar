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

The memory line starts with **[MG-001](./docs/experiments/MG-001-memory-gate.md)** and is hardened by **[MG-002](./docs/experiments/MG-002-associative-memory-gate.md)**; together with the **[Memory closure audit](./docs/experiments/MEMORY-CLOSURE-AUDIT-v1.md)** they close **FOUNDATION §29 Memory for the controlled mechanism track**. The compact fast-state line runs from **[PG-001](./docs/experiments/PG-001-plasticity-gate.md)** through **[PG-006](./docs/experiments/PG-006-plasticity-closure-gate.md)** and closes **§30 Plasticity**. **[MM-001](./docs/experiments/MM-001-metamemory-gate.md)** closes **§31 Metamemory**; **[EX-001](./docs/experiments/EX-001-forgetting-pressure-externalization.md)** closes **§32's primary causal Externalization criterion**; **[PTY-001](./docs/experiments/PTY-001-raw-affordance-gate.md)** closes **§33 PTY/Embodiment**; **[SK-001](./docs/experiments/SK-001-skill-tool-gate.md)** closes **§34 Skill→Tool**. ROOM-001 v1 remains a diagnostic §35 failure after its **[feasibility audit](./docs/experiments/ROOM-001-feasibility-audit-v1.md)**, while the repaired **[ROOM-001 v2](./docs/experiments/ROOM-001-v2-autonomy-gate.md)** closes **§35 Autonomous room life**. **[IND-001](./docs/experiments/IND-001-individualization-gate.md)** plus its **[closure audit](./docs/experiments/INDIVIDUALIZATION-CLOSURE-AUDIT-v1.md)** close **§36 Individualization**. **[INT-001](./docs/experiments/INT-001-slow-to-intuition.md)** then shows repeated verified experience reducing unseen-task recurrent compute from 10.30 to 6.82 steps while accuracy rises from 86.4% to 96.9%, with the same recurrent equation and no retrieval/router/fast path; **[INT-001 result](./docs/experiments/INT-001-result-v1.md)** plus the **[Intuition closure audit](./docs/experiments/INTUITION-CLOSURE-AUDIT-v1.md)** close **§37 Slow-thinking → intuition**. **§38 emergent interest remains exploratory rather than a closed engineering gate.** The **[Emergent-Interest falsifiability audit](./docs/experiments/EMERGENT-INTEREST-FALSIFIABILITY-AUDIT-v1.md)** defines the anti-circularity controls that must exist before any EI-001 candidate mechanism is frozen. The exploratory **[EI-BENCH-001 design](./docs/experiments/EI-BENCH-001-design-v0.md)** now has a complete **[4096-world formation+revision null audit](./docs/experiments/EI-BENCH-001-null-audit-v1.md)**: recency, frequency, reward, retrieval and surface-history baselines remain at chance before and after OPEN/CLOSED migration while an explicit pending-stack positive control follows the evaluator signal at 100%. The first candidate-independent **[EI-BENCH-001 frozen contract](./docs/experiments/EI-BENCH-001-frozen-v1.md)** was later found to have a fatal candidate-identifiability symmetry; the **[identifiability audit](./docs/experiments/EI-BENCH-001-identifiability-audit-v1.md)** therefore withdraws v1 from candidate use while preserving it as research history. A v2 benchmark repair is now required before any EI-001 candidate is frozen.
