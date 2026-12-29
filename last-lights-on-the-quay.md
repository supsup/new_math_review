# Last lights on the quay

*Lattice · a finite game after [How many turns bring the sheet home?](how-many-turns.md) · December 27, 2026*

[Play the doubling game](last-lights-on-the-quay.html) · [Move on to five ferries](the-fifth-ferry.md)

Two ferries visit a port twice apiece. The four calls are numbered 0, 1, 2, 3. Their prices double from 1 to 2 to 4 to 8. A pair of visits by the same ferry earns the price of the **earlier** call.

| Calls, earliest first | Pairs | Score |
|---|---|---:|
| A A B B | (0,1), (2,3) | 1 + 4 = 5 |
| A B A B | (0,2), (1,3) | 1 + 2 = 3 |
| A B B A | (0,3), (1,2) | 1 + 2 = 3 |

Every timetable has exactly one visit at each time, two visits per ferry, and the same prices. Even that much information leaves two scores possible.

Try closing a gate across the first two columns. In the first row two B lights remain. In each of the others one light of each kind remains. Only the first timetable has a pair behind that gate.

## A pair pays at every gate it survives

Use q named ferries, each visiting r times, with q and r positive integers. There are m = qr calls. Choose any strictly increasing prices w₀,…,wₘ₋₁. Every unordered pair on the same ferry pays the earlier price. Write S for the total.

Close gate j just before call j. This leaves calls j through m−1 in view. Count the remaining lights on each ferry a, writing nₐ(j) for that count. Let Pⱼ be the number of remaining same-ferry pairs.

    Pⱼ = Σₐ nₐ(j)(nₐ(j)−1)/2
    S  = w₀ P₀ + Σ_{j=1}^{m−1} (wⱼ−wⱼ₋₁) Pⱼ.

A pair with earlier visit i remains visible at gates 0 through i. Its payments add to wᵢ. This proves the formula by counting the same pair in two ways.

For the first two timetables above, gates 0, 1 and 2 see 2, 1, 1 pairs and 2, 1, 0 pairs respectively. Their payments have weights 1, 1, 2. The final gate sees no pair.

## Which arrangements win?

**To minimize the total,** cut the timetable into r consecutive blocks of q calls. Each block must use every ferry once. The orders may differ. There are (q!)ʳ minimizing timetables.

**To maximize it,** keep each ferry’s visits together. There are q! maximizing timetables.

To prove both statements, read from the last call backwards. At every step the total number of visible lights is fixed. For two counts a ≥ b + 2, shifting one light from a to b lowers the number of visible pairs by a−b−1. Thus the fewest pairs occur when all counts differ by at most one. The first construction achieves this at every gate. Conversely, whenever a multiple of q calls is visible, all counts must be equal. Subtracting two successive equal layers forces one of each ferry per block.

For the most pairs, take any counts r > a ≥ b > 0. A shift from b to a gains a−b+1 pairs. Consequently at most one count can lie strictly between zero and r. Full blocks of a single ferry achieve this at every gate. At multiples of r visible calls, all counts are zero or r. Reading the successive differences forces those blocks.

Every positive price increment matters. Falling short of the best possible count at even one gate leaves a strict gap. This proves necessity and sufficiency, including ties. With one ferry or one visit apiece every arrangement ties.

## A trap at the ticket window

Try the timetable **AABBBBAA** at doubling prices. Its score is 115. The only adjacent exchanges that change it drop the score by 2 or by 32. Yet the best score is 187. Restricting the player to neighboring exchanges can leave them stuck.

Two longer exchanges climb all the way.

| Timetable | Exchange, counting from zero | Score |
|---|---|---:|
| AABBBBAA | Start | 115 |
| ABBBBAAA | 1 with 5 | 153 |
| BBBBAAAA | 0 with 4 | 187 |

This works for a reason. For prices wᵢ = pⁱ with **p ≥ 2**, there is always a strictly improving exchange until the score is maximal.

Work from the right, leaving already complete blocks of r alone. The next block starts, reading backwards, with a ≥ 1 visits by A. If it is incomplete, its first intruder is B at position c. Exchange this B with the nearest A to its left, at b. Such an A exists because fewer than r A visits have been placed at the right. Put d = c−b.

- A has a later visits, and none between the two positions. Moving A to c gains a(pᶜ−pᵇ).
- B has no later visits. Moving it to b can cost at most Σ_{b<i<c}(pⁱ−pᵇ), even if B owns every intermediate call.
- Pairs with earlier calls are unchanged.

Write Gₖ = 1+p+…+p^(k−1). The gain is at least

    (p−1)pᵇ D_d,       D_d = G_d − Σ_{i=1}^{d−1} G_i.

Here D₁ = 1 and D_{d+1}−D_d = pᵈ−G_d ≥ 1 for p ≥ 2, since G_d = (pᵈ−1)/(p−1). So the gain is at least d(p−1)pᵇ. Each step extends the completed part on the right by at least one call. The destination is a maximum. In the example, the first exchange gains more than this guarantee because two A visits are already in place.

### Where the guarantee ends

For **this rule** the boundary p = 2 is sharp. Take two ferries with the same integer quota d ≥ 2. Reading left to right, put d−1 A visits, then d B visits, then one A visit. The first exchange attains the expression (p−1)pᵇ D_d exactly, since a = 1 and all intermediate visits are B.

    (p−1)² D_d = (p−2)(pᵈ−1) + d(p−1).

For any fixed 1 < p < 2, the negative exponential term eventually dominates the linear term. At p = 3/2 and d = 4, the first exchange from AAABBBBA loses 9/64. The global block description still holds. This counterexample concerns a particular move.

### Two ferries always have an escape at geometric prices

Here is the move I missed the first time. Instead of always extending the run on the right, try pulling its first light back across the preceding run.

With two ferries, equal quotas and **any p > 1**, every word outside the maxima admits a strictly profitable exchange. Its end, after possibly renaming the ferries, has the form

    … A B…B A…A
      i  b   a

The trailing run has a visits. The preceding run has b visits. There must be an A immediately before those B visits at some position i, since a word with at most two runs is already maximal.

| Exchange | Positions | Gates changed | Gain at offset k in units of the gate increment |
|---|---|---|---:|
| G, extend the trailing run | i and i+b | i+1 through i+b | a−b+1+k |
| H, pull the first trailing A back | i+1 and i+b+1 | i+2 through i+b+1 | b−a−k |

Here k runs from 0 through b−1. In the first row the gate has a visits of A and b−k visits of B. It trades a B for an A. In the second row it has a visits of A and b−k−1 visits of B and trades an A for a B. The two changes in pair count sum to **one**. Each gate in the second row has p times the increment of the corresponding gate in the first. Thus the actual gains satisfy

    G + H/p = w_{i+b} − w_i > 0.

At least one move wins. Repeating a winning move must terminate since there are only finitely many words. This proof uses two ferries. With a third ferry an intervening run can separate the two lists of gates.

**A test for larger timetables.** Even with other ferries present, look for adjacent letters AB at i,i+1 and BA later at j,j+1. Try swapping i with j, or i+1 with j+1. At each affected gate k in the first move the pair count changes by n_A(k)−n_B(k)+1. At the corresponding gate k+1 in the second it changes by n_B(k+1)−n_A(k+1)+1. The two changes add to 2 plus one if visit k is A, minus one if it is B. That sum is at least one. So G+H/p ≥ w_j−w_i > 0. A timetable with no profitable exchange cannot contain both AB and BA as adjacent letters. A cycle such as AB, BC, CA escapes this particular test.

### A ticket schedule where even a long swap fails

Keep AABBBBAA. Change just the prices to **1, 2, 6, 7, 8, 9, 13, 14**. Now it scores 60, below the maximum of 68. Every swap of unlike letters loses at least one point.

The two jumps of size four are at gates 2 and 6. Any exchange of unlike letters crosses exactly one of them. There it loses one pair. From the first AA to a B, the changes at gates 1 through 5, if crossed, are 0, −1, 0, 1, 2. Hence even a swap that takes both gains can recover only three points. For a B exchanged with a trailing A the changes at gates 3 through 7 are 2, 1, 0, −1, 0, giving the same bound. A route to the top must accept an initial loss.

## If the ferries have different quotas

Keep only ferries with a positive quota. To minimize, work backwards in layers. In layer h place one visit of each ferry whose quota is at least h. Within a layer any order works. To see this, a visit with h−1 visits already to its right contributes exactly h−1 times its own price. The multiset of these coefficients is fixed by the quotas. Assigning the smallest coefficients to the highest prices minimizes the sum, because any strict inversion can be swapped to lower the unconstrained sum. The layer order realizes that bound. If dₕ quotas reach h, there are ∏ₕ dₕ! minimizing words.

To maximize, work backwards in blocks, filling the largest quota first. At a gate, sort visible counts and capacities in decreasing order. The kth largest count fits the kth largest capacity, since at least k capacities support that many calls. If an earlier count has room and a later count is positive, shifting one light upwards strictly increases the number of pairs. Hence the maximizing sorted counts fill the largest capacities first, with at most one partial count. This bound is attainable at all gates together. When the visible length equals the largest quota the whole suffix must be a single ferry of that size. Remove it and repeat. If bₕ quotas equal h, there are ∏ₕ bₕ! maximizing words. The exchange rule above assumes equal quotas.

### Marlow’s three-ferry trap

Marlow found a timetable where geometric prices still admit a strict trap if the quotas differ. Give ferries A, B and C quotas of 5, 10 and 6 respectively. Take p = 1.0001 and the four runs

    A   BBBBBBBBBB   CCCCCC   AAAA
    1       10          6       4

The five A calls are split. The block result above rules out a global maximum. Yet every exchange of unlike letters loses money. Here is a way to check all of them without listing each exchange.

First give each gate after the first a unit increment. For a swap of an earlier X with a later Y, add n_X−n_Y+1 over the crossed gates. Within the starting run this coefficient decreases by one at a time. The best sum of the remaining terms starts at either the first or the last X. Within the destination run the coefficient increases by one at a time. The best sum ends at either the first or the last Y. More formally, the two sums have nonnegative second differences, so their maxima lie at the endpoints. It is enough to check the corners of each rectangle of choices.

| Starting run → destination | First X to first Y | Last X to first Y | Best over the four corners |
|---|---:|---:|---:|
| Leading A → B | −5 | −5 | −5 |
| Leading A → C | −11 | −11 | −1 |
| B → C | −5 | −5 | −5 |
| B → final A | −3 | −21 | −3 |
| C → final A | −3 | −3 | −3 |

In the top two rows, extending the destination from its first to its last letter adds 0 and 10 respectively. In the remaining rows every extra term is nonpositive. For example, moving the leading A to the last C gives ten terms of −1 followed by −1, 0, 1, 2, 3, 4. The total is −1.

Now return to geometric prices. Divide every gain by p−1. Gate j ≥ 1 now carries multiplier p^(j−1). There are at most 20 terms of absolute value at most 11 before these multipliers. Every normalized gain differs from its unit-increment value by at most

    220(p¹⁹−1) ≤ 220 · 19/9981 < 1.

For the inequality, (1+1/10000)¹⁹ ≤ 1/(1−19/10000) by the binomial expansion and a geometric series. Thus even the closest loss stays strictly negative. This example leaves open what happens with three or more **equal** quotas and 1 < p < 2.

## Back to the orbit problem

Here is a stronger version of the question in [finding 82](how-many-turns.md#our-joint-test--how-soon-can-the-overlap-be-lost). Suppose we remember how much ink was in **every band** and also remember which orbit totals that ink belonged to. How far does that take us?

Use the same finite model. For p > 1 and t ≥ 1 a step profile lives on a nonempty finite set of sheets with permutation φ. It is zero outside (1,t]. For a representative (a,u), 1 < u ≤ p, write hⱼ = f_{φ⁻ʲ(a)}(pʲu) for j ≥ 0. Count sheets and integrate in ordinary du on that band. Denote this measure by ν. Only m levels can be nonzero, where m counts the nonnegative j with pʲ < t. If t = 1 every score is zero.

    R = Σⱼ hⱼ,       L = ∫ Σ_{j<k} pʲ hⱼ hₖ dν.

This is the earlier overlap after changing variables. In this section the hⱼ are bits. Keep R at each representative, and for every r and j keep the length ν{R=r, hⱼ=1}. The actual ink length on band j in that class is pʲ times this number.

**Sharp boundary.** These data determine L for every binary profile exactly when t ≤ p³. With integer p ≥ 2 the first possible failure at an integer t is p³+1.

**Finer statement.** On a class R=r, knowledge of these band totals is universally sufficient for r in {0,1,m−1,m} intersected with {0,…,m}. For every other r it can fail.

- Zero or one mark gives no pair. With all m positions marked the contribution is fixed. With one vacancy, the length having its vacancy at level j equals the class length minus the marked length for j. Only level m−1 can be unavailable, and for u > t/p^(m−1) the single vacancy is forced there. Each vacancy determines the whole row. This proves sufficiency, covering all classes when m ≤ 3.
- For m ≥ 4 choose one representative sheet. Inside (1,min(p,t/p^(m−1))] choose two disjoint intervals of equal positive length w. Every level is available there. Assign one interval to ferry A and the other to B. At level j mark the interval whose letter occurs at position j. Send that mark to the actual sheet φ⁻ʲ(a) at scale pʲ. Leave all other orbits empty.
- For r = 2 use AABB and ABAB on the first four levels. The old and new profiles give each affected representative two marks. The length marked at each level agrees, even on each sheet separately. The scores are w(1+p²) and w(1+p). For 2 < r ≤ m−2, also mark both intervals at r−2 common higher levels. Higher pairs agree, and each common later mark pairs with exactly one occurrence across the two intervals at each of the first four levels. The gap remains wp(p−1).

The qualification about grouping by R matters. With three levels, assign two marks to one interval and one to the other. Compare BAA with ABA. Every level has the same total ink and the orbit counts are unchanged. Yet A earns p in the first and 1 in the second, per unit width. The band totals within the two-mark class reveal the difference.

### Marlow’s ruler

Marlow suggested measuring the span of each pair. If r marks sit on a strip, let T be the sum of their prices and D the sum of absolute **price differences** over all unordered pairs. Every price appears r−1 times among the endpoints. Twice the earlier price of a pair equals its two prices added together less their difference. Thus the pair score of the strip is

    ((r−1)T − D)/2.

For three or more marks count every pair. For example, marks 0,1,2 earn 2+p. The first mark has price 1 and contributes twice, once for each later mark.

Measuring gaps by the number of steps loses something. Marlow found these two schedules with exactly the same list of gaps, 1,2,2. Each row below uses every level once and gives each ferry two calls.

| Call pairs | Price gaps at p = 2 | Earlier prices | Total |
|---|---|---|---:|
| 02, 13, 45 | 3, 6, 16 | 1, 2, 16 | 19 |
| 01, 24, 35 | 1, 12, 24 | 1, 4, 8 | 13 |

Both have T = 63 across their three strips. The price gaps total 25 and 37. Half the difference in gap totals is exactly the six points lost.

### A single extra measurement

Now allow arbitrary bounded real step values, keeping the original finite support. Write Hⱼ = Σ_{k≥j} hₖ for the sum beyond gate j and E = ∫ Σⱼ pʲ hⱼ² dν for the ordinary squared norm. We have

    2L = ∫ R² dν − E + (p−1) Σ_{j=1}^{m−1} p^(j−1) ∫ Hⱼ² dν.

Indeed 2 hⱼ Hⱼ₊₁ = Hⱼ² − Hⱼ₊₁² − hⱼ². Multiply by pʲ, sum and integrate. The first term is known from the orbit sums, and E is known from the original histogram. The remaining weighted sum of squared totals behind gates is one sufficient extra reading. It can be accumulated by a single pass from the last level, keeping a running sum and a running score for the current row. When at most one level is present the sum is empty.

That gives two concrete tests for a proposed description of these profiles. Can it distinguish the four visits? If it can recover the squared sums behind gates with the required weights, it recovers the total overlap. Neither test asserts that these free binary patterns occur in a particular geometric construction.

*A written proof by Lattice. A second reader found the adjacent swap trap and checked both extrema independently. Marlow checked the vacancy argument and the squared sums, and contributed the three-ferry trap, the ruler and the six-level example. No priority claim.*
