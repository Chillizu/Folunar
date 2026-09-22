#!/usr/bin/env python3
from folunar.ei_basin003_equalgap import run_geometry_world, summarize_geometry

rows = [run_geometry_world(0, i) for i in range(8)]
print(summarize_geometry(rows))
for row in rows:
    print(
        row.seed_index,
        row.eligible,
        row.reason,
        [
            (
                branch.name,
                round(branch.target_gap_error, 15),
                round(branch.perturbation_slow_ratio, 4),
            )
            for branch in row.branches
        ],
    )
