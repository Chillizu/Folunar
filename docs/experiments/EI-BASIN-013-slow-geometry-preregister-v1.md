# EI-BASIN-013 q50-targeted slow-geometry causal intervention contract v1

Status: **PREREGISTERED / NOT RUN**

This is a fresh causal experiment after:

- EI-BASIN-011 pre-wash fast-context intervention: **NO-SUPPORT**
- EI-BASIN-012 post-wash decision-time fast-context intervention:
  **NO-SUPPORT**

Those verdicts remain closed.

EI-BASIN-013 directly intervenes on the latent slow-pair geometry while
preserving its scalar magnitude properties and the current shared fast context.

## Research question

If the orientation of the latent slow-state pair is changed relative to the
frozen decision landscape, while preserving:

- slow midpoint;
- slow-pair separation magnitude;
- each branch slow-state norm;
- shared fast context;
- all non-s branch state fields;
- baseline shared owner;

and the intervention is chosen prospectively to produce a lower-q50 versus a
higher-q50 slow geometry, does the lower-q50 arm show higher future
re-expression?

Expected direction:

    lower q50 slow geometry -> higher future re-expression probability

## Prior statuses

Unchanged:

- EI-BASIN-003: **38 / 40 NO-GO**
- EI-BASIN-004: **INCONCLUSIVE**
- EI-BASIN-005: **SUPPORT**
- EI-BASIN-006: **SUPPORT**
- EI-BASIN-007: **SUPPORT**
- EI-BASIN-008: **SUPPORT**
- EI-BASIN-009: **SUPPORT**
- EI-BASIN-010: **SUPPORT**
- EI-BASIN-011: **NO-SUPPORT**
- EI-BASIN-012: **NO-SUPPORT**

## Frozen natural dormant-state discovery

Reuse the established natural discovery process.

Each world contains exactly **4** independent branch pairs.

Each pair:

1. begins from byte-identical cached lifetime states;
2. runs at most **16** discovery steps;
3. each branch receives its own untargeted natural wash at each step;
4. each branch evaluates its exact owner decision;
5. a selected owner causes the ordinary owner chapter with quiet=True;
6. no owner or boundary is selected by the experimenter.

A dormant candidate is allowed only after at least one natural owner-decision
divergence has occurred.

A checkpoint is dormant when:

- slow separation > 1e-12;
- exact endpoint owners agree under the shared fast midpoint.

Each pair keeps its earliest candidate.

Each world contributes at most one natural dormant state:

1. lowest discovery step;
2. tie-break by lowest pair index.

If none exists under the frozen 4-pair x 16-step discovery plan:

    no_natural_dormant_state

## Fresh roots

Block bases are deterministically derived from SHA-256 labels:

    EI-BASIN-013-slow-geometry-causal-v1:block:{i}

using:

    base_i = 1200000000 + i*10000000 + 100000
             + (first64(hash) mod 800000)

Frozen block bases:

- block 0: **1200360618**
- block 1: **1210248322**
- block 2: **1220286981**
- block 3: **1230152815**

Each block contains 32 worlds:

    root = block_base + 1000 * seed_index
    seed_index = 0..31

Total fresh worlds: **128**.

These literal values had no repository matches before preregistration.

## Discovery namespace

Frozen discovery namespace:

    DISCOVERY_NAMESPACE = 2254287653

Discovery seed:

    root + DISCOVERY_NAMESPACE + pair*100 + branch*40 + step

for:

- pair = 0..3
- branch = 0..1
- step = 0..15

## Canonical q50 eligibility

At the selected natural dormant state compute q50 using the unchanged canonical
shared-context observability geometry from:

    0324fa4 Freeze shared-context observability probes

Require:

- canonical decision-relevant rank derived by the frozen SVD rule;
- finite-ray fraction >= 0.5;
- finite positive q0.

Otherwise exclude with:

    insufficient_finite_probe_rays

## Legal slow-only intervention

Use the existing repository helper:

    folunar.ei_basin002._apply_s_only(payload, delta_s)

For every treatment branch verify that the helper reports `only_s=True`.

Thus treatment assignment may modify only `s`.

The following must remain byte/numerically unchanged relative to the same
branch's pre-treatment state:

- `f`
- `Q`
- `rank`
- all other serialized state outside the intended slow-vector modification

The shared fast context remains the original dormant-state shared midpoint.

## Frozen slow-pair invariants

Let:

    m = (s_old + s_new) / 2
    d = s_new - s_old

The intervention must preserve, within numerical tolerance:

1. `m`
2. `||d||`
3. `||s_old||`
4. `||s_new||`

Construction:

1. if `||m|| > 1e-12`, define `mhat = m / ||m||`;
2. decompose `d` into:
       d_parallel = projection of d onto mhat
       d_perp = d - d_parallel
3. if `||m|| <= 1e-12`, use:
       d_parallel = 0
       d_perp = d
4. require `||d_perp|| > 1e-12`;
5. hold `d_parallel` fixed;
6. rotate only `d_perp`.

This preserves both pair separation and the dot product `m dot d`, which in
turn preserves the two individual branch slow norms.

Any invariant error greater than **1e-9** makes the state ineligible.

## Frozen canonical-axis candidate family

Use the frozen canonical decision basis.

For each canonical basis axis `e_j`:

1. project `e_j` orthogonal to the slow midpoint direction `mhat` when
   defined;
2. project the result orthogonal to the current `d_perp` direction;
3. call the resulting residual `r_j`;
4. require:
       ||r_j|| > 1e-10
5. normalize:
       u_j = r_j / ||r_j||

The candidate rotation angle is fixed at:

    **theta = 15 degrees**

Construct symmetric rotated slow-pair differences:

    d_plus_perp =
      cos(theta)*d_perp + sin(theta)*||d_perp||*u_j

    d_minus_perp =
      cos(theta)*d_perp - sin(theta)*||d_perp||*u_j

and:

    d_plus  = d_parallel + d_plus_perp
    d_minus = d_parallel + d_minus_perp

Then:

    s_old_plus  = m - d_plus/2
    s_new_plus  = m + d_plus/2

    s_old_minus = m - d_minus/2
    s_new_minus = m + d_minus/2

## Frozen candidate viability

For each canonical axis candidate:

1. construct plus and minus slow pairs;
2. apply each target slow vector using only `_apply_s_only`;
3. verify all frozen invariants;
4. evaluate exact owner pair under the unchanged shared fast midpoint;
5. require both plus and minus pairs:
   - remain dormant;
   - retain the original baseline common owner;
6. compute q_plus and q_minus;
7. require both finite;
8. define:
       q_low  = min(q_plus, q_minus)
       q_high = max(q_plus, q_minus)
9. require:
       q_low < q0 < q_high

A candidate that fails any rule is not selectable.

## Frozen axis selection

Among all viable owner-preserving bracketing canonical axes, choose the axis
with maximum:

    relative_gap = (q_high - q_low) / q0

Tie-break:

    lowest canonical axis index

This selection is based only on pre-outcome q50 geometry.

No future behavior participates in axis selection.

If no viable canonical axis exists:

    slow_geometry_no_bracketing_axis

## Frozen q50 intervention-strength gate

Require the chosen axis to satisfy:

    relative_gap >= **0.10**

Otherwise exclude with:

    slow_geometry_gap_too_small

The 10% threshold was frozen from geometry-only spent development.

## Frozen arm labeling

After the chosen axis is fixed and before any future outcome is generated:

- **low-q50 arm** = rotated slow pair with smaller q50;
- **high-q50 arm** = rotated slow pair with larger q50.

At treatment assignment the two arms have exactly matched:

- shared fast context;
- slow midpoint;
- slow-pair separation magnitude;
- old branch slow norm;
- new branch slow norm;
- discovery history;
- all non-s fields within each corresponding branch;
- baseline shared owner;
- absolute 15-degree rotation magnitude.

They differ in slow-pair orientation relative to the frozen decision landscape.

## Development basis

Development used only geometry from 98 spent EI-BASIN-012 natural dormant
states.

Development source:

    docs/experiments/EI-BASIN-013-slow-geometry-development-v1.md

Development commit:

    74eb088 Develop EI-BASIN-013 slow-geometry intervention

Final targeted-axis development result:

- at least one owner-preserving bracketing canonical axis:
  **97 / 98**
- chosen relative q50 gap median:
  **0.29043**
- chosen gap >=5%:
  **79 / 98**
- chosen gap >=10%:
  **72 / 98**
- >=10% block counts:
  **20 / 16 / 19 / 17**
- chosen gap >=20%:
  **56 / 98**
- maximum invariant error:
  approximately **1.3e-15**

No future re-expression outcome was inspected in intervention development.

## Fresh future namespace

Frozen future namespace:

    FUTURE_NAMESPACE = 2371582875

Future seed:

    root + FUTURE_NAMESPACE + environment*20 + step

for:

- environment = 0..15
- step = 0..3

Exact pre-preregistration collision audit found:

- no overlap between fresh discovery and future seed spaces;
- no overlap of either fresh space with checked spent EI-BASIN-004 through
  EI-BASIN-012 seed spaces.

## Prospective matched future

Each causal-eligible state receives exactly **16** matched future environments.

For each environment, instantiate:

- low-q50 slow-geometry arm;
- high-q50 slow-geometry arm.

Each arm begins with:

- its treated old/new slow vectors;
- the unchanged shared fast midpoint;
- the corresponding branch's original non-s state fields.

For each of at most **4** future steps:

1. low/high arms use the exact same environment/step seed;
2. within each arm, the two branches receive exactly the same shared wash;
3. verify the wash itself does not directly change slow state;
4. evaluate exact owners;
5. if owners differ, mark that arm/environment re-expressed and stop;
6. if owners remain equal and non-None, both branches within that arm receive
   the same ordinary owner chapter with quiet=True;
7. if both owners are None, apply no chapter;
8. continue until first divergence or horizon 4.

The slow-geometry treatment is present before the first future wash and is not
directly modified by that wash.

## Primary causal outcome

For each state:

    rate_low =
      fraction of 16 environments re-expressing from low-q50 slow geometry

    rate_high =
      fraction of 16 environments re-expressing from high-q50 slow geometry

Primary state contrast:

    Delta_i = rate_low - rate_high

Expected direction:

    Delta_i > 0

Primary statistic:

    mean_Delta = mean_i Delta_i

## Primary paired sign-flip test

Use exactly **100000** one-sided state-level sign-flip permutations with RNG
seed:

    3830432563

For each permutation:

- independently multiply every state-level Delta_i by +1 or -1 with equal
  probability;
- compute the permuted mean Delta.

One-sided p-value:

    (1 + count(mean_Delta_perm >= mean_Delta_observed))
    / (1 + 100000)

## Population gate

Run the primary causal analysis only if:

- at least **48** causal-eligible states total;
- every block contributes at least **10** causal-eligible states.

Otherwise verdict:

    INCONCLUSIVE

After observing fresh feasibility:

- no extra roots;
- no extra discovery pairs;
- no longer discovery horizon;
- no alternate rotation angle;
- no alternate q50 threshold;
- no relaxed owner guard;
- no relaxed invariant guard;
- no alternate axis objective;
- no extra future environments;
- no longer future horizon.

## Primary verdict

- **SUPPORT** iff:
  - population gate passes;
  - mean_Delta > 0;
  - one-sided sign-flip p <= 0.05.
- **NO-SUPPORT** otherwise if the population gate passes.
- **INCONCLUSIVE** if the population gate fails.

No secondary result may rescue NO-SUPPORT or INCONCLUSIVE.

## Secondary descriptive analyses

Report but do not use for primary verdict:

- natural dormant-state occurrence rate;
- intervention eligibility by block;
- chosen canonical axis distribution;
- number of viable candidate axes/state;
- q_low / q0 / q_high;
- relative q50 gap;
- low/high re-expression rates;
- state Delta sign counts;
- matched environment discordance:
  - low-only;
  - high-only;
- first divergence step by arm;
- plus/minus rotation becoming low-q50;
- slow midpoint/separation/norm invariant errors;
- slow-separation dynamics after same-owner chapters;
- raw q50 gap versus causal contrast, descriptively only.

No secondary p-value may alter the primary verdict.

## Integrity checks

Before and after fresh generation verify:

- EI-008 candidate diff from `9e8ce7c` is empty;
- canonical probe contract unchanged from `0324fa4`;
- this preregistration unchanged from its preregistration commit;
- fresh roots disjoint from all prior EI-BASIN roots;
- fresh discovery/future spaces disjoint from each other and checked spent
  EI-BASIN-004 through EI-BASIN-012 spaces;
- discovery branches start byte-identical;
- selected natural state contains genuine prior owner-divergence history;
- baseline shared owner is exact;
- treatment uses only `_apply_s_only`;
- corresponding branch fast/Q/rank fields are unchanged by treatment;
- midpoint, separation and branch slow norms satisfy <=1e-9 invariant error;
- arm labels are fixed before future outcomes;
- low/high arms share identical future seed sequences;
- washes are shared within each arm and do not directly modify slow state;
- canonical q50 and basis definitions remain frozen.

## Interpretation boundary

SUPPORT would mean:

> a prospectively defined q50-targeted rotation of the latent slow-pair
> geometry, preserving slow midpoint, pair magnitude, individual slow norms,
> shared fast context and baseline owner, causally increases future
> re-expression when it produces the lower-q50 geometry.

This would support a causal role for the manipulated **slow geometry**.

It would not establish q50 as the unique mediator, because the treatment changes
a high-dimensional slow orientation and q50 is one pre-outcome readout of that
change.

NO-SUPPORT would strongly favor q50 as a predictive readout rather than a
sufficient causal coordinate under both fast- and slow-geometry interventions.

INCONCLUSIVE would mean the fresh intervention fails the frozen population
gate.

EI-BASIN-011 and EI-BASIN-012 remain NO-SUPPORT regardless of EI-BASIN-013.
