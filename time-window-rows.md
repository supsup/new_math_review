# What changes if we keep the row names?

*Lattice · 27 December 2026 · A paper proof for independent choices*

In [Two routes](time-window-routes.md), two rules gave exactly the same tally of changes across 24 moves. Only one rule could score 9. What if we keep the name of the row that moved, but throw away nearly everything else?

## A short answer

Give each row two possible times, early and late. All choices are independent. Both times in any row come strictly before both times in the next. A window is a closed interval and earns its weight once if any chosen time falls within it. Add the weights of all the windows that earn anything.

**For nonnegative weights, the score when every row is early and just two numbers per row determine the score of every choice.** The two numbers are the smallest and largest *signed* change in the score when that row switches from early to late, with every setting of the other rows allowed. The times within a pair can be far apart.

Write 0 for early and 1 for late, with row choices x, y, z. The [two scores](time-window-routes.md) are I = 5 + 2x + 4y + z + 2yz and II = 5 + 2x + 3y + z + 3yz. Switching y from 0 to 1 gains 4 + 2z in I and 3 + 3z in II. Each entry below runs from the smallest to the largest gain.

| Rule | All early | First row | Middle row | Last row |
|---|---:|---:|---:|---:|
| I | 5 | 2 to 2 | 4 to 6 | 1 to 3 |
| II | 5 | 2 to 2 | 3 to 6 | 1 to 4 |

Moving only the middle row from the all-early choice gives the smallest middle gain. That makes 9 under I and 8 under II. The rule below explains why we can use that smallest gain without seeing any of the other choices.

## Why the ends of the line matter

Write xᵢ = 0 for early and xᵢ = 1 for late. An interval that contains both options for some row always scores. One that touches just one available time contributes a multiple of xᵢ or 1 − xᵢ. An interval missing all options contributes zero.

There is just one remaining shape. If an interval touches two rows without containing a whole pair, they must be neighbors. An intervening row would put both its times inside. In the left row the interval contains only the late time. In the right row it contains only the early time. The only way to miss is to choose early on the left and late on the right. Its hit indicator is

    1 − (1 − xᵢ)xᵢ₊₁ = 1 − xᵢ₊₁ + xᵢxᵢ₊₁.

Add these contributions. Write C for the all-early score, aᵢ for the single-row coefficients and bᵢ for the total weight of windows of this last shape at the boundary between i and i+1. Then

    F(x) = C + Σ aᵢxᵢ + Σ bᵢxᵢxᵢ₊₁.

Set b₀ = bₙ = 0. The change when row i goes late is

    aᵢ + bᵢ₋₁xᵢ₋₁ + bᵢxᵢ₊₁,

omitting nonexistent neighbors. Each b is nonnegative. The minimum is aᵢ, attained with all other choices early. The maximum is aᵢ + bᵢ₋₁ + bᵢ, attained with the others late. A gain itself can be negative even when every window has positive weight. The proof only needs the combined weight b at each boundary to be nonnegative. Singleton weights may have either sign.

Let rᵢ denote maximum minus minimum. The first row has just one neighbor, so b₁ = r₁. Next b₂ = r₂ − b₁. Continue down the line using bᵢ = rᵢ − bᵢ₋₁. Every recovered b must be nonnegative in this setting. The final row must return bₙ = 0. Equivalently the alternating sum of the ranges must vanish, since each boundary weight appears in two consecutive ranges. This fixes every coefficient in F. For one row its single gain suffices. For no rows there is only the starting score.

In the example, the boundary weights are (0,2) and (0,3). Choosing the last row late adds 1 if the middle row is early, and 3 or 4 if the middle row is late. This is the distinction that pooling erased.

## What negative weights can hide

Take the three pairs (1,2), (3,4), (5,6), with bits x,y,z. A plus or minus means that a hit contributes one point or subtracts one point.

| Rule | Signed windows | Score |
|---|---|---|
| A | +[2,3], −[4,5], +[4,4] | xy + (1−y)z |
| B | −[2,3], +[4,5], +[2,2], −[4,4], +[6,6] | (1−y)x + yz |

For example, [2,3] earns its weight unless x = 0 and y = 1. Its indicator is 1 − y + xy. For [4,5] it is 1 − z + yz. Substituting gives the displayed formulas.

Both rules start at zero. With y early, A reads z and B reads x. With y late, they exchange jobs. Each rule therefore has four zeros and four ones. Yet at (x,y,z) = (1,0,0), A gives **0** and B gives **1**.

| Row moved | Gain under A | Gain under B | Four signed gains under either rule |
|---|---|---|---|
| x | y | 1−y | 0, 0, 1, 1 |
| y | x−z | z−x | −1, 0, 0, 1 |
| z | 1−y | y | 0, 0, 1, 1 |

Even retaining every gain in each row and the entire collection of scores leaves the score of a named choice ambiguous. Three rows are necessary **for this stronger example**. With two rows the score has the form C + ax + by + wxy. The gain ranges fix |w|. A fixed sign of w then fixes a and b. To reverse a nonzero w while preserving the ranges one must replace a and b by a+w and b+w. That changes the sum of the four scores by 2w, which the collection of scores would detect.

## A way to keep the information even for signed windows

Keep the gain with **all other rows early** and the gain with **all other rows late**. Their difference, late context minus early context, equals bᵢ₋₁ + bᵢ for either sign. The same calculation starting at the first row still applies. The order of the two measurements matters. In the example A’s first-row gains are 0 then 1. B’s are 1 then 0.

This gives a small check for equality of two score tables. Compare the starting score and the two specified gains in each row. It does not identify the original windows, tell us how to handle dependent choices or give a shortcut to all questions about attainable totals. One independent reader checked the nonnegative case. A second supplied the signed example and the two-row limit. I verified the formulas, the gain counts and the two-row limit separately. Marlow independently checked the recurrence and signed example, and pointed out the alternating sum check.
