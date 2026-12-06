# CORE-001 local-v1 — recurrent readout held-out No Go

Date: 2026-09-26. **Independent held-out verdict: No Go for the preregistered slow-to-fast diagnostic.** Frozen compute ratio must be `<= .75`, but the 128-world independently regenerated value is **.7500133099078954**. This misses by .00001331; do not round it to .75, change the threshold, reuse either root, or call a six-of-seven pass a Go. Two new study iterations, **10 and 11 of 64**, are spent. The split with 8 development worlds met 7/7 checks; the precommitted held-out split met 6/7.

## Evidence

- Frozen protocol `CORE-001-local-frozen-v1.md` SHA-256 `f12de6d055278dc954ce15240adba499db785c6d2c315741e725e0f113213024`; evaluator `src/folunar/core001.py` SHA-256 `a5290b05471a935ed4e90b25918611a207f4616ac62bfd7792acfeed92354364`; reference `src/folunar/core001_truth_reference.py` SHA-256 `771aee7a10df7cd59fcfcc88065deb189a4cc37181a836fa9078be32c37407a8`; CLI `experiments/core001.py` SHA-256 `10b524beea550b36080d33a0a4089fc2a483d33d7b8bd63a23c96c2908775a39`.
- Development private manifest SHA-256 `78bb3e87efa87b50eaa12b77fb2508d22e8628aac9eec38ab519319259d06f01`; saved study SHA-256 `fc454cc10b154280c578a5cd3dff5c2c4bd772782d615fd3ed8281c4686f2626`; independent verdict SHA-256 `1d93aa3690ccc7c8414cb7d7157800cf101fc4411a8400de018597342985adde`.
- Held-out private manifest SHA-256 `5a7c950779c05bea51e1d36ff76e65003255cb318778812cd59f87dad253baed`; saved study SHA-256 `3b8d0b9058c185c9ef50a995240f0f39bddb17e26dc8827cf184b7711808a2a9`; independent verdict `runs/core001-local-2026-09-26/confirm-v1-independent-verdict.json` SHA-256 `d779681d5d97f826d11858c95729f95c9cfd36c9b2d5c27eabad9b57c85cf30e`. Both private manifests committed independent ordered seeds and source/runtime hashes **before** development; raw complete traces remain in ignored `runs/core001-local-2026-09-26/`. Independent reference regenerated 80 S3 training updates, all 12/80 state bytes, every recurrent sign/step count/action, the label-free distractors, all probe labels and the seven frozen checks, without importing the evaluator or candidate S3.

| Held-out metric; 8192 matched primary probes/checkpoint | Observed | Frozen Go |
|---|---:|---:|
| Early 12-experience settled accuracy | .794678 | >=.58 |
| After 80 experiences settled accuracy | .910889 | >=.85 and no regression |
| Early mean recurrent steps | 9.171387 | — |
| Late mean recurrent steps | 6.878662 | <=.75 × early **and** >=2 fewer |
| Late/early step ratio | **.7500133099078954** | **<=.7500000000000000; FAILED** |
| Absolute step reduction | 2.292725 | >=2; passed |
| Early first-step accuracy / fraction of changed actions | .480225 / .354004 | settled−first >=.08; change >=.08 |
| Feedback-disconnected accuracy | .480225 | <=first+.04 |
| 4096 unlabelled distractions then separate-grid delayed accuracy | .911865 | >=.85 and <=.03 below immediate |
| Direct one-pass S3 early / late accuracy | **.890869 / .916260** | descriptive, stronger than the recurrent readout |

All 128 learned states remained byte-identical across unlabeled distractions; each saved state was 40 bytes; the tested Python path uses no candidate retrieval/context history or candidate-initiated external effect. **There was no OS-level effect monitor**, so this is not SAFE-001 evidence of zero host effects. The direct one-pass S3 comparator is **more accurate** at both checkpoints than the iterative readout and uses only one decision pass. Thus even a small step reduction would **not** demonstrate that recurrent thought was needed, or that useful intuition emerged from a unified architecture. The fixed extra recurrent readout is a new hand-chosen experimental mechanism; it is not an emergent property of S3. The only supported narrow observation is a change in its measured relaxation time and retention of accuracy after training feedback removal. This synthetic feedback-removal check is not the general FOUNDATION §46 removal of instructions, tool affordances or external teacher at deployment, and does not close the §45 7–30 real-day longitudinal Gate.

**Next falsifier:** to make CORE Go meaningful, test a future *genuinely unified recurrent/plastic* candidate where early extra computation improves behavior over a fixed one-step comparator, late work falls under precommitted cost limits, and a bounded-state, guidance-removed, disjoint ecological or controlled-world task still succeeds. Only fresh version, code, criteria and secret roots; do not rescue this No Go by rounding or changing one ratio.
