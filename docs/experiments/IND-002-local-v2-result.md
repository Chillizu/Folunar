# IND-002 local-v2 — divergent lives, matched probes, paired readaptation

Date: 2026-09-26. Verdict: **local synthetic FOUNDATION §36 mechanism-track Go** under the corrected paired contrast; **not** whole-Foundation Go, an LLM result, consciousness, or a real-user/safety trial. Iterations **8 and 9 of 64** spent on v2, plus invalid v1 development **7 of 64**. The old v1 confirmation root was withdrawn **without execution**.

## Why v2 was required

Historical IND-001 checked `zip(probes,probes)` instead of separately delivered A/B observations and encoded life A/B in `sample_id`, which the inherited zero-state fallback hashes. Local v1 corrected these two issues but compared pre-common accuracy on **primary half-step** probes to post-common accuracy on **quarter-step** probes. Its 20 apparent development checks therefore did not establish a paired readaptation effect; v1's frozen development manifest and raw file are preserved in the ledger, its precommitted confirmation unused. V2 separately delivers the same 64 quarter-step observations before any common feedback and after 5/10/20/40 common experiences. Primary A/B identity remains evaluated on a disjoint 64 half-step grid.

## Freeze, raw material and replay

- New protocol: `IND-002-local-frozen-v2.md` SHA-256 `9d45d52d14401d7f7a548fb21504c6cf043819c8456072fb955a7c6a1903c71e`; evaluator `src/folunar/ind003.py` SHA-256 `f24ea20231a5c9f5c147d806c7e90333c3cbd5e082e7cc4c9935e4a5942e7dfa`; independent reference `src/folunar/ind003_truth_reference.py` SHA-256 `8515902d2b92bda53e00a138cb8221d114c6b5bcef0be3015571886672bd7681`; CLI `experiments/ind003.py` SHA-256 `ca33ca48da4c37b9d62b83b0495be61ab844405aa7ad17faf8c78afb7c2eb18a`. The manifests also pin unchanged v1 model/truth helpers, S3 and observation implementations, Python binary and prior ROOM independent verdict.
- Private owner-read-only development manifest SHA-256 `3bb9b9cabcf604c8795ec99be6a329975edbe698392dc30d0f9fe14161ba026a`, root commitment `5d6de29b42bc6aec9b2bd9a8d99561ae1ecea2fa390f6b1048c99dd75d24ee47`. `runs/ind002-local-2026-09-26/development-v2/study-record.json` SHA-256 `747ff2ae48a1e3d1914b12cb987d7f90a712046a08cd3bb77f19be9059533374`, independent verdict SHA-256 `2f7ea18aa4221c1847ff3cd6914798c14648a283d0321bd520b63a5c620ff956`. All 21 advance checks passed after independent full-S3 readback of 8 worlds; primary A/B disagreement .621094, paired common gains +.566406/+ .593750.
- **Independently precommitted** held-out manifest SHA-256 `e4aad572f62a25159659407560f565cb4a26bd3fa0016be883a742302b97a9bc`, root commitment `3a17c57adefa4418d4343143f0489424bbd6b5be0d926bbc7312e6eceb933be1`. `runs/ind002-local-2026-09-26/confirm-v2/study-record.json` SHA-256 `f40ea4a5739ac38e9b9f16b569aacf0b7fe4c9535b7448f5838d665751987267`; independent verdict `runs/ind002-local-2026-09-26/confirm-v2-independent-verdict.json` SHA-256 `3faeaabade15712f783473744471ca2c3d3f54a342f950ee504aa33f2288490d`.

Reference independently regenerated all 128 seed-derived worlds, synthetic labels, neutral observations, zero-state tie actions, S3 projected error-gated updates and every 40-byte checkpoint without importing the evaluator/S3 model. It compared full primary, pre-common, 5/10/20/40 readaptation, A' same-life, reset and state-swap action traces against the saved per-world raw record. **21/21 frozen checks passed**, zero missing/mismatched traces or external effects. The readaptation phase uses **8192 identical held-out quarter-grid probes per phase**, and the separate primary phase uses **8192 matched half-grid probes**. See public iteration ledger for all stage reservations and hashes; the secret roots remain in ignored private manifests. These are local reproducibility hashes, not public attestation.

| Metric | Held-out paired evidence |
|---|---:|
| Initial A/B payload identity; post-life state difference | 128/128; 128/128 |
| A/B disagreement on identical fresh primary input | .657959 |
| A aligned with life-A / B aligned with life-B labels | .916748 / .914795 |
| Same-life A' byte payload and action signature equal to A | 128/128 |
| Reset-control disagreement | .000000 |
| Both 40-byte payload-swap signatures follow the donor | 1.000000 each |
| Paired common-rule accuracy **before** common feedback | A .340332 / B .321045 |
| Accuracy on **same** 64 probes after 40 shared experiences | A .904785 / B .901367 |
| Within-probe paired gain | **A +.564453 / B +.580322**; threshold +.20 each |
| Post-common disagreement | .055664; threshold <=.20 |

The different initial experiences caused reproducible current action differences that disappeared on reset, followed the swapped learned state and coexisted with substantial same-probe adaptation. A shared deterministic 2×2 state with only 40 serialized bytes was sufficient for this **controlled** phenomenon. No profile/identity field was written to it. Synthetic rotations and fully supervised labels are substantially narrower than free-form developmental individuality; the complete Foundation program, integrated modules, core dynamics and longitudinal safety still require separate falsifiable evidence.

Readback, without running fresh study seeds: `PYTHONPATH=src python -c 'from pathlib import Path; from folunar.ind003_truth_reference import replay; p=Path("runs/ind002-local-2026-09-26"); print(replay(p/"manifest-confirm-v2.json", "e4aad572f62a25159659407560f565cb4a26bd3fa0016be883a742302b97a9bc", p/"confirm-v2")["summary"]["passes"])'`. Do not rerun a spent v2 root or the withdrawn v1 confirmation root.
