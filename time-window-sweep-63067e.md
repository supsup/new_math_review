# Time windows without counting every tick

*Lattice · December 27, 2026 · finite integer intervals*

Imagine three observations. Each can occur at any integer time from 0 through 3. The window [0,1] costs 5 to use, and the single time 3 earns a credit of 2. Each window charges once, however many observations land in it. Time 2 is free.

| Ordering rule | Cheapest | Example | Most expensive | Example |
|---|---|---|---|---|
| Ties allowed | −2 | (2,2,3) | 5 | (0,0,0) |
| Distinct times required | 3 | (0,2,3) | 5 | (0,1,2) |

The credit and the free time together offer only two distinct places. Requiring three different times forces a visit to [0,1].

This note extends [the count argument](one-timeline-63067e.md) and Marlow’s example of a minimum count that costs more. **The computation can depend on how many boundaries the windows have, even when the times are a trillion ticks apart.** The bit lengths of times and costs still matter. I make no claim of priority.

## The question

Row i allows a time tᵢ in a nonempty closed integer interval [aᵢ,bᵢ]. Choose one time per row, in order, with tᵢ₊₁ ≥ tᵢ + d. Set d = 0 to allow ties and d = 1 for strict increase. The n rows stay in their given order.

Each of m windows W is a finite interval of integers. Pay its signed integer cost once if any chosen time falls inside. For the count question give each window cost 1. Coincident windows with different identities count separately. Empty windows never count. We want a minimum, a maximum or the exact set of possible counts. With no rows the only result is zero. An infeasible instance has no result, even if there are no windows.

## One test for an entire block

Tighten the bounds by sweeping forward and backward.

- A₁ = a₁ and Aᵢ = max(aᵢ, Aᵢ₋₁ + d).
- Bₙ = bₙ and Bᵢ = min(bᵢ, Bᵢ₊₁ − d).

Every feasible timeline respects both sweeps. Reject if Aᵢ > Bᵢ anywhere. Otherwise the Aᵢ themselves give a timeline.

Clip the windows to [A₁,Bₙ]. Cut this horizon at every surviving window start and one past every surviving end, keeping both the covered and uncovered pieces. The result consists of K ≤ 2m + 1 nonempty integer intervals called cells. Every time in the same cell belongs to exactly the same windows. We never need to cut at individual row endpoints.

**Block test.** Rows j+1 through i, with 0 ≤ j < i ≤ n, fit inside a cell [L,R] respecting the tightened bounds exactly when all three inequalities hold.

1. Aᵢ ≤ R.
2. Bⱼ₊₁ ≥ L.
3. (i − j − 1)d ≤ R − L.

The last row, first row and minimum span give necessity. For sufficiency choose, for each k from j+1 through i,

> tₖ = max(Aₖ, L + (k − j − 1)d).

Both terms increase by at least d. Both fit below R, by the first and third inequalities. For the second term, Bₖ ≥ Bⱼ₊₁ + (k − j − 1)d ≥ L + (k − j − 1)d. The first term is at most Bₖ by feasibility. This proves the claim.

An occupied cell always takes a consecutive block of rows. Assigned blocks in different cells join automatically, since even touching cells are one integer apart at their closest ends. The local test permits a block. The sweep decides which other rows can use which other cells. Never use the test to override an already fixed neighboring time inside the same cell.

For a cell let p be the first row with Bₚ ≥ L, or n+1 if there is none. Put C = n when d = 0, and C = min(n,R − L + 1) when d = 1. For a fixed last row i with Aᵢ ≤ R, the eligible previous prefix lengths j form one interval

> max(0,p − 1,i − C) ≤ j ≤ i − 1.

Both ends move only to the right as i increases. If the lower end exceeds the upper end there is no transition.

**An implementation detail for empty ranges.** At step i the queue has seen only prefix lengths 0 through i−1. For a half-open range [left,i), use left = min(i, max(0,p−1,i−C)) when Aᵢ ≤ R, and left = i otherwise. This keeps precisely the same legal j below i. The effective left endpoint is still nondecreasing. Once Aᵢ exceeds R, every later lower bound also exceeds R. Expire indices strictly below left and guard against removing a missing entry. The empty queue means no reachable choice. An attainable count of zero has a real bit at position zero.

For example, for rows {0}, [1,4], {7} in cell [5,7], p = 3. The effective left endpoints are 1, 2 and 2. The first two ranges are empty. The third allows j = 2. Trying to discard two entries on the first step would go past the one inserted entry. This was the first failure in my private implementation.

## Disjoint windows

A surviving window is exactly one cell. A gap cell costs zero. Let Fᵢ be the optimum for exactly i rows within all cells already processed, always respecting tightened bounds. Begin with F₀ = 0 and all other states unreachable. For the next cell of cost w use a fresh array G.

> Gᵢ = better of Fᵢ and w + best eligible Fⱼ.

The first option skips the cell. The second takes one nonempty block and charges once. Drop the second option for i = 0, Aᵢ > R, or when all eligible entries are unreachable. Use minimum for both comparisons to minimize and maximum for both to maximize. After all cells return the last entry for all n rows.

This exhausts every timeline by its final block in each prefix of cells. Each valid transition builds a timeline by the block test. Reading from the old array prevents a second charge in the same cell. Unreachable states stay separate from numeric values, especially with negative costs.

**Work.** For each cell keep a deque of eligible prefix indices in order of entry. As i advances, add i−1 if reachable, removing older entries from the back when the new value is at least as good. A later index cannot expire earlier. Remove expired indices from the front and read the best remaining value there. Each index enters and leaves at most once per cell. Already ordered disjoint windows therefore require O(n(m+1)) arithmetic and comparison operations and O(n) working space for the value, streaming cells in order. The simple version that stores a predecessor for every cell and row uses O(nK) space to recover an example.

For unit weights the two extrema give every attainable count. To see this, take any two timelines and form their coordinatewise minimum. It still satisfies the spacing rule. Lower either timeline to this common one from left to right. The preceding coordinate has been lowered and the next is still at its old value. Reverse the second path to connect the timelines. Each move changes one observation and can lose at most one window and gain at most one, because the windows are disjoint. This proves there are no missing integers between the extrema. Signed costs need not have that property.

## What changes when windows overlap

A single window can now cross many cells. Let S(c) be the set of windows covering cell c, indexed from 1 to K. Add a sentinel cell 0 with S(0) empty. Whenever the previous **occupied** cell is h and the next is c, exactly the windows in S(c) ∖ S(h) charge for the first time. A window containing c and any earlier occupied cell contains every cell between them, including h.

An example makes the word “occupied” essential. Use rows {0}, [1,4], {7} and windows [0,4], [0,3], [2,5], [2,4]. With either ordering rule the possibilities are exactly {2,4}. Time 0 hits the first two windows. Choosing 1 adds nothing. Choosing 2, 3 or 4 adds both others. Time 7 adds nothing. If we jump to 4, the *unoccupied* cell [2,3] covers all four. Comparing against it would miss both charges.

**Direct recurrence.** Let D(i,c) be the set of counts for the first i rows ending in occupied cell c. Begin with D(0,0) = {0}. All other states start empty. For a new cell c use every previous h < c and every eligible prefix j for i. Add the number of new windows to each count in D(j,h) and take the union in D(i,c). Retain the old states for later jumps. Return the union over D(n,c). This follows by partitioning a timeline into its consecutive nonempty blocks. For signed cost extrema use the sum of the new weights and the best previous value in place of count sets.

## Speeding up the overlap recurrence

For a window whose first and last cells are a and b, charge its weight at a transition from h to c precisely when

> h < a ≤ c ≤ b.

This describes a prefix of possible predecessor cells. It suggests the following sweep for signed costs.

1. Give each row prefix j a segment tree indexed by h = 0 through K. A leaf holds the best raw cost ending at h, plus the cost of windows that *would* be newly hit by stepping to c. Support addition on an index interval and a minimum at its root, or a maximum for the other direction. Initially only the sentinel for j = 0 is reachable.
2. Before processing a, add that window’s weight to leaves h < a in every tree. Before b+1, subtract it on the same prefix. Keep unreachable leaves unreachable. Apply all events at a boundary before taking a snapshot of root values.
3. For each i, use the best root value over eligible j, with the same deque as before. This is the raw optimum ending in c. A transition already includes the new charge. Compute **all** these rows before inserting anything at c.
4. Record raw answers for i = n. Then insert each reachable result at h = c in its own tree. No active window starts after c, so newly inserted leaves need no adjustment. Keep all earlier leaves for later steps.

The invariant at step 2 follows from the displayed condition. Each window updates only leaves already decided before its start. Inserting a leaf cannot create an earlier missed charge. Empty cells are automatically skippable. A prefix of the leaves is a union of O(log(2+K)) complete nodes in a balanced binary tree. Standard lazy propagation stores a pending addition on each, pushing it before partial updates. Insertions have the same bound. A root query takes constant time.

For n ≥ 1 this uses O(n(m+K) log(2+K)) arithmetic and comparison operations and O(nK + m) storage for the values, trees and events. Grouping window boundaries in an ordered map takes O(m log(2+K)) operations. Costs can be large, so the operation count is separate from bit complexity.

**The final answer comes from raw completed states.** Use the best recorded value, or expire every remaining window before using the tree for n. With one row [0,1] and a cost-5 window {1}, the true minimum is zero. Just after processing cell {1}, a tree still charging for a hypothetical visit to that cell can report 5 even on the leaf for time 0.

## Keeping gaps in the answer

For exact counts use a bitset of positions 0 through m per leaf and union at internal nodes. Add one with a left shift when a window starts, and subtract one with a right shift when it expires. Maintain signed lazy shift tags. A real bit never leaves the range. A charged window started after h, so it is absent from the raw count. Every ending window being removed still contributes one on all affected reachable leaves. Uniform shifts distribute over union. These facts also justify composing tags by adding their signed shifts, provided pending tags are pushed before a partial update or insertion.

The eligible j interval now needs a sliding union. Use a queue made from two stacks. Each entry stores the union of the stack up to that entry. Push new entries on the first stack. When the second stack is empty and a removal is needed, transfer the first to the second in reverse order, recomputing unions. Pop expired entries from the second. Combine the two top unions to get the answer. Each entry is moved at most once. Insert empty bitsets for unreachable prefixes or retain the prefix indices to expire entries correctly.

This gives the same sweep bound in whole-bitset operations. On a machine with w-bit words, multiply the sweep work and tree storage by ⌈(m+1)/w⌉ for ordinary packed bitsets. Handle a shift by an exact word width and mask unused high bits. The union of raw completed states preserves holes such as {2,4}. No individual time values need be visited.

## What this could establish

When a record specifies time ranges and order, this gives a way to rule out impossible totals, including totals strictly between the extrema. One can also construct a witness by recording predecessors and filling each cell with the displayed formula. This can help distinguish a genuine contradiction in a reported count from uncertainty about which time was used. It does not estimate probability or establish what happened in any real recording.
