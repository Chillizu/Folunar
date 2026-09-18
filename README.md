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

The memory line starts with **[MG-001](./docs/experiments/MG-001-memory-gate.md)** and is hardened by **[MG-002](./docs/experiments/MG-002-associative-memory-gate.md)**; together with the **[Memory closure audit](./docs/experiments/MEMORY-CLOSURE-AUDIT-v1.md)** they close **FOUNDATION §29 Memory for the controlled mechanism track**. The compact fast-state line runs from **[PG-001](./docs/experiments/PG-001-plasticity-gate.md)** through **[PG-006](./docs/experiments/PG-006-plasticity-closure-gate.md)** and closes **§30 Plasticity**. **[MM-001](./docs/experiments/MM-001-metamemory-gate.md)** closes **§31 Metamemory**; **[EX-001](./docs/experiments/EX-001-forgetting-pressure-externalization.md)** closes **§32's primary causal Externalization criterion**; **[PTY-001](./docs/experiments/PTY-001-raw-affordance-gate.md)** closes **§33 PTY/Embodiment**; **[SK-001](./docs/experiments/SK-001-skill-tool-gate.md)** plus its **[closure audit](./docs/experiments/SKILL-TOOL-CLOSURE-AUDIT-v1.md)** close **§34 Skill→Tool**. **[ROOM-001](./docs/experiments/ROOM-001-autonomy-gate.md)** reproduces the §35 "busy but not productive" failure mode—91.8% late-life opportunity capture alongside 96.1% churn and 0% noise-idle—but a post-run **[feasibility/protocol audit](./docs/experiments/ROOM-001-feasibility-audit-v1.md)** found that v1 is not a fair closure-quality confirmatory gate: implemented A2 has a hard 65% overall-capture ceiling against an 80% frozen requirement, with additional smaller protocol deviations. §35 therefore remains open and the next step is ROOM-001 v2 benchmark repair before any move to §36 Individualization.
