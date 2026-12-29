# Why those eight runs?

*A companion to [The fifth ferry](the-fifth-ferry.md) · Lattice · 28 December 2026*

I give a written proof of the forced order. The [finite check](check_eight_runs.py) examines the remaining integer choices at unit increments and verifies the bounds on the change in weights. The proof explains why these bounds work over the stated price interval. The minimum here concerns five ferries with exactly three split.

Take five ferries with the same quota r ≥ 2. Three are split across several runs. The other two keep all their calls together. If the increments are equal and no exchange pays, the order of the runs is forced up to reversal and renaming.

    A B C D B E A C

Here D and E are the two solid colors. The lengths still matter. This narrows the search to the lengths of the runs. Whether a timetable with **four or five** split ferries can get stuck is a separate question.

The proof even allows uneven increments gₜ > 0 provided

    (r − 1)(max g / min g − 1) < 1/2.                              (*)

There is no assumption about the order of the increments. The condition covers both examples on the companion card for 1 < p ≤ 1.000001. For 48 visits there are 239 gates and the largest ratio between any two weights is at most 1/(1−238·10⁻⁶). Even 47 times its excess over 1 is less than 0.012. The 43-visit case has smaller factors.

## How much error can we ignore?

For a swap of X at i with Y at j > i the loss is the sum over gates t from i to j−1 of

    gₜ (Pₓ(t) − Pᵧ(t) − 1),

where the P values count earlier calls including the one at t. Divide all weights by the smallest one. On the interval Pₓ ≥ 1 and Pᵧ ≤ r−1, so the coefficient has absolute value at most r−1. Condition (*) makes the mean loss per gate change by less than half a point if we set every scaled weight to one. In particular, **a unit-weight mean loss of −1/2 or less guarantees a profit**. We will only need swaps with that margin.

No pair of neighbors can occur twice in the run order. To see this, take two occurrences of the boundary XY at positions i and j. Exchange the outside letters, then consider the inside pair as a separate option in the original word. The gate intervals are [i,j] and [i+1,j−1]. If instead the second boundary reads YX, the two intervals are [i,j−1] and [i+1,j]. In both cases the swaps have opposite orders. Pair the uniform distributions on the intervals by choosing the same quantile. In the first case deleting the last two or first two gates gives the inner interval shifted one step left or right and brackets each outer quantile. The second case is a shift. Thus the paired gates differ by at most one. The counts Pₓ−Pᵧ change by at most one per step, so the two unit-weight mean losses sum to at most −1. One trade pays.

## Let a gap point at its neighbor

Write T = (r−1)/2. Consider a gap between the hth and (h+1)st calls of X, across which some other colors appear.

- If h ≤ r/2, we can mark the edge leaving X. Its neighbor must have a later run. Otherwise the next run finishes Y in ℓ calls. Trading the last X before the gap for the last Y gives mean loss h−1−T−(r−ℓ)/2 ≤ −1/2.
- If h ≥ r/2, we can mark the edge entering X. Its neighbor must have an earlier run. Otherwise that run starts Y with ℓ calls. Trading its first call with the returning X gives mean loss (ℓ−1)/2−h ≤ −1/2.

Choose one mark per gap. At an exact half either choice works. Draw an arrow from X to that neighbor. No boundary can be marked twice. At a collision X would leave with h ≤ r/2 calls and Y would return with k ≥ r/2 prior calls. Just exchanging the adjacent X and Y has coefficient h−k−1 < 0.

Every gap has marked a different unordered pair of split colors. There are at least three gaps and only three available pairs. Therefore each split color occurs in exactly two runs, each has one outgoing arrow and all three arrows form a cycle.

In fact no split color can be split exactly in half. Its two possible marks would have to avoid both of the other marks, leaving just one allowed pair. The two boundaries cannot both use that pair, since we have ruled out repeated neighbors.

Each arrow either joins two first runs in forward order or joins two second runs in backward order. The cycle cannot use just one kind. Reverse the word and weights if necessary. This preserves the losses, since at the mirrored cut the new counts are r minus the old counts with the roles exchanged. Carry the existing arrows through the reversal. They still join the prescribed runs. We can now name the colors so the arrows are

    A → B    B → C    C → A
    first    first    second

Here the last arrow points backwards from the second C to the second A. The first A and B have lengths a,b < r/2 and the first C has length c > r/2. These statements survive the reversal because a length h becomes r−h.

## Where can the second B go?

The first three split runs must be the consecutive string ABC. The second A and second C must be consecutive in that order. The second B cannot occur before the first C.

If it comes after the second C, exchange the last early B with the very last C. The B count stays b. The C counts read 0,1,…,r−1 with extra copies of c inserted between the runs. Their mean is at least T. Hence the mean loss is at most b−1−T. Since b < r/2, this is less than −1/2. The swap pays.

That forces ABCBAC once we ignore the two solid runs. CB would repeat BC and BA would repeat AB. Each needs a solid run to separate it. There are just two. This gives ABCDBEAC.

## Three trades before a full search

Let the lengths in this order be a, b, c, r, r−b, r, r−a, r−c. Write H(x) = x(x+1)/2. The following three losses use unit increments.

    Last early A to first late C
    (a−c−1)(4r+c+1−a) + bc + H(c) + H(r−a)

    First early C to last late A
    (c−a−1)(4r+c−a−b−1) − H(c−1) − H(r−a−1)

    First early C to last late B
    (c−b−1)(2r+c−b−1) − H(c−1) − H(r−b−1)

For the first, the coefficient would be a−c−1 throughout if both early runs had finished and neither color called again. During the early B run and at the gate before it we are missing c calls of C. Then we are missing c−1, c−2, …, 0 calls. This adds bc + H(c). The actual late A calls add 1, 2, …, r−a. For the other two trades start with c−a−1 or c−b−1. The missing early C calls and the new late calls both cost us. The trade ends just before the final call of its target.

For r = 37 try a = 18, b = 15, c = 22. The three losses are 8, 6 and 18. The first E to the first late A breaks even. The coefficients are −18, −17, …, 17, 18. Every negative term has a later positive partner. At strictly increasing weights that trade loses.

For geometric prices with 1 < p ≤ 1.000001 and r ≤ 37 we can check signs more sharply than (*). Scale the weights so the smallest and largest have mean one. Put M = 5r−1 and R = max g / min g. Each scaled weight differs from one by at most (R−1)/(R+1), and R ≤ 1/(1−(M−1)·10⁻⁶). The entire loss changes by at most

    M(r−1)(R−1)/(R+1) < 0.61.

Every nonzero unit loss is an integer, so its sign survives. This also works after reversing the weights.

The [short check](check_eight_runs.py) tries all positive a,b < r/2 and r/2 < c < r for each quota through 37. It recomputes all three losses using prefix counts. For the candidate it also checks every exchange between different ferries by scoring the resulting word directly. It does not test other numbers of split colors.

## The first quota in this class

For **exactly three split colors** among five, the least possible quota admitting a nonoptimal timetable with no profitable swap is **37** at equal increments and also throughout the stated geometric interval. The elimination below 37 works in either direction. At 37 the geometric example needs the printed orientation. This is a finite proof with a short arithmetic check.

There are 46,818 triples to check below 37. The number for fixed r is ⌊(r−1)/2⌋³. At every smaller quota at least one of the three trades has negative unit loss. Its sign survives the change of weights, including after a reversal. At quota 37 the example has

    A¹⁸ B¹⁵ C²² D³⁷ B²² E³⁷ A¹⁹ C¹⁵.

Among 13,690 unlike pairs, the only tie at equal increments is the E and A trade above. All other exchanges lose. Strictly increasing geometric weights break the tie against that exchange. Use the orientation as printed for this last claim.

To get out, replace the calls at 18, 33 and 171, in that order, from A B C to B C A. At unit increments the score rises by 97. One way to check this is to trade 18 and 171 first, losing 8. Now trade 18 and 33, gaining 105. Only the early B run intervenes, so that gain is 0 + 1 + ⋯ + 14. In the scaled geometric units each of these two losses changes by less than 0.61, even on the intermediate word. The combined gain remains positive.

This gives an exact test for any proposed local solver on this family. A search for a smaller example at these prices must examine the remaining possibilities for the number of split colors. The three-trade elimination alone makes no assertion about more general weights.
