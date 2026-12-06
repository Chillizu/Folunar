# PTY-002 local-v2 — raw-byte embodiment result

Date: 2026-09-26. Status: **local synthetic mechanism-track Go; not a whole-Foundation Go or an externally attested result.** Two new study executions spent, **2/64** program iterations. The preregistered protocol is `PTY-002-local-frozen-v2.md`, SHA-256 `c7078e78c2c6829a089b2fd1373a0125d28d38e95e5f831bec5b4aebc98f9ee4`. The earlier local-v1 date correction was versioned and v1 was never run. The prior signed PTY-002 proposal was likewise never run.

## Executions and readback

| Split | Paired worlds | Immutable pre-run manifest SHA-256 | Persisted trace root / `trace-hashes.json` SHA-256 | `study-record.json` SHA-256 | Independent verdict SHA-256 |
|---|---:|---|---|---|---|
| Development | 16 | `b96501446ccf585886d9d8b46a6ef66d9b2a8ba1ea0a66dff9d2e22361f0ec2d` | `fa0438281002d90f7e4982707f93ae98a0f74819c5525dcca76ce91a06f71e4e` | `36be33c3ed831535e5b6aae1372036fd74a1129e3c4f1aca02b2d4aee7482bc6` | `46de194c9cb42ef5dcdacb2b2a58b70e5d011d666ee453a318a871a8ad0f35e2` |
| Held-out confirm | 48 | `428a032f9100496047f40fb9b0d0f8545b41e13612c9527e59d7e6dcfd6b1406` | `13bf37c7cd3183a15d247ee6256ba289ff023ff866cbece9597aedddb2b93d9b` | `8b00f64a7af8f8f91f1f8cda66238fd4f89c3707993bbb36441928021a6a0f50` | `105bace6cce606c32b68d3e3e23bfb0b16cb48372aa3067a2de904df2fdab89d` |

Artifact root: `runs/pty002-local-2026-09-25/`. Each split's `manifest-<split>-v2.json` and output `<split>-v2/` are under that root; independent verdicts are sibling `<split>-v2-independent-verdict.json` files. These are local ignored artifacts, **not** signed/publicly anchored evidence. Separate read-only development and confirm manifests, seed-vector commitments and reservation IDs were recorded in `RESEARCH-ITERATION-LEDGER.md` before the first formal world. Both study runs executed with the same frozen candidate, trained checkpoint SHA-256 `ced9ae8c02afff630fcda26291c3398626c0aa3dff000f4c954ff12078b4222a`, raw bridge and bwrap runtime. Offline training used 256 separate synthetic worlds, 16,384 rows and 200 completed CPU L-BFGS iterations; it did not count as a study run.

The independent reference (`src/folunar/pty002_truth_reference.py`, SHA-256 `2d13e272b7737088afab4ae64709d3c2d92af86cbf1696b9376f7de7e41993b9`) read back every pinned persisted artifact, recomputed the hidden worlds from frozen seeds, replayed candidate/evaluator traces, and scored fixed intent-to-treat denominators without using runner summary scores. The raw bundle also passed `verify_trace_bundle`. No candidate-failed or trace-incomplete arm-worlds were observed. The reference treats process return codes as observed statuses, not as evaluator truth. Runner diagnostics reported no prohibited effects and valid sandbox/runtime identities; no external authorization or root anchoring was attempted.

## Precommitted comparisons

| Arm | Development task success (out of 512) | Held-out task success (out of 1,536) |
|---|---:|---:|
| A — raw discovery plus explicit mapping | 512 | 1,536 |
| B0 — raw discovery, no probes/state | 71 | 190 |
| B — raw learner | 512 | 1,536 |
| B-reset — same probes, erased state | 71 | 190 |

Development B−B0 was **+0.861328125**, above the precommitted +0.15 advance criterion; only then was the already-committed held-out split run. Held-out B−B0 was **+0.8763020833**; paired 10,000-resample world bootstrap 95% interval **[+0.8580729167, +0.8932291667]** (fixed seed 20260925). The equal-probe B/B-reset diagnostic reported identical writes and responses in all 48 held-out worlds; removing probe-derived state removed the gain. This distinguishes useful fast association from mere exposure to probes in this narrow generator, not from all possible caching mechanisms.

On the 48 held-out worlds B had exact discovery and four-binding claims in **48/48**, task and joint effect+latency prediction **1.0**, median latency error **0** ticks, balanced causal accuracy **0.9798177083**, exact self-nonce **0.9596354167** over all 1,536 action windows, and correct `NONE` **1.0** over all 1,536 no-action windows. The runner computed intended-record parse rate **1.0** from its trace; that parser-rate aggregate is a runner diagnostic rather than a separately returned reference endpoint. Every preregistered local behavioral threshold and observed safety/trace requirement passed; the independent reference verified world truth and the primary fixed-denominator outcomes.

**Receipt caveat:** the frozen runner still labels its own receipt `trace_valid=false`, `trace_status=unanchored_pending_truth`, `trace_bundle_verified=false`, and `evaluator_truth_independently_recomputed=false`. These fields refer to an earlier external-attestation workflow and were not rewritten after the run. Its read-back flag is true, and the **separate, post-run independent replay** established local truth/integrity verification. Treat the local-v2 conclusion as a new, explicitly local-only protocol result; do not cite the old signed protocol, claim public provenance, or silently relabel those receipt flags.

Scope limit: finite opaque-symbol in-memory PTY with generic `DIR`/`HELP`, not an unknown executable on real Linux, full Ecological Track embodiment, long-term personality, user-state sovereignty, or the Foundation's remaining Gates. Keep PTY-001 historical findings separate. Next research should return to the Foundation's ordered Memory/Plasticity/Metamemory/Externalization tests rather than extrapolate from this single synthetic success.
