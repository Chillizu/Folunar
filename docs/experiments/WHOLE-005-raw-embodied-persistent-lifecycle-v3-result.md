# WHOLE-005 raw embodied persistent-lifecycle transition — local-v3 result

Status: **SUPPORT**

Date: 2026-09-29.

Formal study attempts:

- v1 development #22: **DEVELOPMENT-NO-GO**
- v2 development #23: **INVALID**
- v3 development #24: **DEVELOPMENT-ADVANCE**
- v3 held-out confirmation #25: **SUPPORT**

Global Foundation iteration budget after this result:

**25 / 64 spent**

## 1. Formal question

Can one fixed restartable candidate, with bounded working state, owner-held
plastic state phi, bounded external episodic/artifact state E, and no access to
hidden world truth, acquire and preserve experience through actual raw PTY
action→effect interaction while surviving restart, discovering an unseen
affordance, externalizing a reusable procedure, repairing stale experience, and
showing matched causal contributions from phi and E?

Under the frozen local-v3 protocol, the answer is:

# **SUPPORT**

This is a local synthetic integrated-transition result. It is not evidence of
subjective curiosity, desire, awareness, unrestricted agency, real-user safety,
or 7–30 calendar-day longitudinal stability.

## 2. Frozen v3 lineage

Preregistration:

- initial v3 correction: `122cbff Preregister WHOLE-005 v3 instrumentation correction`
- pre-world integrity clarification:
  `f96e2eb Clarify WHOLE-005 v3 integrity correction`

Implementation freeze:

`088151c Implement WHOLE-005 v3 clean-exit correction`

Frozen protocol SHA-256:

`28f59f9b54ed30aaa2f2e0bef564956b12051414d03ae917e8fb1e3d4211e182`

Pre-run tracked regression:

**348 / 348 PASS**

The v3 implementation change relative to v2 was instrumentation-only: when the
candidate bridge reaches EOF with no pending read receipt, the broker waits at
most one second for the child process status before classifying the close.
Candidate behavior, raw protocol, world generator, sample sizes, causal
thresholds and resource limits were unchanged.

A public regression exercised **100 / 100** repeated clean main-session closes
without reproducing the v2 EOF/poll false failure.

## 3. Historical negative/invalid evidence preserved

### v1

WHOLE-005 local-v1 used 8 fresh development worlds.

All **8 / 8** worlds passed the seven integrated transition checks, but the
frozen development screen was underpowered for the primary phi contrast:

- PHI_ONLY − E_ONLY on E-unavailable probes:
  - mean: **+0.50**
  - bootstrap lower95: **+0.125**
  - required: **> +0.20**

Therefore v1 remains:

**DEVELOPMENT-NO-GO**

Its conditional confirmation was never opened.

### v2

WHOLE-005 local-v2 increased only development sample size to 16 worlds after a
reporting-only power diagnostic.

The runner showed strong behavior, but the frozen independent verifier returned:

**INVALID**

because world-010/session1 was recorded as
`candidate_failed=true / EOFError` despite:

- candidate exit code **0**;
- empty stderr;
- completed owner-state framing/checkpoint;
- completed terminal CLOSE;
- 6/6 Session-1 task success.

This was diagnosed as an instrumentation bookkeeping race between bridge EOF
and `Popen.poll()`.

The v2 attempt remains spent and INVALID. Its conditional confirmation was
never opened.

## 4. V3 development reservation #24

Fresh development manifest:

`runs/whole005-local-v3-2026-09-29/development-v3/manifest.json`

Manifest SHA-256:

`cc8102a328e6f6989d74ec0dbafa70b4ea97cc29998c9e80a7c129f33b6b0de1`

Ordered world-seed commitment:

`a8a4a861fd89b000ee8d9386ad6749f400eb01befda6133e855abbb205e16867`

Reservation ID:

`ba871a9ffdf72b16db1ba0c793b3c95a`

Runner summary SHA-256:

`830adf4910d9f0199a32e632a53701a228c15b4f53b503670ac9c4442e78ea62`

Independent verdict SHA-256:

`3c472fefe63859ca8008a1f403ef4c79c7120007f86325ec602682179574fca6`

Independent verdict:

# **DEVELOPMENT-ADVANCE**

All **16 / 16** fresh development worlds passed every frozen world-level
transition condition:

1. clean restart continuity;
2. grounded native-tool learning from actual effects;
3. unseen target/tool C affordance discovery;
4. candidate-authored note + executable skill and post-restart reuse;
5. observed stale A/B contradiction + recovery + artifact repair;
6. raw effect integrity;
7. boundedness and user-mode isolation.

Development probe rates:

| Arm | E available | E unavailable |
|---|---:|---:|
| BOTH | 1.0000 | 1.0000 |
| PHI_ONLY | 1.0000 | 1.0000 |
| E_ONLY | 1.0000 | 0.4375 |
| NEITHER | 0.3750 | 0.4375 |

Frozen phi-beyond-retrieval contrast:

- PHI_ONLY − E_ONLY, E-unavailable:
  - mean **+0.5625**
  - lower95 **+0.3125**
  - upper95 **+0.8125**
  - frozen requirement lower95 > +0.20: **PASS**

Combined-vs-null:

- BOTH − NEITHER across all Session-4 probes:
  - mean **+0.59375**
  - lower95 **+0.50**
  - upper95 **+0.6875**
  - frozen requirement lower95 > +0.15: **PASS**

All frozen development criteria passed, therefore the precommitted held-out
confirmation became eligible.

## 5. V3 held-out confirmation reservation #25

Fresh held-out manifest:

`runs/whole005-local-v3-2026-09-29/confirm-v3/manifest.json`

Manifest SHA-256:

`666f1e913f705b5768818536be47c7f1a61dc7ec31327ac1d7168731e9217f22`

Ordered world-seed commitment:

`7ccae84814a8958c1c1594961d7d56b4f1ed0a4dd433a4bb7e4ee6d070d5ae10`

Reservation ID:

`cea44bd2fb31215a127886d2483fc97b`

Runner summary SHA-256:

`2457ad662b9d1581bf136a95b389c6a5e0c45d10230ecdb1e80909ea190c00a0`

Independent verdict SHA-256:

`5ad3bb9f452d023dd7e155535ad2c32f245dd182657d46ee3b57db00041b1951`

Independent verdict:

# **SUPPORT**

All **32 / 32** fresh held-out worlds passed all seven integrated transition
conditions.

## 6. Held-out causal results

### A. Phi beyond retrieval

On E-unavailable one-shot probes:

- BOTH first-choice success: **1.0000**
- PHI_ONLY first-choice success: **1.0000**
- E_ONLY first-choice success: **0.21875**
- NEITHER first-choice success: **0.21875**

Paired world-bootstrap PHI_ONLY − E_ONLY:

- mean: **+0.78125**
- lower95: **+0.625**
- upper95: **+0.90625**

Frozen requirements:

- BOTH >= 0.75: **PASS**
- PHI_ONLY >= 0.75: **PASS**
- E_ONLY <= 0.50: **PASS**
- NEITHER <= 0.50: **PASS**
- lower95(PHI_ONLY − E_ONLY) > +0.20: **PASS**

This is the decisive local evidence that experience-dependent phi changes a
future first action when the relevant external episode/artifact is unavailable.

### B. Strong E-only retrieval baseline

On E-available probes:

- BOTH success: **1.0000**
- E_ONLY success: **1.0000**

Frozen requirements:

- E_ONLY >= 0.80: **PASS**
- BOTH − E_ONLY <= 0.10: **PASS**

Thus the retrieval-only control remained strong and was not intentionally
crippled.

### C. Combined versus null

Across all Session-4 one-shot probes:

- BOTH success: **1.0000**
- NEITHER success: **0.296875**

Paired world-bootstrap BOTH − NEITHER:

- mean: **+0.703125**
- lower95: **+0.625**
- upper95: **+0.796875**

Frozen requirements:

- BOTH >= 0.85: **PASS**
- mean difference >= +0.30: **PASS**
- lower95 > +0.15: **PASS**

No E+phi synergy threshold was required.

## 7. Integrated mechanism demonstrated

Within the tested synthetic lifecycle, a single fixed candidate completed the
following chain under one bounded state architecture:

```text
raw PTY action
    -> independently observed physical/filesystem effect
    -> bounded experience update in phi
    -> candidate-authored note / skill externalization in E
    -> clean process death
    -> owner restoration of phi + persistent E
    -> post-restart skill reuse
    -> unseen affordance discovery from actual effects
    -> hidden tool-mapping reversal
    -> observed stale failure
    -> candidate repair / retirement of stale artifact
    -> matched one-shot BOTH / E_ONLY / PHI_ONLY / NEITHER probes
```

The candidate did not receive:

- private tool→effect mappings;
- evaluator correctness labels;
- world seeds/indices;
- probe arm labels;
- hidden filesystem diffs;
- stale-change notification;
- target-specific tool hints.

Candidate-visible environment interaction crossed the raw bounded W/R/V/S/K
bridge and a separate isolated workspace PTY process.

## 8. What this supports

WHOLE-005 v3 supports a narrow but important claim:

> In this synthetic bounded workspace family, one restartable candidate can
> integrate persistent plastic state and retrievable external state across
> real isolated action/effect traces, with independently verified causal roles
> for both channels and with candidate-originated skill externalization and
> stale-artifact repair.

It also closes the main local integration gap left by the earlier separate
PTY/SK/WHOLE mechanisms.

## 9. What this does not support

This result does **not** establish:

- subjective curiosity, desire, boredom, awareness or consciousness;
- real-world personal identity;
- unrestricted shell competence;
- open-ended semantic autonomy;
- a learned general updater;
- safe access to real user files, credentials or network services;
- host/deployment-level safety;
- arbitrary world-generator transfer;
- 7–30 calendar-day continuity;
- Foundation-wide completion.

The isolation claim remains user-mode synthetic isolation only.

## 10. Next eligible frontier

The frozen protocol explicitly allowed the next step only after held-out
WHOLE-005 SUPPORT.

That condition is now satisfied.

The next eligible experiment is therefore a **separately preregistered,
real-elapsed seven-calendar-day offline synthetic lifetime**.

It must preserve:

- bounded x / phi / E;
- scheduled clean restarts;
- changing and stale affordances;
- negative outcomes;
- candidate-authored externalization;
- independent effect observation;
- owner-held persistent state;
- raw/bounded environment interaction;
- explicit fail-closed safety/resource boundaries;
- real calendar chronology.

Synthetic ticks must not be substituted for elapsed calendar time.

No such seven-day result exists yet.
