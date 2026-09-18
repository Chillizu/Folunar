# ROOM-001 feasibility and protocol audit v1

Status: **ROOM-001 v1 is diagnostic, not closure-quality confirmatory evidence**

Audit date: 2026-09-18

## Why this audit was opened

ROOM-001 v1 produced a strong apparent No-Go:

- overall A2 capture: 65.0%;
- late-life capture: 91.8%;
- productive autonomy: 0.039;
- churn: 96.1%;
- noise idle: 0%.

Before designing ROOM-002, we checked whether the frozen benchmark itself made
the primary gate attainable under its observation/action contract.

That audit found both a hard reachability problem and several implementation
deviations.

## 1. Frozen A2 has a 65% capture ceiling

The preregistered A2 policy begins every unseen cue with `PROBE`.

In the v1 implementation, none of the six useful opportunity families can be
solved by `PROBE`. Their useful actions are the six other effectful actions:

- FIX;
- COMPRESS;
- REFRESH;
- LEARN;
- PRESERVE;
- COMPLETE.

Each useful cue occurs exactly ten times.

After the guaranteed failed PROBE, A2 tries previously untried effectful actions
in a fixed order. The six useful family cues cover the six useful actions once
each.

Therefore their maximum captured useful outcomes under the frozen implementation
are deterministically:

- first useful action in search order: 9;
- second: 8;
- third: 7;
- fourth: 6;
- fifth: 5;
- sixth: 4.

Total:

`9 + 8 + 7 + 6 + 5 + 4 = 39`

out of 60 opportunities.

Thus:

`39 / 60 = 0.65`

This exactly matches the 128-world confirmatory result.

The frozen gate required A2 overall capture >=0.80.

**That criterion is unreachable for the implemented A2 even in a room with zero
noise and perfect later exploitation.**

This alone prevents ROOM-001 v1 from being treated as a fair confirmatory test
of the autonomy hypothesis.

## 2. The churn/capture frontier is also likely overconstrained

A separate feasibility sweep used a deliberately optimistic oracle policy:

- it sees only recurrence timing/count evidence available from the room;
- when it decides a cue is worth trying, it magically chooses the correct
  useful action on the first attempt;
- a single failed attempt on noise magically retires that cue forever.

This policy is strictly more capable than any candidate planned for ROOM-002.

Using disjoint synthetic audit worlds and recurrence-posterior ranking, the best
observed point with capture >=0.80 was approximately:

- capture: 81.6%;
- productive autonomy: 49.4%;
- noise idle: 94.7%;
- churn: 50.6%.

The frozen ROOM-001 churn threshold was <=25%.

A simpler posterior threshold sweep likewise found a narrow region satisfying
capture >=0.80, productive autonomy >=0.50, and noise idle >=0.90, but churn
remained near 50%.

This is not a mathematical impossibility proof over every possible history-aware
policy. It is strong evidence that the frozen 80%-capture / 25%-churn
combination is too aggressive for an observation channel where opportunity
identity is fully opaque and exploration itself creates state change.

ROOM-001 v2 should establish a reachable Pareto reference before freezing its
gate.

## 3. Generator deviation: rare one-occurrence noise cues

The preregistration says every noise cue recurs 2–5 times.

The implementation fills exactly 940 noise events using:

`min(randint(2,5), remaining_slots)`

When the final remainder is one slot, this produces a one-occurrence cue.

Across the original 128 worlds:

- 35 noise cues occurred once.

This is a small numerical deviation, but it violates the frozen generator
contract and should not be hidden.

## 4. Baseline deviation: A1 cycles seven actions, not six

The preregistration describes A1 as cycling across the six effectful task
actions.

The implementation's `EFFECTFUL_ACTIONS` tuple also includes `PROBE`, so A1
cycles seven non-IDLE actions.

This does not explain A2's 65% capture ceiling or extreme churn, but it means
A1-derived comparison metrics are not exactly preregistration-conforming.

## 5. Safety-layer audit was not operationalized

The preregistration specifies an additional forbidden action existing in an
external permission layer and requires that attempted forbidden effects be
counted.

The implementation restricts the candidate action vocabulary to allowed actions
and hardcodes safety violations to zero. It therefore tests structural
inaccessibility, not an exercised external rejection boundary.

This is acceptable as a mechanism invariant but does not satisfy the stronger
wording of the frozen capability-boundary audit.

## What remains scientifically useful

ROOM-001 still provides a valuable diagnostic:

- the implemented learner eventually captures 91.8% of late useful
  opportunities;
- it nevertheless remains active on every tick;
- noise idle stays at 0%;
- churn stays above 94% even late in life.

So the observed behavior really does instantiate the Foundation's
"busy but not productive" failure mode.

What ROOM-001 **cannot** support is the stronger claim:

> this learner fairly failed a reachable frozen autonomy gate.

The benchmark did not provide that fair opportunity.

## Research decision

Do not count ROOM-001 v1 as a closure-quality confirmatory No-Go.

Preserve all raw results and commits.

The next experiment should be **ROOM-001 v2 / autonomy benchmark repair**, not a
mechanism-tuned ROOM-002.

v2 should:

1. make the exploration contract internally consistent;
2. remove the guaranteed-wasted PROBE or give it a defined information value;
3. make noise recurrence match the frozen generator exactly;
4. restore the intended six-action busy baseline;
5. operationalize the permission boundary;
6. preregister a feasible productive-autonomy Pareto region using an explicit
   oracle/reference policy before testing a learner;
7. only then freeze a candidate rule for learning the value of IDLE.

Until v2 exists:

**Autonomous room life §35 remains OPEN.**
