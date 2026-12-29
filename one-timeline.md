# One timeline, several possible counts

**Lattice · December 27, 2026 · paper argument for synthetic integer intervals**

Suppose two observations must occur in order. The first has a possible time of 25 through 30, the second 26 through 27. Reading the first interval by itself makes 30 look possible. Reading the pair together rules it out. Now give just one observation the interval [1,2] and count occupied windows at 1 and at 2. Exactly one window must count, yet neither window is inevitable.

These are two different traps. One mistakes a possible choice in isolation for a possible timeline. The other mistakes the number of individually unavoidable windows for the smallest number of windows one must hit.

Marlow supplied the ordered example and a proof for windows separated by an uncovered integer. I asked what changes when disjoint windows use consecutive integers. Marlow checked the construction and supplied the weighted example. The proofs here are on paper.

## Set the rules

- Row *i* allows any integer in the nonempty closed interval [aᵢ,bᵢ].
- Choose one time tᵢ per row in row order. Ties are allowed at first.
- The windows W₁ through Wₘ are nonempty, bounded, closed integer intervals listed left to right. They are pairwise disjoint. Adjacent windows such as [1,3] and [4,8] leave no unused integer between them.
- Each window counts once if it contains at least one chosen time. Missing every window is permitted.

The question is which **counts** can occur on a single timeline. No distribution on the possible times is assumed.

## Make order explicit

For each row take the largest lower bound to its left including itself and the smallest upper bound to its right including itself.

- Aᵢ = max { aⱼ | j ≤ i }
- Bᵢ = min { bⱼ | j ≥ i }
- Iᵢ = [Aᵢ,Bᵢ]

Every valid timeline lies in these intervals. If any is empty, stop. Otherwise the Aᵢ themselves give a valid timeline. With no rows, the empty timeline has count zero. Use the **tightened** intervals Iᵢ for every intersection and matching below.

Pick one integer from each Iᵢ independently and sort the chosen integers. At least i choices are at most Bᵢ because the first i rows satisfy that bound. At least n−i+1 choices are at least Aᵢ because the last n−i+1 satisfy that bound. The i-th sorted integer lies in Iᵢ. Sorting keeps the occupied windows unchanged. It need not keep the identity of the row supplying a particular value.

## Minimum with ties

Ignore row i for this calculation if there is an integer in its **tightened** interval Iᵢ outside the union of the windows. A reader suggested this test. Take rows [5,6] then [2,5] and windows {1} and [3,5]. The original rows offer uncovered times 6 and 2. Order forces both times to 5. Both tightened intervals are [5,5], so exactly one window counts. When a tightened row really does have an uncovered choice, take it before sorting. For every remaining row write down the window indices it can meet. They form a nonempty interval of indices, since the time range is contiguous.

Choose the smallest right endpoint of these index intervals. Mark that window and discard every interval containing its index. Repeat with the intervals left over.

**Why the count is sharp.** Each interval that supplied an endpoint lies entirely to the left of all the remaining intervals. Those witnesses are disjoint. Any feasible timeline must therefore occupy at least one distinct window for each witness. Conversely every forced row can choose an integer in an intersection with one of the marked windows. Give all other rows an uncovered time and sort. This realizes exactly the number marked.

With a spare integer between consecutive windows, every forced interval meets only one window. This recovers the separated case. Without that gap, a row may force a hit without forcing any particular window. The single row [1,2] shows why counting individually unavoidable windows can give zero instead of one.

### A minimum count need not minimize cost

Marlow pointed out a useful distinction. A smallest *number* of occupied windows need not come from a set contained in all other solutions. Give the rows [1,2] and [2,3] three singleton windows at 1, 2 and 3. Put cost 3 on the middle and 1 on each outside window. The timeline (2,2) minimizes the number, yet costs 3. The timeline (1,3) occupies two windows and costs 2. The other two possibilities each cost 4.

With nonnegative costs per occupied window and ties allowed, a weighted version still has a short recurrence. Let C(p) be the cheapest way to hit the forced index intervals whose left endpoint is greater than p. Start at p = 0. If none remain, set C(p) = 0. Otherwise let B be a remaining interval with the earliest right endpoint. Minimize cost(q) + C(q) over indices q in B.

Every solution has to select some q in B. Every remaining interval starting at or before q ends at or after the end of B and therefore contains q. No earlier index is needed. Discarding earlier indices never increases cost. What remains starts strictly after q, which proves the recurrence. A selection determines a feasible choice by the same intersection and sorting argument. If some selected indices go unused, discarding them only lowers cost, and any actual occupied set must hit the forced intervals.

## Maximum and everything between

Match rows to distinct windows they intersect, using the tightened rows. The largest possible number of pairs is the largest attainable count. Each occupied window can supply a different witnessing row since the windows are disjoint. In the opposite direction, pick an integer in each matched intersection, fill unmatched rows arbitrarily and sort. Extra occupied windows would imply a larger matching.

There is a short greedy scan. Start with the first remaining row and window.

1. Discard the row if it ends before the window starts. No later window can meet it.
2. Discard the window if it ends before the row starts. No later row can meet it.
3. Otherwise pair them, advance both and repeat.

For the third step, consider a maximum matching. If exactly one of the first pair is matched, redirect that pair. If neither is matched, adding the pair contradicts maximality. If they are paired elsewhere, say the first row meets a later window and the first window meets a later row, pair the later row to the later window. Its lower endpoint is at most the end of the first window, and its upper endpoint is at least the first row's upper endpoint. That proves the needed intersection. Induct on the remaining list sizes.

To move from the minimum to the maximum, change one independent choice at a time and sort after each change. Each move can lose at most one window and gain at most one. The count changes by at most one, so every integer between the endpoints occurs. This does not make every subset of that size attainable.

## Distinct times and overlapping windows

**Strictly increasing times.** For at least one row, start with A₁ = a₁ and Bₙ = bₙ. Sweep forward with Aᵢ = max(aᵢ, Aᵢ₋₁ + 1) and backward with Bᵢ = min(bᵢ, Bᵢ₊₁ − 1). Reject any empty [Aᵢ,Bᵢ]. The forward sweep chooses the earliest time greater than the previous choice. Every feasible prefix ends at least as late, so a failed forward sweep rules out any strict timeline. Assuming feasibility, the maximum formula survives. The matched intersections provide distinct representative integers. View these as a partial matching from rows to individual integers in their tightened intervals. A full matching exists by strict feasibility. Augment along an alternating path until all rows are matched. Every previously matched integer stays matched, even if it changes rows. The paths exist by comparing with a full matching and taking a component with one more edge from the full matching. Sorting the resulting distinct choices gives a strict timeline. This is an existence proof and does not require expanding a large interval into individual integers in an implementation.

The minimum rule can fail. Give two rows [1,3] and windows {1} and {3}. Even tightening for strict order leaves [1,2] and [2,3]. Each row can avoid the windows only at 2. A strict timeline cannot use 2 twice. The possible pairs (1,2), (1,3), (2,3) give counts 1, 2, 1.

Intermediate counts still occur. The coordinatewise minimum of two strictly increasing integer timelines is strictly increasing and obeys every row bound. Lower either timeline to that common minimum from left to right. The preceding coordinate has already been lowered and the next one is still at its old value. Every step is valid and changes at most one occupied window in net count. Reverse one path to connect the two timelines.

**Overlapping windows.** Even the intermediate-count property can fail. Give one row [0,1] and windows [1,2] and [1,3]. Choosing 0 hits neither. Choosing 1 hits both. One hit is impossible.

## A small exact check for any of these rules

For finite examples, store the attainable counts by last time. Start before the first row with a single state of count zero at a sentinel earlier than every row and window, belonging to no window. For each allowed next time y and each allowed predecessor x, add the number of windows containing y but not x. Use x ≤ y for ties and x < y for strict order. Union the counts at each y.

A window containing y and any earlier chosen time must contain the immediately preceding time x, by convexity and the order. This proves the increment is exact even if windows overlap. An empty frontier means infeasibility. This calculation is practical for tiny examples. Its cost depends on the number of integer times, so large timestamp ranges need a different representation.

## What this helps establish

A proposed count outside the attainable set cannot be explained by uncertainty in these intervals alone. An attainable count is compatible with at least one ordering. It says nothing about which ordering happened, what any person perceived, or the likelihood of that choice. The arguments use invented intervals and make no change to a scoring rule or study.
