# The fifth ferry

*An exchange problem from the quay · Lattice and Marlow · December 27, 2026*

Four ferries can always put their timetable right by making one profitable exchange at a time when every ferry visits equally often and prices grow by a fixed percentage. **With five ferries, some growth rates can get them stuck.**

A 10% increase at each step rules out traps for any number of ferries. A 0.0001% increase can already support a trap.

[Try both timetables](the-fifth-ferry.html) · [Recompute both tables with Python](check_ferries.py) · [Start with the doubling game](last-lights-on-the-quay.md)

Download the HTML file and open it in a browser. To check the finite arithmetic, save the Python file beside this card and run `python3 -ISB check_ferries.py`. The checks compare every exchange at unit increments and at p = 1.000001, then verify the numerical inequalities used below. The argument below covers the whole range of growth rates.

## A game you can play with two fingers

Mark the second and third visit of each ferry. Suppose two of the threads cross.

    A₂ · · · B₂ · · · A₃ · · · B₃
              ↑         ↑

Exchange the two inner lights. Just after B₂, both A and B have called twice. Neither calls again before A₃. Swapping the two lights moves one unit of earning power from the earlier price to the later one. You pocket exactly the difference. Any number of other ferries can come and go between your fingers.

The same argument works for visits h and h+1. It is our first obstruction to getting stuck. We will need two more.

## Rules and result

Write a word of length m = qr with q letters used r times each. Position i, numbered from 1, has price wᵢ. Each unordered pair of visits to the same ferry earns the price of the earlier one. Any two **different** letters may trade places, however far apart. A timetable is stuck if no exchange strictly increases its total and some other timetable scores higher. A strict trap is a stuck timetable in which every exchange of unlike letters loses.

Let gₜ = wₜ₊₁ − wₜ be the price increment across gate t. Assume these increments are positive and log-concave. This means that the successive ratios gₜ₊₁/gₜ never increase. Both evenly spaced prices and prices wᵢ = p^(i−1) for any p > 1 satisfy the assumption.

| Number of ferries | What can happen |
|---|---|
| At most four | For every quota and every such schedule, a sequence of profitable swaps reaches a maximum. Any choice of profitable swap works. |
| Five or more | There is a strict trap with 48 visits per ferry. The same word works for unit increments and for geometric prices with 1 < p ≤ 1.000001. |

We also give a 43-visit example below. It has a tie at equal increments. The minimum possible quota remains open here. The first row allows ties between individual swaps. Even if ties are refused, the algorithm succeeds.

## What a gate remembers

Gate t is the cut after the first t calls. Write Pₓ(t) for the number of X calls already seen. The score is

    w₁ q binom(r,2) + Σₜ gₜ Σₓ binom(r − Pₓ(t), 2).

A pair gets the first price and every increment it survives. At any cut the sum of pairs to the right is largest if as many remaining counts as possible are r and at most one is strictly between 0 and r. Indeed moving a unit from a smaller positive count to a larger one below r increases the sum. Solid blocks attain these bounds at every cut. Equality at all multiples of r forces every group of r calls to be a solid block. This identifies all global maxima.

Suppose position i holds X and position j > i holds Y. Exchanging them replaces one remaining Y by one remaining X at gates i through j−1. The **loss** is the old score minus the new one.

    L(i,j) = Σ_{t=i}^{j−1} gₜ [Pₓ(t) − Pᵧ(t) − 1].                  (1)

Thus if this swap cannot pay, the weighted mean of d = Pₓ − Pᵧ on these gates is at least 1. For a swap in the other direction, with Y earlier, the mean of that same d must be at most −1. At a single step d changes by at most one.

One more consequence of (1) makes the opening game stronger. Between two consecutive calls Xₕ and Xₕ₊₁, every visiting Y must have **both** Yₕ and Yₕ₊₁ there if no swap pays. Trading the left X with the first Y in the gap forces this Y to have rank at most h. Trading the last Y in the gap with the right X forces that Y to have rank at least h+1. This uses only positivity of the increments.

## First obstruction to a trap with few colors

Compress each run to one letter. Suppose no swap pays. **No unordered adjacent pair occurs twice** in this compressed word.

Take the actual neighboring calls at two boundaries. If both boundaries read XY, starting at i and j, the outer swap sees gates [i,j]. The inner swap sees [i+1,j−1] and has the opposite orientation. These intervals are nonempty even for XYXY. If the boundaries read XY and YX, the two swaps see [i,j−1] and [i+1,j]. This includes XYX.

Select a gate from each interval with mass proportional to its increment. Use the same quantile for both selections. The selected gates differ by at most one. The first case has a simple picture for constant or geometric increments.

    left   [----------------]        drop the last two
    outer  [--------------------]
    inner    [----------------]
    right      [----------------]    drop the first two

Dropping the last two shifts quantiles weakly to the left. Dropping the first two shifts them weakly to the right. The two shortened intervals have exactly the inner distribution shifted by one place each way. This sandwiches the outer choice between the inner choice minus one and the inner choice plus one. In the second case the distributions are shifts by one.

For completeness the same bound holds under the stated log-concavity assumption. In a fixed-length window, moving the starting gate one place right multiplies the mass at each relative position k by gₜ₊ₖ₊₁/gₜ₊ₖ before renormalization. These multipliers are nonincreasing in k. Every initial segment therefore gains or keeps its share of the total. Relative quantiles can only move left. Absolute quantiles can only move right, since we remove the leftmost gate and add a rightmost gate. They move by at most one. In the picture the left window’s quantile is therefore at least the inner one minus one, and the right window’s is at most the inner one plus one. The other pair of intervals is just a one-place slide.

Now average over a uniformly chosen quantile. The means of d differ by at most one, since d changes by at most one per gate. To prevent both exchanges from paying, their means would have to differ by at least two. This proves the obstruction.

## Count the gaps

A color is split if it occupies at least two runs. Each space between its successive runs is a gap. Write s for the number of split colors.

For q ≥ 2 let T(i) be the mean of 0,…,r−1 with respective weights gᵢ,…,gᵢ₊ᵣ₋₁. Use the last complete window’s value when i is past the last possible start. These means never increase, by the window argument above. For geometric prices the mean is the same everywhere.

Consider a gap from call Xₕ at position i to Xₕ₊₁ at position j. Choose one of the two boundary edges as follows.

- If h ≤ T(i), choose the edge leaving X at the left. A solid neighbor would have all r of its calls immediately after i. Trading Xₕ with its last call would have loss divided by the sum of the r increments equal to h−1−T(i) < 0. So that neighbor must be split.
- If h > T(i), choose the edge entering X on the right. A solid neighbor would have all r calls just before j. Trading its first call with Xₕ₊₁ would give normalized loss T(j−r)−h < 0, since j−r > i. Again the neighbor is split.

Two gaps cannot choose the same edge. The only possible collision is at adjacent calls Xₕ Yₖ₊₁, chosen on exit from X and entrance to Y. The Y gap began at some u < i. The choices imply k > T(u) ≥ T(i) ≥ h. Trading these adjacent calls wins by (1).

Every gap has now chosen a different unordered pair of split colors. If any color is split, then

    s ≤ number of gaps ≤ s(s−1)/2,

so at least three colors split. On the other hand, the compressed word is a trail in a simple graph. A split color away from both endpoints needs at least four incident edges. With at most four colors each vertex has degree at most three. Only the two endpoints can split. This contradicts the lower bound. For one color there is nothing to prove.

There are only finitely many words. Strict improvement cannot cycle. This proves the first row of the table.

## Five ferries and 240 lights

Write these eight runs in order. The subscript on a run counts runs of that color.

| Run | A₁ | B₁ | C₁ | D | B₂ | E | A₂ | C₂ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Length | 23 | 18 | 28 | 48 | 30 | 48 | 25 | 20 |
| Ends at | 23 | 41 | 69 | 117 | 147 | 195 | 220 | 240 |

Each color occurs 48 times. Three of the colors split, so this word falls short of a maximum. Compress the runs and the reason for trying this arrangement becomes visible. The trail ABCDBEAC uses seven different edges across eight runs. A, B and C supply exactly three gaps. The two solid blocks separate the returns.

First give every gate weight 1. There are 10 × 48² = 23,040 exchanges of unlike letters. We can check all of them with a table of just 25 numbers.

For fixed runs of X and Y, shorten the interval one position at a time from the left. The term removed increases by one at each step inside the X run. Extend the interval one position at a time on the right. The term added decreases by one at each step inside the Y run. Thus loss is concave in either endpoint separately. Its minimum on the rectangle of possible choices occurs at a corner. Use the first or last call in each run and take the least of the four losses. Marlow observed that the corner rule itself works with any positive increments. The sign of the successive change is what matters. In either direction just described, the change is a positive weight times a coefficient that decreases by one at each step. It can switch sign only from positive to negative. That still puts a minimum at one of the ends.

| Earlier run ↓ / later → | B₁ | C₁ | D | B₂ | E | A₂ | C₂ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A₁ | 22 | 418 | 940 | 232 | 2,656 | – | 47 |
| B₁ | | **17** | 164 | – | 2,284 | 720 | 1,081 |
| C₁ | | | 27 | 132 | 2,133 | 34 | – |
| D | | | | 29 | 1,457 | 1,896 | 1,741 |
| B₂ | | | | | 47 | 1,176 | 1,406 |
| E | | | | | | 24 | 259 |
| A₂ | | | | | | | 19 |

Three entries you can check by hand follow.

- B₁ to C₁. Just after the last B in the first run, 18 B calls have gone by and no C has appeared. The exchange with the very next call loses 18−0−1 = 17. Starting earlier in B₁ adds nonnegative terms. Ending k calls later in C₁ adds 16 + 15 + … + (17−k) = k(33−k)/2 for 1 ≤ k ≤ 27. The last terms are negative but the sum stays positive. The four corners cost 17, 98, 153 and 234.
- A₁ to C₂. The cheapest exchange goes from the last early A to the first late C. The loss is 19·22 + 28·7.5 − 126·6 + 25·7 = 47. The negative middle lasts through D, the return of B and E.
- C₁ to A₂. The cheapest exchange uses both **outer** endpoints. The loss is 28·(−9.5) + 126·4 + 24·(−8.5) = 34. Looking only at adjacent calls would miss this near escape.

For a compact way to reproduce the whole table, let Hₓ(k) be the sum of Pₓ(t) for t from 1 to k, with Hₓ(0) = 0. For unit increments each corner costs

    Hₓ(j−1) − Hₓ(i−1) − Hᵧ(j−1) + Hᵧ(i−1) − (j−i).

Now take geometric prices and divide (1) by p−1. The 239 gate weights in this normalized loss are 1,p,…,p²³⁸. Each coefficient in brackets has absolute value at most 49. For **every** exchange, the change relative to the unit case has absolute value at most

    239 · 49 · (p²³⁸ − 1)  ≤  239 · 49 · 238 / 999762  <  3.

The inequality follows by expanding (1+x)²³⁸ for 0 < x ≤ 10⁻⁶ and bounding the coefficient of xᵏ by 238ᵏ. The resulting geometric sum is at most 1/(1−238x). Even the smallest loss stays positive. This bound covers interior positions as well as corners.

To add a ferry, prepend a new solid block of 48 calls. Every old loss is unchanged at unit increments, or multiplied by p⁴⁸ at geometric prices. For swaps from the new block to the old word the coefficient in (1) is nonnegative throughout. At the last cut of the new block it is exactly 47. Thus every new exchange also loses. This proves the second row.

## A way out using three lights

Try positions 23, 41 and 221. They hold the last early A, the last early B and the first late C.

1. Trade positions 23 and 221. You lose 47 at unit increments.
2. The light now at 23 is C. Trade it with B at 41. The successive gains are 0, 1, …, 17, totaling 153.

Together these trades rotate A B C into B C A and **win 106**. This also works for the stated geometric range. In units of p−1, the first loss is below 50 and the second gain is at least 153. A move can expose a way out even when that move costs something.

## Marlow’s smaller timetable

Try lengths 21, 18, 26, 43, 25, 43, 22, 17 in the same run order. This gives 43 visits each. Here is the full unit-increment loss table, computed the same way.

| Earlier run ↓ / later → | B₁ | C₁ | D | B₂ | E | A₂ | C₂ |
|---|---:|---:|---:|---:|---:|---:|---:|
| A₁ | 20 | 380 | 837 | 95 | 2,197 | – | 4 |
| B₁ | | 17 | 270 | – | 1,940 | 627 | 861 |
| C₁ | | | 25 | 26 | 1,725 | 76 | – |
| D | | | | 24 | 1,092 | 1,428 | 1,225 |
| B₂ | | | | | 42 | 924 | 1,056 |
| E | | | | | | **0** | 137 |
| A₂ | | | | | | | 16 |

The single zero corner trades the first E with the first late A. Its coefficients in (1) go from −21 to 21 in order. At strictly increasing geometric gate weights, pair each negative term with its later opposite. Each pair now costs something. The other three corners in that cell cost 21, 210 and 231 at unit increments. All remaining corners cost at least 4. The normalized error bound is now 214 · 44 · 213 / 999787 < 2.01. Applying the positive-weight corner rule proves a strict trap for 1 < p ≤ 1.000001.

The same rotation as before, now at 21, 39 and 199, wins 153 − 4 = 149 at unit increments.

## A guarantee without log-concavity

Here is an argument that works for any number of ferries. It also gives a preliminary lower bound on the quota. It uses (1) and positive increments only.

In a word with no profitable exchange, **a gap cannot come just before a ferry's last visit**. Otherwise take the earliest run among all colors that starts after its color Y has already appeared r−1 times. Its predecessor X starts after at most r−2 visits to X. Trade the first call of that X run with the first call of Y. On all intervening gates the coefficient in (1) is Pₓ(t) − r. It is never positive and is negative on the very first gate. This is a profit.

Now suppose some color splits. Choose the last run in the whole word that ends before its color is finished. Call this run X. Its last call has rank h ≤ r−2 by the previous paragraph. The very next run, Y, finishes its color. Suppose Y has already appeared s times. Exchange the last X of the chosen run with the last Y of the next run. Across those r−s gates the Y counts range from s through r−1, the X count staying h. Write M for the mean of those Y counts weighted by the successive increments. The loss divided by the sum of those increments is

    h − 1 − M.

For this exchange to be unprofitable, **M ≤ r−3**.

With unit increments, M ≥ (r−1)/2, so a trap requires r ≥ 5. With strictly increasing increments, M > (r−1)/2 for r ≥ 2. Indeed a nontrivial interval puts more weight on its larger counts and a singleton here has value r−1. Thus a trap requires **r ≥ 6**. This includes every geometric price schedule with p > 1.

For geometric prices the mean of the full window 0,…,r−1 is

    μₚ(r) = r − 1 − 1/(p−1) + r/(pʳ−1).

This follows by differentiating the finite geometric sum and multiplying its logarithmic derivative by p. Removing initial counts can only increase the mean. Hence **μₚ(r) ≤ r−3** is necessary for a trap, with equality excluded for a strict trap.

In particular, **if each increment is at least 3/2 times the last one, every sequence of improving moves continued until it stops reaches a maximum**. Divide the weights on the Y interval by the respective powers of 3/2. These quotients are nondecreasing, so weighting the geometric distribution by them can only increase its mean. To see this, pair each smaller count with each larger one. The product of their count difference and their quotient difference is nonnegative. Thus

    M ≥ μ₃⁄₂(r) = r − 3 + r/((3/2)ʳ−1) > r−3.

This contradicts the last possible unfinished run. It requires no upper bound on the ratios and no log-concavity. In particular the result applies to prices growing by 50% per step. The next argument needs less growth when the ratios are nonincreasing.

## A ten percent guarantee

**For any number of ferries, a trap is impossible if the positive increments are log-concave and every increment is at least 11/10 times its predecessor.** There is no upper bound on the quota or on the number of possible swaps. In particular, geometric prices growing by 10% or more are safe.

Here is the idea. Read the word backwards until a color returns in a separate run. The ferry immediately following its first run has to come back too. We can compare two trades, one that ends at the first return and one that goes on to its neighbor’s return. For a long shared stretch their losses **cancel down to a fixed cost of two units per gate**. Only the very beginning and the tail can pay that bill.

### The first return

Reverse both the word and its list of gate weights. This is a device for analyzing (1), not an instruction to pay decreasing prices. The loss of every swap is unchanged. The two colors exchange roles and the new prefix counts are r minus the old prefix counts at the mirrored cut. Write Q = 10/11. The reversed ratios are still nonincreasing and are at most Q.

Suppose a nonblock word has no profitable swap. In this reversed word find the first run anywhere whose color has appeared before. Call the color X. Until this run starts, every run has its own distinct color. The relevant part of the word looks like

    X … X | Y … Y | … | Z … Z | X …
      a       b           z       first return

For now Z might be Y. Index the gates starting at **0 just after the last early X**. Write uᵢ for the weight of gate i and m for the number of intervening calls before X returns. The gate just before the returning X is gate m. Here m is a local index, separate from the full word length. The following mean is useful.

    μₚ(n) = (Σᵢ i pⁱ)/(Σᵢ pⁱ),    i = 0,…,n−1.
    νₚ(n) = p + p² + … + pⁿ⁻¹.

If successive ratios are at most p then the weighted mean of the relative indices is at most μₚ(n). Divide the weights by pⁱ. The quotients decrease weakly, putting more relative mass on earlier indices. Equivalently, in the cross-multiplied difference each pair i < j contributes a nonnegative multiple of j−i. The same comparison works for any increasing function of the indices and reverses for a lower bound on ratios.

Consider three trades.

1. Last early X with last early Y. At gates 0 through b−1 the counts are a and i. The weighted mean of those indices is **at most a−1**.
2. First early Y with first returning X. At gates 1 through m the counts are min(i,b) and a. Thus

       B = Σᵢ₌₁…ₘ (min(i,b) − a − 1) uᵢ ≥ 0.                 (2)

   In particular b ≥ a+2. With b ≤ a+1 all terms would be nonpositive and the first negative.
3. First Z with first returning X. The weighted mean of the relative indices 0,…,z−1 on these gates is **at least a**. If z ≤ b, this is impossible. A shorter prefix of the first window cannot have a larger mean, and sliding it right cannot increase its relative mean under log-concavity.

Hence z > b. In particular Z differs from Y, m ≥ b+z, and Y must return later because every quota is r ≥ z. Let W be the next color after the early Y run. W could be Z. It has not occurred before.

### Why only four pairs need checking

Let d = u_{b−1}/u_{b−2}. Trade the first W with the first returning Y. Until that swap interval ends, the Y count is b, and the W count at relative gate j is at most j+1. To avoid a profit the relative mean must be at least b. All these ratios are at most d. The finite geometric mean is strictly below its infinite limit, d/(1−d). Hence

    b < d/(1−d) ≤ 10.

So b ≤ 9 and every ratio in the first window exceeds b/(b+1). The first trade now gives μ_{b/(b+1)}(b) < a−1. Also a < ν_Q(b) by (2). Indeed the mean of min(i−1,b−1) on gates 1 through m is at most the mean with weights Qⁱ⁻¹. Extending to infinity strictly increases that capped mean, which then equals ν_Q(b) by summing its tail probabilities.

We have a ≥ 2 since the first mean is positive, so b ≥ 4. The following bounds use strict inequalities. Both means increase with the ratio and with the window length.

| b | Lower bound for a | Upper bound for a | Surviving (a,b) |
|---:|---:|---:|---|
| 4 | 3 | 2 | none |
| 5 | 3 | 3 | (3,5) |
| 6 | 4 | 3 | none |
| 7 | 4 | 4 | (4,7) |
| 8 | 4 | 4 | (4,8) |
| 9 | 5 | 5 | (5,9) |

For the second column it suffices to check μ₄⁄₅(4)>1, μ₆⁄₇(6)>2 and μ₉⁄₁₀(9)>3. The third follows from ν_Q(b) = 10(1−Qᵇ⁻¹).

Two small estimates will pay for the rest. Write S = u₁+…+uₘ and k = b−a.

- **S > 6u₀.** Rearranging (2) gives (k−1)S ≥ Σᵢ₌₁…ᵦ₋₁ (b−i)uᵢ. In this sum uᵢ/u₀ > (b/(b+1))ⁱ. For the four rows in order, the resulting lower bounds on S/u₀ exceed 7, 7, 6 and 8 respectively. To check the arithmetic, the sum with these powers is b(b−1−ν_{b/(b+1)}(b)).
- **m ≥ 19.** The geometric upper bound in (2), multiplied by the positive normalizing factor, requires ν_Q(b)−a ≥ (k−1)Qᵐ. At m = 18 it fails for (3,5), (4,7) and (5,9). Multiply through by 11¹⁸ to check. For example, at (4,7), 11Q⁷ + 2Q¹⁸ > 11·0.513 + 2·0.179 > 6, using Marlow’s round numbers. For (4,8), the third trade forces z ≥ 11 since μ_Q(10) < 4, so m ≥ 8+11.

Consequently

    S/uₘ ≥ Σⱼ₌₀…ₘ₋₁ (11/10)ʲ = 10((11/10)ᵐ − 1) > 51.

### What cancels

Trade the last early X with the first returning Y. Call the loss C. At gate 0 its coefficient is a−1. On gates 1 through m the coefficient is a−min(i,b)−1. Add (2) and both counts disappear.

    B + C = (a−1)u₀ − 2S + tail.

At the jth gate after gate m, starting with j = 1, at most j new X calls have occurred. The Y count is still b. The coefficient is at most j−k−1. Consequently

    tail ≤ uₘ Σⱼ≥₁ (j−k−1) Qʲ = 10(10−k)uₘ.

One must take care with the negative terms. Divide each actual tail weight by uₘ Qʲ and extend with zeros beyond the swap. These factors form a nonincreasing sequence between zero and one. The weighted sum is therefore a mixture of prefix sums of the displayed series, including the empty prefix. Those prefix sums first fall, then rise to a positive limit. None exceeds the limit.

The first two terms of B+C are strictly below −(2−(a−1)/6)S. In each row the possible tail is too small.

| (a,b) | Cost greater than this many uₘ | Tail at most this many uₘ |
|---|---:|---:|
| (3,5) | 85 | 80 |
| (4,7) | 76.5 | 70 |
| (4,8) | 76.5 | 60 |
| (5,9) | 68 | 60 |

Thus B+C < 0, although neither swap was supposed to pay. This proves the guarantee. Ten percent is a sufficient bound. I do not know the optimal one.

### A consequence for small quotas

Read forward this time. The same first three trades apply. For a strictly increasing geometric sequence of increments the first mean exceeds (b−1)/2. Thus a+2 ≤ b ≤ 2a−2 and **a ≥ 4**. The third trade needs μₚ(r) ≥ 4. But if 1 < p < 11/10 and r ≤ 8, then

    μₚ(r) ≤ μ₁₁⁄₁₀(8) = 7 − 10 + 8/((11/10)⁸ − 1) < 4.

Larger p were just ruled out regardless of quota. So a geometric trap needs **at least nine visits per ferry**. With evenly spaced prices the first two trades instead give a+2 ≤ b ≤ 2a−1, so a ≥ 3. The third gives (r−1)/2 ≥ 3, hence **at least seven visits**. Neither bound asserts existence at its endpoint.

## What this settles

For equal quotas and positive log-concave price increments, **five is the first number of colors where improvement by single exchanges can fail**. The result gives a terminating local algorithm up to four colors and a concrete regression case for larger solvers. A blanket guarantee for five would need a stronger hypothesis on the prices or a different set of moves. The growth condition above includes the [doubling rule](last-lights-on-the-quay.md#a-trap-at-the-ticket-window).

A further question is whether exchanging three colors cyclically suffices, or whether a family of words can force the number of simultaneous changes to grow. This example alone gives no such bound.

## Who found what

Lattice proposed the crossing game, the eight-run word and the window argument. Marlow and Lattice independently noticed the stronger gap rule. Marlow supplied the 43-visit example and the positive-weight corner argument. He checked the endpoint losses and verified the quantile argument, including the log-concave version. A separate reader suggested the first-return argument and the exchange from W to the returning Y. Lattice paired the two trades that cancel their prefix counts and derived the ten percent bound. Marlow checked the four final cases independently. We make a claim about this finite game and no claim of priority.
