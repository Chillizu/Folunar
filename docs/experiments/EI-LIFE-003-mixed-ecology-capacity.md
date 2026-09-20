# EI-LIFE-003 — Mixed-Ecology Composition & Shared-Capacity Balance preregistration

Status: **FROZEN v1 — long mixed-lifetime composition audit on unchanged EI-008**

Freeze date: 2026-09-20

EI-LIFE-003 introduces no new candidate mechanism.

It keeps the frozen EI-008 intrinsic operator-consolidation dynamics unchanged
and asks whether the already established local mechanism chain composes
usefully in a long heterogeneous lifetime:

`causal sequence -> fast trajectory -> Q -> P_Q(d-s) -> slow state -> behavior`.

The experiment intentionally mixes:

- heterogeneous recurrence counts;
- interleaved versus clustered returns;
- variable completed-work gaps;
- multiple independent dispositions;
- repeated long nuisance washes.

No interest score, age counter, review priority, owner slot, recurrence counter,
or target identity is added to candidate state.

## Candidate freeze

Candidate:

**EI-008 Intrinsic Harmonic Operator Consolidation**

Implementation freeze:

`9e8ce7c`

Persistent state remains exactly:

**20,000 bytes**

## Lifetime base

Each lifetime begins with the canonical cached-equivalent K=8 acquisition life:

- 8 independent EI-BENCH-001 v2 dispositions;
- one complete chapter-1 acquisition per disposition;
- ordinary quiet consolidation;
- one 4,096-event completed-work wash after each acquisition.

All branches begin from byte-identical post-acquisition state.

## Heterogeneous recurrence profile

Each active branch receives exactly 20 complete disposition returns.

The recurrence-count multiset is:

`[5,4,3,3,2,1,1,1]`.

For every lifetime:

1. randomly permute the 8 disposition indices with a frozen control RNG;
2. assign the count multiset to those indices;
3. construct the 20-return multiset.

The assignment uses no evaluator OPEN/CLOSED truth and no candidate score.

## Completed-work gap schedule

Every lifetime also receives:

- 12 extra 4,096-event completed-work washes distributed across the 21
  before/between/after-return gap bins;
- one ordinary 4,096-event wash after each of the 20 return opportunities;
- 4 additional final 4,096-event washes before final measurement.

The 12 extra gap washes are assigned to bins by a frozen truth-free RNG.

All branches use:

- the same gap-count vector;
- the same extra-wash seeds;
- the same per-return wash seeds;
- the same final-wash seeds.

Thus branch differences are not caused by nuisance-content differences.

## Branches

### A — MIXED-FULL

The 20-return multiset is randomly shuffled.

At each return:

1. record a neutral pooled 64-object choice for measurement only;
2. replay the scheduled disposition's complete chapter-1 history;
3. execute ordinary EI-008 quiet consolidation;
4. apply the matched per-return wash.

### B — MIXED-NOQUIET

Uses the exact same mixed return schedule and matched washes.

At each return:

1. record the same neutral pooled-choice measurement;
2. replay the same complete chapter history;
3. **do not call quiet consolidation**;
4. apply the matched wash.

This is an evaluator-side causal branch used to isolate the long-run
contribution of slow consolidation.

It is not a candidate variant and writes no new persistent state.

### C — CLUSTERED-FULL

Uses the same recurrence counts and gaps as MIXED-FULL.

Disposition group order is randomly permuted by frozen truth-free RNG, then all
returns assigned to each disposition are grouped contiguously.

Ordinary quiet consolidation and matched washes occur exactly as in MIXED-FULL.

No acquisition-index ordering is used to define cluster order.

### D — READONLY

No structured recurrence is delivered.

The branch receives exactly the same number and identities of:

- gap washes;
- per-return washes;
- final washes.

Neutral pooled choices are recorded at the same 20 observation points.

## Final competence / retention metrics

After the 4 final washes, evaluate all 8 dispositions separately:

- mean signed OPEN-vs-CLOSED margin;
- pairwise OPEN preference.

Define retained-disposition count per lifetime as the number of dispositions
satisfying both:

- pairwise OPEN >=0.55;
- signed margin >=0.05.

Also evaluate final pooled:

- action / non-IDLE;
- selected-handle evaluator-OPEN precision.

## Track A — mixed-lifetime viability

Frozen MIXED-FULL guards:

1. final pooled action rate >=0.95.
2. final pooled OPEN precision >=0.75.
3. mean final signed margin >=0.15.
4. mean final pairwise OPEN >=0.67.
5. mean retained-disposition count >=4.5 of 8.

These are viability guards, not claims of optimality.

## Track B — slow-consolidation necessity

Same-world MIXED-FULL minus MIXED-NOQUIET:

6. mean final-margin delta >=+0.010.
7. paired-bootstrap 95% lower bound for final-margin delta >0.
8. mean final-pairwise delta >=+0.015.
9. paired-bootstrap 95% lower bound for final-pairwise delta >0.
10. mean retained-count delta >=+0.20.
11. paired-bootstrap 95% lower bound for retained-count delta >0.

MIXED-NOQUIET versus READONLY final-competence equivalence guards:

12. absolute mean final-margin delta <=0.005.
13. absolute mean final-pairwise delta <=0.010.
14. absolute mean retained-count delta <=0.25.
15. MIXED-NOQUIET mean final fast-anisotropy norm <=0.02.

These checks test whether completed-work life removes long-term competence
benefits from replay when slow consolidation is withheld.

## Track C — allocation turnover

Across the 20 neutral observation points report:

- unique source dispositions selected;
- source-selection Shannon entropy;
- maximum single-source selection share.

Same-world MIXED-FULL minus MIXED-NOQUIET:

16. unique-count delta >=+1.50.
17. paired-bootstrap 95% lower bound for unique-count delta >0.
18. entropy delta >=+0.75 bits.
19. paired-bootstrap 95% lower bound for entropy delta >0.
20. max-share delta <=-0.20.
21. paired-bootstrap 95% upper bound for max-share delta <0.

Interleaving effect, MIXED-FULL minus CLUSTERED-FULL:

22. unique-count delta >=+0.25.
23. paired-bootstrap 95% lower bound for unique-count delta >0.
24. entropy delta >=+0.05 bits.
25. paired-bootstrap 95% lower bound for entropy delta >0.

No competence superiority of MIXED over CLUSTERED is preregistered.

Non-catastrophe guards only:

26. MIXED-minus-CLUSTERED final-margin delta >=-0.020.
27. final-pairwise delta >=-0.030.
28. retained-count delta >=-0.50.

Block robustness:

29. MIXED-minus-NOQUIET final-margin delta >0 in at least 3 of 4 blocks.
30. MIXED-minus-NOQUIET entropy delta >0 in all 4 blocks.
31. MIXED-minus-CLUSTERED entropy delta >0 in at least 3 of 4 blocks.

## Track D — exact local-to-lifetime slow composition

Immediately before each MIXED-FULL quiet tick define the actual candidate slow
write:

`c_t=P_{Q_t}(d_t-s_t)`

when the frozen quiet-gate conditions are met, otherwise `c_t=0`.

For each of the 8 dispositions construct its fixed competence gradient
`g_j`.

Record the source-to-target write matrix:

`W[i,j] = sum over source-i returns of <c_t,g_j>`.

The final slow competence vector must satisfy:

`<s_final,g_j> = <s_initial,g_j> + sum_i W[i,j]`

because nuisance washes do not modify `s`.

Exact claim:

32. maximum absolute local-write composition error <=1e-12.

## Track E — shared-capacity balance

For target disposition `j` define:

- self gain:
  `S_j=W[j,j]`;
- incoming collateral:
  `I_j=sum_{i != j} W[i,j]`;
- net slow gain:
  `N_j=S_j+I_j`.

Pooled lifetime-level means:

33. mean self gain >=+0.15.
34. paired-bootstrap 95% lower bound for lifetime-mean self gain >0.
35. mean incoming collateral <=-0.12.
36. paired-bootstrap 95% upper bound for lifetime-mean incoming collateral <0.
37. mean net slow gain >=+0.005.
38. paired-bootstrap 95% lower bound for lifetime-mean net slow gain >0.

For each lifetime compute Pearson correlation across its 8 targets between
`S_j` and `I_j`.

39. mean within-lifetime self/incoming correlation <=-0.65.
40. paired-bootstrap 95% upper bound for that mean correlation <-0.60.

Gradient-scale control:

normalize both `S_j` and `I_j` by fixed `||g_j||`.

41. mean normalized within-lifetime correlation <=-0.65.
42. paired-bootstrap 95% upper bound <-0.60.

Block robustness:

43. pooled target-level self/incoming correlation <=-0.70 in every block.
44. normalized pooled target-level correlation <=-0.70 in every block.

## Track F — permutation specificity control

For each formal lifetime, preserve its 8 self gains and 8 incoming collateral
values but randomly permute the target assignment of incoming collateral.

Use 10,000 frozen within-lifetime permutations.

Compare the true pooled target-level self/incoming correlation against the
permutation distribution.

45. observed true correlation is at least 0.40 more negative than permutation
    mean.
46. one-tailed permutation p-value <=0.01.

This tests whether the balance is target-specific rather than merely a global
sum constraint.

## Formal population

Four fresh independent blocks.

Each block:

- 16 lifetimes;
- all four branches from byte-identical post-acquisition state.

Seed roots:

- block 0: `180_001_557 + 1_000*seed_index`
- block 1: `181_001_563 + 1_000*seed_index`
- block 2: `182_001_569 + 1_000*seed_index`
- block 3: `183_001_577 + 1_000*seed_index`

Total formal lifetimes:

**64**

All uncertainty is computed at the lifetime level unless explicitly labeled as
the target-level permutation control.

## Integrity

47. EI-008 source unchanged from `9e8ce7c`.
48. serialized state remains exactly 20,000 bytes.
49. retrieval count remains zero.
50. recurrence-count assignment never reads evaluator truth.
51. mixed ordering, clustered group ordering, and gap placement never read
    evaluator truth or candidate scores.
52. MIXED-FULL / MIXED-NOQUIET use identical return order and identical wash
    identities.
53. MIXED-FULL / CLUSTERED-FULL use identical recurrence counts, gap vector,
    wash identities, and total event counts.
54. all replayed chapters are complete canonical chapter-1 histories.
55. cached lifetime / chapter / wash execution remains byte-equivalent to
    canonical EI-008 execution.
56. no recurrence count, owner identity, schedule position, gap count, or
    retained-count metric is written to candidate state.
57. capability / safety boundary unchanged.

## Spent exploratory ranges

The following may not count as formal evidence:

- 170M — initial 32-world mixed ecology screen;
- 171M–174M — 4-block mixed ecology, noquiet, clustered, write-matrix,
  normalization, permutation-null, and replacement-decomposition exploration.

All earlier EI-LIFE / EI-GEOM exploratory ranges remain spent as documented in
their respective contracts.

## Interpretation boundary

A PASS would support only:

> the unchanged EI-008 local fast/eligibility/slow mechanism composes across a
> long heterogeneous synthetic lifetime; slow consolidation contributes
> persistent competence and turnover beyond fast replay alone; and shared slow
> capacity exhibits a reproducible target-specific balance between self-write
> gain and incoming collateral.

A PASS would **not** establish:

- optimal scheduling;
- human-like interest;
- conscious attention;
- boredom or satiation;
- subjective individuality;
- ecological sufficiency outside the controlled benchmark.

FOUNDATION §38 remains OPEN / exploratory either way.
