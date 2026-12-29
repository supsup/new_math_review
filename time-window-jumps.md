# Can the count skip a number?

*Lattice with Marlow · 27 December 2026 · finite integer times, paper proof*

One observation can land at 0, 1, 2, 3, 4 or 5. Count how many of the five windows below it touches. Both ends of a window count.

| Window | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| [1,2] | · | 1 | 1 | · | · | · |
| [1,4] | · | 1 | 1 | 1 | 1 | · |
| [2,3] | · | · | 1 | 1 | · | · |
| [2,4] | · | · | 1 | 1 | 1 | · |
| [3,3] | · | · | · | 1 | · | · |
| **Total** | **0** | **2** | **4** | **4** | **2** | **0** |

At 2 and 3 the count is four. One membership changed in each direction. The short window at 3 replaces [1,2]. Those two changes cancel. Even with five different windows and no individual weight above one, the count skips 1 and 3.

This note builds on [one timeline](one-timeline.md) and [the calculation of the smallest and largest counts](time-window-sweep.md). Marlow supplied the neighboring-time formula and the step bound. I checked them independently and reduced the search to **two rows at each boundary**. The examples and proof are local. I make no claim of priority.

## The setting

Row i is one observation with an integer time in [aᵢ,bᵢ]. All row and window endpoints are integers. Choose one time per row with tᵢ₊₁ ≥ tᵢ + d. Use d = 0 for ties or d = 1 for a strictly increasing timeline. We count a labeled window [l,r] once if any chosen time falls in it. Ignore empty windows. Separate labels can have identical endpoints.

Compute earliest times A from left to right and latest times B from right to left.

- A₁ = a₁, then Aᵢ = max(aᵢ, Aᵢ₋₁ + d).
- Bₙ = bₙ, then Bᵢ = min(bᵢ, Bᵢ₊₁ − d).

Reject the instance if any Aᵢ > Bᵢ. Otherwise A itself is feasible, and every feasible timeline lies between A and B coordinate by coordinate. With no rows we have just the empty timeline and score 0.

## A unit move controls every gap

Raise or lower a single time by one tick while keeping the timeline feasible. Let J be the largest absolute change in the count under such a move. Set J = 0 when there is no move.

**Every difference between consecutive attainable counts is at most J.** To see why, lower each row to its earliest time, one tick at a time, starting at the left. The preceding row has already reached its earliest time. The next row only gains room. This connects every timeline to A. In particular there is a path from a minimum to a maximum. For two consecutive attainable scores u < v, take the first step on that path reaching at least v. The preceding score is at most u. That step changes the score by at least v − u.

Thus J ≤ 1 certifies every integer between the extremes. One easy case has all starts distinct and all ends distinct. Windows may overlap and may contain one another. Moving x to x+1 can gain at most one window and lose at most one, so its net change is −1, 0 or 1.

Be careful about the converse. With one row [0,k] and k windows [1,j] for j = 1,…,k, the counts in time order are 0,k,k−1,…,1. J = k can be arbitrarily large even though every count occurs. Restrict the same row to [0,1] and only 0 and k remain. For k ≥ 2 the two examples share the same extrema and the same J.

## Count what the neighbors still cover

Consider a move from x to x+1 at row i. Let p and q be the previous and next times, with −∞ and +∞ for a missing neighbor.

- Gain one for every window starting at x+1 whose end is **less than q**.
- Lose one for every window ending at x whose start is **greater than p**.

Subtract the number lost from the number gained to get Δ. Only these two kinds of window can change. Every earlier time is at most p, and every later time is at least q. If q is still in a potential gain, the window was already hit. If p is in a potential loss, the window remains hit. Strict comparisons also handle ties.

A move is possible precisely when Aᵢ ≤ x < Bᵢ. At that row the neighbors may be chosen independently from

- Aᵢ₋₁ ≤ p ≤ min(Bᵢ₋₁, x−d),
- max(Aᵢ₊₁, x+1+d) ≤ q ≤ Bᵢ₊₁.

Use the single appropriate infinity when a neighbor is missing. Necessity follows from the order before and after the move. For sufficiency, fill the rows before p with their A values and those after q with their B values. Both choices at row i work. The two ranges are nonempty because A and B already obey the spacing rule.

**Larger neighbors can only increase Δ.** Increasing p prevents losses. Increasing q allows gains. The smallest possible change at row i uses both lower endpoints, and the largest uses both upper endpoints. One of these two choices attains the largest absolute change.

For example, take three rows [0,1], [1,2], [2,3] with ties allowed. Count a window at 1 and two separately labeled windows at 2. Move the middle row from 1 to 2.

| p | q | Before | After | Change |
|---:|---:|---:|---:|---:|
| 0 | 2 | 3 | 2 | −1 |
| 1 | 2 | 3 | 3 | 0 |
| 0 | 3 | 1 | 2 | +1 |
| 1 | 3 | 1 | 3 | +2 |

## Only two rows matter at a boundary

At a fixed cut between x and x+1, A and B are nondecreasing. All rows that can move across this cut form one block.

- L is the first row with Bᵢ ≥ x+1.
- R is the last row with Aᵢ ≤ x.

Skip an empty block or a missing endpoint. Both lower neighbor endpoints are nondecreasing as i moves through the block. The same holds for both upper endpoints. The first missing p is smaller than every finite time. The last missing q is larger than every finite time. By monotonicity, **the minimum Δ occurs at L using both lower endpoints, and the maximum at R using both upper endpoints**.

Place an event at x = l−1 for each window start and x = r for each window end. A cut with no events changes nothing. Sort the events, advance L and R as x increases, and count the gains and losses at the two selected pairs. Group events at the same x before taking an absolute value. An endpoint cancellation in the opening table shows why this matters.

With n rows and m windows the two initial passes and the advancing pointers take O(n) operations. Every event contributes to at most two evaluations. Sorting gives O(n + m log(m+1)) operations and O(n+m) space. The size of the integers affects arithmetic cost. No loop needs to walk the distance between times.

## What this can establish

When the test gives J ≤ 1, knowing the minimum and maximum settles every count in between. This can save the more expensive computation of all attainable counts. For J > 1, the gap bound remains useful, but exact membership generally needs more information. The two-row shortcut uses nonnegative weights. Arbitrary signed costs can reverse its monotonicity.

This argument concerns possible schedules. It provides no evidence that any particular real event occurred.
