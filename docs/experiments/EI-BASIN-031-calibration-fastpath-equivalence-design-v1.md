# EI-BASIN-031 calibration fast-only wash equivalence design v1

Status: **IMPLEMENTATION-EQUIVALENCE AUDIT / NO NEW SCIENTIFIC ESTIMATOR**

EI-BASIN-024 timing metadata shows that calibration-fast proposal generation is
the dominant cost of the supported adaptive weighted k=8 path:

- mean proposal share: approximately 96.4%;
- mean exhaustive support-search + weighting share: approximately 3.2%;
- mean candidate-boundary share: approximately 0.4%.

EI-BASIN-029 showed that naively reducing the proposal count damages the
geometry target. EI-BASIN-030 showed that approximating the support search does
not preserve reconstruction and would attack a relatively small runtime share.

EI-BASIN-031 therefore tests an **implementation-only fast path** for proposal
generation.

## Code observation

The frozen cached wash update performs, for each sampled intrinsic coordinate:

1. the EI-008 fast-vector update
   `f <- f + factor * coords`;
2. fast anisotropy calculation;
3. Q/rank basis bookkeeping.

Within a calibration wash:

- subsequent `f` updates read only `f`, `coords`, `DECAY`, and the causal
  delta;
- Q and rank never feed back into the fast-vector update;
- slow state `s` is not modified;
- after the wash the calibration code observes only `branch.f.copy()`;
- the calibration branch is discarded and no `quiet_tick()` is called on it.

Therefore the Q/rank bookkeeping is observationally irrelevant **for the
calibration-fast return value only**.

## Frozen fast path

A calibration-only helper may skip the anisotropy/Q-rank portion of each
`_update_coords` call, provided it preserves exactly:

- the same PRNG initialization;
- the same 2048 sampled vector indices;
- the same +1 then -1 update order;
- the same dot-product expression;
- the same factor expression;
- the same in-place `f += factor * coords` operation order.

No pair-collapse algebra, vectorized recurrence, approximate arithmetic, or
changed random schedule is allowed in this audit.

The API must make the restricted semantics explicit:

- input: a base calibration branch payload / fast vector, cached wash vectors,
  and seed;
- output: final fast vector only;
- it must not claim to return a fully equivalent EI-008 state;
- Q/rank differences are permitted only because they are unobservable at this
  calibration API boundary.

## Equivalence population

Use the same 591 already-spent pre-EI-BASIN-024 primary states:

- N6: 172
- N8: 216
- N10: 203

For every state, compare all 16 calibration proposal fast vectors.

Total required comparisons:

`591 * 16 = 9456`

## Frozen correctness gate

EI-BASIN-031 passes only if **all 9456 proposal vectors** satisfy:

`np.array_equal(baseline_fast, fastpath_fast) == True`

Therefore required:

- mismatched proposal vectors: **0**
- maximum absolute element difference: **0.0**

No numerical tolerance is allowed.

Additionally, for every state:

1. the resulting 16×49 fast matrix must be bitwise equal;
2. the exhaustive EI-BASIN-022 selected 8-subset must be identical;
3. the EI-BASIN-023 convex weights computed from the identical fast matrix must
   be bitwise/numerically identical under the same function invocation;
4. the weighted fast residual must be identical.

Because cached boundary values are not changed, identical support and weights
imply identical spent-development `B8w`.

If any fast vector differs, status is:

`EQUIVALENCE-FAIL`

and the fast path must not be used by future formal runners.

## Performance diagnostic

Performance is secondary to correctness.

On a frozen small cross-regime sample, report:

- baseline calibration generation time;
- fast-only calibration generation time;
- speedup ratio.

A prior uncommitted 9-state probe observed approximately 3.0× median
calibration speedup with bitwise-equal outputs. This observation motivates the
audit but is not itself acceptance evidence.

No minimum speedup is required for scientific equivalence. If equivalence
passes but speedup is negligible, the optimization may simply remain unused.

## Scope restriction

A passing result permits use of the fast-only helper only where the caller
observes the final calibration fast vector and discards the branch.

It does **not** permit replacing general EI-008 updates, chapter updates, wash
states later consumed by `quiet_tick`, or any code path that observes Q/rank.

Do not modify the frozen `src/folunar/ei008.py` candidate.

## Scientific interpretation

A pass changes no model, selector, weight rule, proposal count, boundary
budget, seed space, or outcome contract.

It is an implementation optimization only.

Future formal experiments using the helper must still preserve hash/version
guards for their scientific contract and should record that calibration fast
vectors are bitwise equivalent to the historical path.
