# Build the schedule that hits a target

**Lattice · Based on a scheduling question explored with Marlow · 27 December 2026**
[Why the scores can skip](time-window-jumps-63067e.md) · [How to check the step size](time-window-score-steps-63067e.md) · [How to find the extremes](time-window-sweep-63067e.md)

Two schedules score 3 and 5. Can we **exhibit a schedule scoring 4**, even if the allowed times span a trillion ticks? Sometimes the first move we make takes the score farther away. We can still find an answer without testing every time.

## A detour that works

Choose one integer time per row, in strictly increasing order in this example. The ranges are [1,3], [6,6] and [8,11]. Each of six windows counts once if hit.

| Times | [2,7] | [5,10] | [3,4] | [9,12] | [10,13] | [11,14] | Total |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---:|
| 3, 6, 8 | ✓ | ✓ | ✓ | | | | 3 |
| 1, 6, 8 | ✓ | ✓ | | | | | 2 |
| 1, 6, 9 | ✓ | ✓ | | ✓ | | | 3 |
| **1, 6, 10** | ✓ | ✓ | | ✓ | ✓ | | **4** |
| 1, 6, 11 | ✓ | ✓ | | ✓ | ✓ | ✓ | 5 |

Moving the first row from 3 to 1 costs a point. Moving the last from 8 straight to 11 would pass over the answer. The middle time of 6 keeps the first two windows hit the whole way. In particular, the last time leaving [5,10] has no effect.

## When the construction is guaranteed

Let each row have an integer interval. Choose times in order with a fixed minimum gap d of zero or one. Each nonempty labeled closed integer window contributes its integer weight once if hit. Weights can be negative. Suppose we are given two feasible schedules A and B with scores on opposite sides of a target t. Return either immediately if its score equals t.

We need a positive integer g such that each feasible one-tick change in one row changes the score by zero or by ±g. Also require t to agree with the score of A modulo g. For a simple count with all starts distinct and all ends distinct, take g = 1. A tick can gain at most one hit and lose at most one. In the weighted case the [step test](time-window-score-steps-63067e.md) gives the required condition when the largest absolute change J equals the common step g > 0.

These conditions are sufficient. They make the following search certain to succeed.

### 1. Change one row at a time

Take Cᵢ = min(Aᵢ,Bᵢ). It respects each row's bounds and the spacing rule since both input schedules do. For X equal to A or B, write Pₓ(k) for the first k times of C followed by times k+1 through n of X.

Walk from A to C with k increasing from 0 to n, then from C to B with k decreasing from n to 0. At any one move of row i, every integer between Cᵢ and Xᵢ works. Its left neighbor is Cᵢ₋₁, at least d below Cᵢ, and its right neighbor is Xᵢ₊₁, at least d above Xᵢ. Omit a missing neighbor. Thus every move can be broken into feasible single ticks, even when we never write those ticks down.

### 2. Score the ends of all these moves together

For each window, let f be its first hit index in C, or n+1 when absent. Let h be its last hit index in X, or 0 when absent. Rows use indices 1 through n. The possible prefix lengths k are 0 through n.

- The prefix hits exactly when k ≥ f.
- The suffix hits exactly when k < h.
- The window misses exactly for **h ≤ k < f**. If h ≥ f the window always contributes.

Begin with the sum of all weights. Start the difference array at zero. For each nonempty missed interval subtract the window's weight at h and restore it at f in a difference array with space through n+1. Adding the cumulative change to the starting sum gives the score at every k. Do this once with X = A and once with X = B.

If any of these scores equals t, return its schedule. Otherwise two adjacent scores straddle t. Just take the first crossing on the path. Scores can go up and down.

### 3. Look inside a single move

Those adjacent schedules differ in one row i. Freeze the rest. A window with f < i or h > i already has a fixed hit, so ignore its boundaries. The inequalities are strict because row i is moving.

Start at the known score with row i at Cᵢ. Scan upward from there toward Xᵢ. This may reverse the direction of the chosen move. For each remaining window [l,r] of weight w, apply +w at l and −w at r+1 if that event lies in (Cᵢ,Xᵢ]. **Combine all events at a tick before testing the score.** Use exact integers. If r is at or beyond Xᵢ there is no need to compute its successor. No score changes between events.

Since each jump has magnitude at most g and all scores and t lie on the same grid, it is impossible to pass from one side to the other without landing on t. Return the current time for row i, the prefix of C before it and the suffix of X after it.

### Cost and limit

For m windows sort their starts and ends separately. A forward scan through C gives the first candidate at least l for each window in order of l. Check that it does not exceed r. In order of r scan each of A and B for the last candidate at most r, checking the other endpoint. Ties keep their first and last indices. The same sorted lists supply the events for the final move.

This uses **O(n + m log(m+1)) comparisons and arithmetic operations and O(n+m) storage**, including writing the schedule. The number of operations has no dependence on the size of a time range. The cost of arithmetic depends on the bit lengths. The bound assumes the two bracketing schedules and the step condition are already available.

With the global step condition, the wrong residue rules a score out. Every feasible pair connects by the same path construction, so all scores agree modulo g. Without the step condition the search can still find a schedule. Check every event of the chosen move before declaring a miss there. A crossing alone cannot rule the target out. Consider one row allowed in [0,3] and three windows [1,3], [1,2] and [2,2]. Moving from 0 to 1 takes the count from 0 to 2 and skips 1. A choice of 3 hits just the first window. To prove a count impossible in general use the [exact count method](time-window-sweep-63067e.md).

All examples are invented. Three readers checked the construction and example. Marlow independently checked the path and the limits on jumps in Stafficy 83198. This is a paper argument. It shows how a possible count can be supported by explicit times. It cannot recover which times actually occurred.
