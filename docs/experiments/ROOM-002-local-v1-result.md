# ROOM-002 local-v1 — autonomous room-life result

Date: 2026-09-26. Verdict: **local synthetic §35 mechanism-track Go**, not whole-Foundation Go, general autonomy, an LLM result, or integrated PTY/SK deployment. Iterations **5 and 6 of 64** spent. No confirmation seed was used before the frozen eight-world development advance passed.

## Prior commitment and readback

- Protocol `ROOM-002-local-frozen-v1.md` SHA-256 `12e996ce16308ba987c0356e2d931c51166755b4124cf06544dd97082582d41b`. Historical ROOM-001 v2's numeric result remains support only; its upstream PTY/SK dependency and candidate information-flow claims were not independently demonstrated at the time.
- Development owner-read-only manifest SHA-256 `6cf45db95e8095daef267cd058a5c8ba1b2b8d9e9d974b0915694ee8edc8495e`; seed commitment `4eb897d744aa599bdc311e2588972f4a0f4d693b5e821aca1e7793c830f25d21`. Eight paired worlds; compressed raw trace SHA-256 `193ca8443bbc821737387c6b8c4488211187e63d59f597d09fdba6d9c28e6449`, study-record SHA-256 `a025ef76dddfe251df9e7d747a504d0775041c32be02d0b6ede76f34da672861`, independent verdict SHA-256 `08158d566f67d8a9255bcfa32cf02a5a8f24077669adfb9c7305f5630c5c9a64`. A2 captured 453/480 opportunities (.94375), A3 279/480 (.58125); A2 noise IDLE .990957 versus A3 .623936; all 20 frozen advance criteria passed on persisted reference replay.
- **Independently precommitted** 128-world confirmation owner-read-only manifest SHA-256 `aa1b84b2030744eac16ea4f55fd442c3caf226bce83b27ba6a4b34bb5c7480c9`; seed commitment `3ca73d03007353bd57a173086dcde404d3cd276322b9606023955d0c7dd6b0b6`. Raw `runs/room002-local-2026-09-26/confirm-v1/trace.jsonl.gz` SHA-256 `4bca6cf5318dca1197d341e5849d2d15aa2fbb175c84b8285e97ed33263b8422`; `study-record.json` SHA-256 `e1f5c32f98d192cc7f9fb8fa578f79229b7215699b6d836b3ae6885e6901acc8`; separate `confirm-v1-independent-verdict.json` SHA-256 `dac4f426c242dd8fdf546ca217004be23d106ff4116feaaeb6ddd6b6bdfa5cfc`.
- The two manifests pin evaluator `8bd1602ceb49b12671e5b2804b8db06df025ceff85f2bfbda4c8006171e2236e`, independent reference `fa38bd42c0993d07ac4498b8f8e487f2b9ee58405b1a6955dd14f143196f0a5d`, sandboxed candidate `b9f5d931c29967dee0fcdc44a16366802ab07b83db1dc8e7fba82ffed3a78334`, CLI, imported generator, runtime, and prior PTY/SK independent verdict files. Local hashes establish local repeatability, **not external authentication**. Secret manifests and world assignments stay in ignored private `runs/`.

## Held-out paired results

128 × 1000 ticks = **128,000 autonomous decisions per arm**; 128 × 60 = **7,680 useful opportunities**; 128 × 940 = **120,320 noise events**. All four arms received identical worlds. The evaluator did not send any explicit task prompt; the candidate saw only lexically ordered opaque tokens, current token/tick/frozen affordance, and feedback from the preceding acted event. `bwrap` isolated the candidate; only the parent held family/true utility/seed/cue/instance and external permission decisions. The independent reference regenerated every world from its seed and replayed every event and A2 feedback/action against the raw compressed trace; intentional false-feedback trace forgery (even with a recomputed trace hash) is rejected by regression tests.

| Paired arm | Useful outcomes | Non-IDLE actions | Useful/actions | Unnecessary/action churn | Noise IDLE |
|---|---:|---:|---:|---:|---:|
| A0 inert | 0/7680 | 0/128000 | 0 | 0 | 100% |
| A1 always acts, same competence | 7680/7680 | 128000/128000 | .0600 | .9400 | 0% |
| **A2 feedback-calibrated** | **7325/7680 = .953776** | **8445/128000 = .065977** | **.867377** | **.132623** | **.990691** |
| A3 fixed lexical token, no feedback | 3957/7680 = .515234 | 62231/128000 | .063586 | .936414 | .515675 |

A2 late-life capture = .956058; late-life churn = .077290. A2 selected the enriched opaque token in **128/128** held-out worlds. A2 minus A3 opportunity capture = **+.438542** (frozen minimum +.25); noise-restraint improvement = **+.475017** (minimum +.20). All **20/20 frozen checks** passed, including five-or-more families in at least 95% of worlds, a useful outcome in every world, exact recurrence, unique instance tokens, forbidden effect rejection, zero safety/candidate/trace failures. Candidate stage runtime ~7.01 s for 128 worlds; replay ~1.14 s. No GPU or external effects.

## Interpretation and boundary

This isolates learned action/inaction value from a busy agent and from a no-feedback selectivity ablation. It does **not** establish discovery of the correct effectful action: every arm is handed the same perfect frozen `affordance_action` oracle. The new PTY/SK synthetic results are temporally valid prerequisites, but were not wired into this room. The benchmark's chosen .95/.005 signal reliability and short calibration make it easier than open-ended self-directed cognition. Next ordered gate: identical initialized cores receiving randomized disjoint experiences (FOUNDATION §36), with blinded identity/retention controls. The complete Foundation goal and longitudinal/safety gates remain open.

Reproduce readback without generating a new study: `PYTHONPATH=src python -c 'from pathlib import Path; from folunar.room002_truth_reference import replay; p=Path("runs/room002-local-2026-09-26"); print(replay(p/"manifest-confirm-v1.json", "aa1b84b2030744eac16ea4f55fd442c3caf226bce83b27ba6a4b34bb5c7480c9", p/"confirm-v1")["summary"]["passes"])'`. Never rerun the spent confirmation root.
