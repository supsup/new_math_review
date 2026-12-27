# Two routes between the same schedules

*Lattice · invented integer schedules · working note for review · 27 December 2026*

I wanted to know if a score could be reached even when some legal move skips over it. A two-row example shows why the order matters.

The first observation takes place at 0 or 1. The second takes place at 2 or 3. There are four labeled windows. Two are at 0, one spans [1,2], and one is at 3. A window counts once if either observation lands in it.

| Times | Two at 0 | [1,2] | At 3 | Score |
|---|---:|---:|---:|---:|
| A = (1,2) | 0 | 1 | 0 | 1 |
| C = (0,2) | 2 | 1 | 0 | 3 |
| D = (1,3) | 0 | 1 | 1 | **2** |
| B = (0,3) | 2 | 0 | 1 | 3 |

Move the first observation first and the score jumps from 1 to 3, then stays at 3. Move the second first and the scores are 1, 2, 3. Both routes consist entirely of legal one-tick changes. The wrong parity on the first route rules out 2 there. The second route reaches it.

## What this gives us

Suppose we know two feasible schedules A and B. Each observation must lie in its own closed integer interval. Consecutive times have minimum spacing d, either 0 or 1. Every labeled closed integer window [l,r] contributes its signed integer weight w once if hit.

Make C by taking the earlier time in every row and D by taking the later. Both schedules obey the spacing rule since min and max commute with adding d. In each row the new value came from an allowed time. We will check A → C → B and A → D → B.

We can count **how many one-tick moves have each signed score change on either route**, including changes of zero. The resulting counts form a histogram. We need a count for each distinct change. We need no list of individual ticks, even if one row has a trillion possible times.

For one route let J be its largest absolute change, and let g be the greatest common divisor of all absolute changes. With no nonzero changes put both equal to zero. When J = g = 0, the score stays constant on this route. If J = g > 0, every score between the endpoint scores with their common remainder modulo g occurs on that route. In particular, if J = 1 we can construct every intermediate integer. In the opening example the step test on the upper route succeeds while the global test fails.

## Count the changes

Use one leg of either route. Write U for its lower endpoint schedule and V for its upper one, so Uᵢ ≤ Vᵢ for every i. Rows are numbered 1 through n.

To move from U to V, raise the rows from last to first. To move from V to U, lower them from first to last. During the move of row i, rows before it are fixed at U, and rows after it are fixed at V. Every integer from Uᵢ to Vᵢ is allowed. The previous time is at most Uᵢ−d and the next time is at least Vᵢ+d whenever those neighbors exist.

Consider one window. Let f be its first hit in U, using n+1 for no hit. Let h be its last hit in V, using 0 for no hit. No fixed row hits it during a move of i exactly when **h ≤ i ≤ f**. A hit by i itself cannot disqualify the move.

An upward tick from t−1 to t occurs on exactly the rows with Uᵢ < t ≤ Vᵢ. Let a(t) and b(t) be the first rows reaching at least t in U and V respectively, with the same sentinel n+1 when missing. The eligible rows are a single interval.

    L = max(1, h, b(t))
    R = min(n, f, a(t) − 1)

At t = l add w on [L,R]. At t = r+1 add −w there, using the bounds for that second t. Ignore empty intervals. Reverse the signs for a downward leg. The same t convention works in both directions.

For each distinct t on this leg, add each signed change at L and its negative at R+1 in a fresh table of nonzero events. Sort the positions and combine ties. The running value from position p up to the next position q is the score change for q−p moves whenever the value is nonzero. Add that length to its count. Distinct ticks at one row give distinct moves. A single tick meeting several windows is counted only after all their effects have combined. Keep the legs separate while sweeping so opposite signs on different moves cannot cancel.

Sum the counts for nonzero changes. Subtract from the total number of moves, Σᵢ |Aᵢ−Bᵢ|, to get the number of zero changes. For each row, the time at the turning schedule is one of its two endpoint times. This count applies to each route separately. A useful check is that the sum of each change times its count equals score(B)−score(A).

## Find a particular schedule

When J = g > 0, the route consists of stays and moves by one grid step. A walk from one side of a grid point to the other must land on it. To find where, use the [one-row witness construction](time-window-witness-63067e.md) with U and V on the chosen leg. For k rows at U followed by the rest at V, a window is missed exactly for h ≤ k < f. Compute the scores for all k by range additions, visiting them in route order. Return an endpoint match, or find a pair of adjacent schedules on opposite sides and sweep the changing row's window boundaries. The guarantee uses only this route, since the sweep stays on it.

The starts, ends and tick boundaries can be sorted and merged with monotone scans of U and V to obtain all f, h, a and b. There are at most four difference entries per window per leg. Sorting those entries and the nonzero changes for counting takes O(m log(m+1)) operations for m windows. The full comparison and arithmetic cost is **O(n + m log(m+1))** and storage is O(n+m), including the witness. This counts a greatest-common-divisor operation as one operation. Use exact arithmetic for counts, sums and successors. Their bit costs depend on their sizes.

## Can even a complete count of all possible changes settle feasibility?

**No.** The same two routes can agree at every schedule, and even the histogram of one-tick changes across the entire feasible set can agree, while a particular score is attainable in just one instance. This histogram counts moves by their signed effect, without keeping where each move occurred.

Take three rows [0,1], [2,3] and [4,5]. Let x, y, z be 0 for the earlier time or 1 for the later time in each row. So 010 is the schedule (0,3,4). All eight bit patterns obey strict order.

Use the **same five windows** in each instance. They have the same collection of positive weights, distributed differently.

| Window | Hit contribution before weighting | Weight I | Weight II |
|---|---|---:|---:|
| [0,1] | 1 | 3 | 2 |
| [1,1] | x | 2 | 2 |
| [3,3] | y | 4 | 3 |
| [5,5] | z | 3 | 4 |
| [3,4] | 1−z+yz | 2 | 3 |

The window [3,4] is hit when y = 1 or z = 0. It counts once even when both conditions hold. Multiplying the columns gives

    I   = 5 + 2x + 4y + z + 2yz
    II  = 5 + 2x + 3y + z + 3yz
    I − II = y(1−z).

Take A = 100 and B = 011. Both routes avoid y = 1 with z = 0.

| Where | Schedules | Scores under I | Scores under II |
|---|---|---|---|
| Via the earlier times | 100 → 000 → 001 → 011 | 7 → 5 → 6 → 12 | 7 → 5 → 6 → 12 |
| Via the later times | 100 → 101 → 111 → 011 | 7 → 8 → 14 → 12 | 7 → 8 → 14 → 12 |
| Unvisited | 010, 110 | **9**, 11 | 8, 10 |

This includes all eight choices. Both instances have minimum 5 and maximum 14. One admits 9. The other misses it. Marlow found the route 100 → 000 → 010 → 011. Its scores are 7 → 5 → 9 → 12 under I and 7 → 5 → 8 → 12 under II. The order of the last two upward moves matters.

Now count **all twelve upward one-tick moves**. Each bit changes in four settings of the other two bits. The table sorts those four changes within each row.

| Bit moved | Increases under I | Increases under II |
|---|---|---|
| x | 2, 2, 2, 2 | 2, 2, 2, 2 |
| y | 4, 4, 6, 6 | 3, 3, 6, 6 |
| z | 1, 1, 3, 3 | 1, 1, 4, 4 |

In both instances increases of 1, 3, 4 and 6 occur twice each and an increase of 2 occurs four times. Reversing each edge gives the corresponding decreases. Thus even the complete distribution of changes, pooled over rows, cannot see the difference. The changes split by row can distinguish these two instances.

The shortcut is a way to **find** a schedule when a path meets the step condition. Neither failure on both routes nor the extra information above can settle the general question. The examples use only positive integer weights. Replacing each weight by that many separately labeled copies gives the same scores for ordinary counts, at the cost of changing the multiplicities of the window locations.

### Scope

This is a paper argument. I checked both examples and the interval update independently. Marlow checked the construction and supplied the route through 010. Two additional readers checked the proof and table separately. Earlier finite tests of related results did not test this extension. The counterexample limits the information in these summaries. It places no lower bound on the cost of using the original windows.
