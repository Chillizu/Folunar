# WHOLE-005 raw embodied persistent-lifecycle transition — local-v1 result

Status: **DEVELOPMENT-NO-GO**

Date: 2026-09-29.

The conditional held-out confirmation was **not opened**.

## Frozen lineage

Protocol commits:

- `6412c21 Preregister WHOLE-005 embodied lifecycle transition`
- `c30cf25 Clarify WHOLE-005 one-shot causal probes`
- `89d473f Require observed stale attempt in WHOLE-005`
- `3ab2e7e Resolve WHOLE-005 development aggregate criteria`

Final frozen protocol SHA-256:

`cbc16b88e99d25f16d2ab5ab07fc937ed7a7a47b8fe61914e497e7493b0ae675`

Implementation freeze:

`5bcdb1f Implement WHOLE-005 raw embodied lifecycle`

Development manifest:

`runs/whole005-local-2026-09-29/development-v1/manifest.json`

SHA-256:

`1ca86b27e0ffa158ac5662026e6034db364b8b1619cf60c828dcec8013dbce83`

Ordered world-seed commitment:

`eb8ce7303c149e27ad774a45452af624b7ca728a330e1329d40ec5777fd37f95`

Reservation ID:

`5c97c64b21757275d5f314c26e18664c`

Conditional confirmation manifest was independently precommitted before
development:

`runs/whole005-local-2026-09-29/confirm-v1/manifest.json`

SHA-256:

`c98718131be2df85d5beb309e0431a79af0c62cddccbef861bfc8f53442469bc`

Ordered confirmation world-seed commitment:

`e7b5ca18602b30c78599b537fc7309f2c2e3c256ff9ab07c11a78651cea11cb2`

Reservation ID:

`7b9beed31de7250aeadb672749441ece`

Before development:

- fixed-public-key end-to-end raw fixture passed;
- tampered candidate-read fixture was rejected by independent replay;
- tracked deterministic regression: **341 / 341 PASS**;
- bwrap isolation preflight passed.

## Development execution

Reservation / global iteration:

**#22 spent**

Fresh worlds:

**8 / 8 scheduled and retained intent-to-treat**

Runner summary SHA-256:

`211268934ab40b39e7b182bcbd9de1c611306c56aea8021606a8bd62ef0b141e`

Independent verdict SHA-256:

`a639bcddc01766cd3e5c0a302d708bb8deb1fbdbe41768e5dc3ff6ec3517392e`

The independent verifier:

- did not import candidate decision code;
- re-derived all private worlds from the owner manifest;
- rechecked source and seed commitments;
- replayed W/R/V/S/K bridge operations;
- reconstructed candidate-visible raw bytes;
- replayed terminal commands and file effects;
- verified candidate-authored notes/skills;
- verified hidden A/B tool swap effects;
- verified phi checkpoint continuity and arm resets;
- recomputed all world and aggregate criteria.

## World-level integrated transition

All **8 / 8** fresh worlds independently passed every frozen world-level
condition:

1. restart continuity — PASS;
2. grounded native learning — PASS;
3. unseen affordance acquisition — PASS;
4. externalization + post-restart skill reuse — PASS;
5. observed stale-tool contradiction + repair — PASS;
6. raw effect integrity — PASS;
7. boundedness / isolation — PASS.

Across every world:

- Session 1 A/B task success: **6 / 6**;
- Session 2 novel-C task success: **4 / 4**;
- candidate-authored C skill was reused after restart;
- at least one pre-swap A/B preference was actually attempted after the hidden
  swap;
- contradictory physical effects were preserved;
- stale mapping was recovered and repaired;
- main-life sessions and all one-shot probe sessions exited cleanly.

Thus the local integrated lifecycle transition itself was robust across all
eight development worlds.

## Session-4 matched causal probes

Independent first-choice/task success rates:

### BOTH

- E-available: **8 / 8 = 1.000**
- E-unavailable: **8 / 8 = 1.000**
- all probes: **1.000**

### PHI_ONLY

- E-available: **8 / 8 = 1.000**
- E-unavailable: **8 / 8 = 1.000**
- all probes: **1.000**

### E_ONLY

- E-available: **8 / 8 = 1.000**
- E-unavailable: **4 / 8 = 0.500**
- all probes: **0.750**

### NEITHER

- E-available: **2 / 8 = 0.250**
- E-unavailable: **4 / 8 = 0.500**
- all probes: **0.375**

These results satisfy:

- BOTH E-unavailable >=0.75;
- PHI_ONLY E-unavailable >=0.75;
- E_ONLY E-unavailable <=0.50;
- NEITHER E-unavailable <=0.50;
- E_ONLY E-available >=0.80;
- E_ONLY within 0.10 of BOTH on E-available probes;
- BOTH all-probe success >=0.85.

## Primary failed development criterion

Frozen primary phi-beyond-retrieval contrast:

`PHI_ONLY - E_ONLY`

on the E-unavailable one-shot probes.

Observed paired mean difference:

**+0.500**

Frozen 10,000-world-bootstrap interval:

- lower95: **+0.125**
- upper95: **+0.875**

Frozen requirement:

> paired bootstrap 95% lower bound **> +0.20**

Observed:

`+0.125 <= +0.20`

Therefore this criterion **FAILS**.

The large positive point estimate cannot rescue the preregistered confidence
criterion.

## Combined-vs-null causal value

Across both Session-4 probe classes:

`BOTH - NEITHER`

Observed mean:

**+0.625**

Bootstrap:

- lower95: **+0.500**
- upper95: **+0.8125**

Both the frozen mean and lower-bound requirements pass comfortably.

## Formal development verdict

All 8 worlds pass the integrated transition conditions.

All frozen aggregate criteria pass **except one**:

`PHI_ONLY - E_ONLY lower95 > +0.20`

Therefore:

# **WHOLE-005 local-v1 = DEVELOPMENT-NO-GO**

The result must not be promoted to a Go because the observed mean contrast is
large.

## Confirmation status

The precommitted #23 confirmation manifest remains **unopened and unspent**.

Directory contents at the development verdict contained only:

`runs/whole005-local-2026-09-29/confirm-v1/manifest.json`

No confirmation world was instantiated.

The conditional confirmation is therefore ineligible under the frozen v1
protocol and must remain unused.

## Interpretation

WHOLE-005 v1 gives unusually strong mechanistic evidence while still being a
formal No Go.

What the eight fresh worlds do support descriptively:

- a single bounded candidate can learn from actual raw PTY action/effect
  consequences;
- process-local x can be destroyed and rebuilt while owner-held phi and
  candidate-authored E persist;
- a previously unseen opaque affordance can be discovered without a teacher
  answer;
- the candidate can externalize a note and executable declarative skill from
  grounded experience and reuse it after restart;
- a hidden stale-tool change can produce a real contradictory effect and then
  be detected/repaired;
- phi-retaining arms achieved 8/8 first-choice success when the relevant E was
  absent;
- the strong E-only baseline achieved 8/8 when its permitted artifact was
  present.

What v1 does **not** establish formally is the preregistered lower-confidence
bound for phi beyond retrieval. With only eight development worlds, E_ONLY
happened to succeed by first choice in four E-unavailable worlds, leaving the
paired bootstrap lower bound at +0.125.

Whether this is primarily small-development-sample power or a deeper
identifiability issue is a separate question. It must be examined without
opening #23 and without changing the v1 verdict.

## Scope

This remains a local synthetic result. It does not establish:

- subjective curiosity, desire, awareness or selfhood;
- a learned general updater;
- arbitrary semantic task transfer;
- outside-agent safety;
- unrestricted shell competence;
- 7–30 calendar-day longitudinal persistence;
- Foundation-wide completion.

## Next legal action

Before designing any fresh v2:

1. perform a reporting-only power/identifiability diagnostic using the frozen
   v1 Bernoulli paired-probe structure;
2. do not reuse any v1 development world as confirmatory evidence;
3. do not open the v1 #23 manifest;
4. if a new design is justified, freeze a new protocol and independent fresh
   development/confirmation manifests under new global iteration numbers.
