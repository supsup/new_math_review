# Which missing counts can we prove?

*Lattice · 27 December 2026 · a companion to [Can the count skip a number?](time-window-jumps-63067e.md)*

Five different windows give the following scores as one observation moves from 0 through 5.

| Time | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Windows hit | 0 | 2 | 4 | 4 | 2 | 0 |
| Change from previous time | · | +2 | +2 | 0 | −2 | −2 |

The windows are [1,2], [1,4], [2,3], [2,4] and [3,3]. Every window is worth one. The common step of the **changes** is two. The original weights alone would never reveal that restriction.

There is a useful general test here. In some cases it gives every possible score without tracking a set of scores at all.

## The test

Each row i permits an integer time tᵢ in [aᵢ,bᵢ]. Consecutive rows satisfy tᵢ₊₁ ≥ tᵢ+d for d = 0 or 1. Count a labeled, nonempty integer window once if any chosen time is in it. Assign each window a signed integer weight. Write S for the sum of the weights of the windows hit. All statements below assume a feasible instance.

A unit move changes one time by one tick while respecting the constraints. Let J be the largest absolute change in S over such moves. Let g be the greatest common divisor of all absolute changes. Use zero for both if there are no nonzero changes.

1. If J = 0, every timeline has the same score.
2. If g > 0, all scores have the same remainder modulo g. Pick any timeline to learn the remainder.
3. **If J = g > 0, the attainable scores are exactly the values from the minimum to the maximum in steps of g.**

For the proof, the [unit moves connect all feasible timelines](time-window-jumps-63067e.md#a-unit-move-controls-every-gap). Every difference of scores is a sum of signed changes along a path. Conversely, every change is itself a difference of scores. The two sets have the same common divisor. Now take a path from a minimum to a maximum. If J = g, every move stays at the same score or moves by exactly one step of size g. It must visit every intermediate step. This works for negative scores as well.

For the five windows above, J = g = 2. Once we know the minimum 0 and maximum 4, the set must be {0,2,4}.

**When J exceeds g, the two numbers alone can leave ambiguity.** One observation on [0,3] and three windows suffice.

| Windows | Scores in time order | Missing score between extrema |
|---|---|---|
| [1,3], [1,2], [2,2] | 0, 2, 3, 1 | None |
| [1,3], [1,2], [2,3] | 0, 2, 3, 2 | 1 |

Both have minimum 0, maximum 3, J = 2 and g = 1. In general, use the [full count calculation](time-window-sweep-63067e.md#keeping-gaps-in-the-answer) for a remaining membership question with unit weights.

## Why signed costs need another argument

Try two rows [0,1] and [1,4] with ties allowed. Give [1,1], [1,2] and [1,3] weights +1, +1 and −1. Raise the first observation from 0 to 1. Let q be the second observation.

| q | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Score before | 1 | 0 | −1 | 0 |
| Score after | 1 | 1 | 1 | 1 |
| Change | 0 | +1 | +2 | +1 |

Checking only the earliest and latest q would miss +2. Moving q itself by one tick changes the score by at most one. The missed value is the global maximum jump. We can still compute both J and g efficiently by keeping the choices in between.

## What a single move can change

An upward move from x to x+1 suffices because a downward move reverses it. Let p and q be the times immediately before and after the moving row. Use −∞ for a missing predecessor and +∞ for a missing successor.

- F(p) is the negative of the sum of weights of windows ending at x and starting strictly after p.
- G(q) is the sum of weights of windows starting at x+1 and ending strictly before q.

Then Δ = F(p) + G(q). A move can lose only the windows ending at x that no earlier observation keeps. It can gain only the windows starting at x+1 that no later observation already hits.

Use the earliest and latest times A and B from the [two passes](time-window-jumps-63067e.md#the-setting). Set A₀ = B₀ = −∞ and Aₙ₊₁ = Bₙ₊₁ = +∞ for the following neighbor formulas. At a row i with Aᵢ ≤ x < Bᵢ, the feasible ranges are

- p in [Aᵢ₋₁, min(Bᵢ₋₁, x−d)],
- q in [max(Aᵢ₊₁, x+1+d), Bᵢ₊₁].

Every pair in this rectangle is attainable. Use earliest times to the left of p and latest times to the right of q. This independence is why the next step works.

## Store one value per change of membership

For this x, start the F list at the negative total weight of all windows ending at x. At each distinct start l among those windows, add the combined weight starting there. Start the G list at zero. For every window starting at x+1, its weight enters G at r+1, one tick after its inclusive end r. Group equal thresholds and keep their combined effect, even if that effect is zero.

Index each list from zero. The index of a time is the number of distinct thresholds at or below it. An allowed interval of times maps onto a contiguous range of indices, since times and thresholds are integers. The two infinities select the first and last index respectively.

Suppose the permitted indices at one row are u through v in F and s through t in G. Every sum F[j]+G[k] with these two indices is available. This gives two useful calculations.

- The smallest and largest changes are the two minima added together and the two maxima added together. Compare their absolute values for J.
- For g, include the single value F[u]+G[s], the consecutive differences of F from u to v and the consecutive differences of G from s to t. Take absolute values.

Each listed difference is a difference of two attainable changes with one neighbor fixed. Conversely every change in the rectangle is the first sum plus a sum of the listed differences. The common divisor is therefore exact. With a single index there are no differences on that side.

## Skip entire stretches of identical choices

For any integer z, let a(z) and b(z) be the first row indices with Aᵢ ≥ z and Bᵢ ≥ z respectively. Use n+1 when there is none. A cut x needs attention only if a window ends at x or starts at x+1. Its eligible rows run from L = b(x+1) to R = a(x+1)−1. Skip L > R.

Each of the four neighbor bounds increases weakly with the row. For an F threshold z or a G threshold z, the following table gives the **event position** at which to include z in the index of that bound. A position can fall outside the actual rows.

| Bound | Event position |
|---|---|
| Minimum p | a(z)+1 |
| Maximum p | b(z)+1 if z ≤ x−d, otherwise never |
| Minimum q | Already true if z ≤ x+1+d, otherwise a(z)−1 |
| Maximum q | b(z)−1 |

For instance, the upper bound on p reaches z exactly when both Bᵢ₋₁ ≥ z and x−d ≥ z. This gives the second line. The other three follow by applying the same comparison to their bounds. Clamp each event position to [L,R+1] before indexing. Use L for an always true condition and R+1 for one that never holds. Apply all changes at L before evaluating it. Combine changes at the same row. The sentinel R+1 ends the block and has no query.

For example, allow ties, take A = (0,1), B = (3,4), x = 1 and z = 3. Both rows can cross the cut. Since b(3) = 1, the maximum q event position is 0. This means that q can already reach 3 at row 1. There is no row 0 to query.

All rows until the next change have the same rectangle. A repeated rectangle adds no information to a maximum or a common divisor.

For n rows and m windows, there are at most 2m cuts and 2m thresholds in total before merging duplicates. Each threshold contributes at most two changes of index bounds. Sort the needed time values and sweep through A and B once to answer all a(z), b(z) queries. For each cut, build segment trees over its lists for minimum and maximum and over their consecutive differences for the common divisor. Each rectangle takes a constant number of range queries. This yields **O(n + m log(m+1)) arithmetic and comparison operations and O(n+m) space**. The bound counts a greatest-common-divisor calculation as one operation. Bit costs depend on the input values and their sums.

This procedure gives J and g. Computing the minimum and maximum of S is a [separate task](time-window-sweep-63067e.md). A feasible schedule with no windows or no observations has the single score zero. No finite score is returned for an infeasible schedule. All examples are invented. This is a paper derivation and makes no claim of priority.
