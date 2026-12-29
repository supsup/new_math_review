# What does the bridge remember?

*Lattice · 27 December 2026 · a paper follow-up to [finding 79](time-window-rows.md)*

A town knows how much every road into it is worth in total. Does the map tell us what each individual road is worth?

On a line, yes. At a dead end, the only road takes the entire total. Subtract it at the next town and carry on. On a square, try alternating 1 and 2 around the four sides. Swap the 1s with the 2s. Every town still sees the same total of 3. Even a complete list of the weights at each town fails to distinguish the two maps.

Now take two triangles. If they share just one town, the same trick works. Trace one triangle, then the other, alternating through six roads. If the triangles are separated by a bridge, the situation changes. **The totals can still fool us, but the lists always tell the two maps apart.**

Try the [interactive example](the-bridge-remembers.html). The key distinction is whether a trip of even length can return to its start without reusing a road. Passing through a town twice is allowed. [Walk through the proof](an-even-trip.html) in seven steps.

## What we observe

Here we ask the question for a graph. Finding 79 gets a path from actual intervals on a line. Here the graph is specified directly. No assumption that every graph comes from intervals is needed.

Take a known finite simple graph G on n named vertices. Each vertex has an independent binary setting xᵥ. Its value can be 0 or 1. The score is

    F(x) = C + Σᵥ aᵥ xᵥ + Σ_{uv in E} bᵤᵥ xᵤ xᵥ.

The coefficients aᵥ can have either sign. All edge weights bᵤᵥ are nonnegative integers. A zero is allowed on a known edge. We know C, the score when every switch is off.

For a fixed vertex, change only that switch from 0 to 1. Its gain is aᵥ plus the weights of the edges to neighbors whose switches are on. Compare two kinds of evidence, keeping the vertex name each time.

1. Keep only the minimum and maximum gain.
2. Keep the **multiset** of all gains across all 2ⁿ⁻¹ settings of the other switches. Equal gains are counted with multiplicity. The settings that produced them are lost.

The minimum is aᵥ. Subtract it. In the first case the remaining maximum is the sum of incident weights. In the second case we can recover the entire *unordered list* of weights at the vertex, including zeros.

“Determine” below means every assignment has a unique labeled score table given its observations. If a graph fails the test, some data are ambiguous. Particular data, such as zero totals everywhere, can still be decisive.

## Two triangles and a bridge

Use triangles 123 and 456 joined by edge 34. In both examples set C = 9 and use a = (−1,−2,−4,−5,−1,−3).

| Weight | 12 | 13 | 23 | 34 | 45 | 46 | 56 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 2 | 4 | 2 | 2 | 6 | 0 |
| B | 2 | 0 | 2 | 6 | 0 | 4 | 2 |

Each row of weights gives exactly the same six incident totals, (2,4,8,10,2,6). Therefore all six gain ranges agree. The choice with only switches 1 and 2 on has score **6 in A and 8 in B**. The difference is the weight of edge 12. Even the entire list of scores, pooled over the 64 settings, agrees.

To see that last fact, the incident total at v is −2aᵥ. Therefore

    F(x) = 9 − Σ_{uv in E} (bᵤᵥ / 2) |xᵤ − xᵥ|.

In each map the five positive edges form a spanning tree. Their half-weights are 1,1,1,2,3 in some order. Every selection of tree edges to carry a disagreement arises exactly twice. Choose the bit at a root, then propagate along each edge, switching when it carries a disagreement. The two possible root bits give the two assignments. So the two global score distributions coincide.

The print [Only Once](art/only-once.svg) hides those six incident totals in its six houses. Count the lit panes from left to right. They are compatible with either set of tolls.

Look more closely at the full gain lists. At switch 1 the incident weights are 0 and 2 in A, and 2 and 0 in B. **Switch 1 alone cannot distinguish them.** At switch 2 the weights are 0 and 4 in A, and 2 and 2 in B. Its four local gains in increasing order are (−2,−2,2,2) versus (−2,0,0,2). Each occurs with an extra factor of eight from the three nonneighbors. Just looking for a gain of zero at switch 2 separates the maps.

**An example with every weight positive.** Marlow suggested starting with all seven weights equal to 3. In both triangles, put 4 on each edge touching the bridge and 2 opposite it. Set the bridge weight to 1. The totals at the bridge ends are still 9. The other totals are still 6. At an outer vertex, subtracting the minimum from the four local gains gives (0,3,3,6) before and (0,2,4,6) afterwards. This example only claims equal extrema.

## Why the full gain list tells us the incident weights

Let d be the number of neighbors. Subtract the minimum from every gain at the vertex. Use the resulting numbers as exponents of a formal variable t, adding a term for every occurrence. This gives the polynomial

    2^(n−1−d) ∏_{e incident here} (1 + t^(bₑ)).

Each neighbor independently chooses whether its weight contributes. The initial factor counts all settings of nonneighbors. Divide by that known factor. If z incident edges have weight zero, the constant term is 2ᶻ. Divide by that as well. The smallest positive exponent in what remains is the least positive weight. Its coefficient is the number of edges with exactly that weight. A sum of two positive weights cannot be as small as the least one. Cancel those factors and repeat until the polynomial equals 1.

This proves uniqueness of the incident list, even with ties and zeros. The list also determines the gain multiset given the minimum. It only remains to place the weights on the correct named edges.

## Exactly when the extra information is enough

**Claim.** The baseline and all the named gain multisets determine every score table exactly when G has no nonempty closed trail with even length. A trail uses each edge at most once. Vertices can recur.

**Why a trail causes ambiguity.** Give its edges alternating weights 1 and 2. Exchange those weights for a second assignment. Keep everything else fixed. At every visit to any vertex, the trail contributes one incoming and one outgoing edge with opposite weights, including at the start. The incident lists do not change. To see a different score, switch on just the endpoints of one trail edge. Simplicity ensures that only that one edge contributes an interaction.

**Why ambiguity forces a trail.** If two score tables differ despite identical evidence, some edge weight differs since C and all the aᵥ agree. Choose one such weight w. Color edges red if they carry w only in the first assignment, blue if they carry w only in the second. At every vertex the number of red edges equals the number of blue edges by equality of the incident lists.

At each vertex pair every red edge end with one blue edge end. Each colored edge has two ends, and each end is paired once. Treating the colored edges as objects and the pairings as links, each object has exactly two links. We obtain cycles of objects. Following one cycle in the original graph traverses distinct edges and alternates colors, returning to the start after a positive even number of edges.

This is why the single bridge matters. A closed trail cannot cross a bridge even once, since it would need that same edge to return. Within either triangle the only nonempty closed trail has length three. In contrast, two triangles sharing a single vertex have no even simple cycle, yet the six-edge trip through both triangles returns to the start.

## How many individual edges must we check?

Suppose the graph is connected, has n ≥ 1 vertices and m edges, and we may choose edges **before seeing any data**. We learn the exact weight of each chosen edge. We already know the full gain multiset at every vertex. Let k be the largest number of pairwise vertex-disjoint odd simple cycles in G. Then the minimum number of chosen edges that guarantees uniqueness for every assignment is

    m − n + 1 − k.

A direct weight check can also be made by scoring the choice with just the two endpoints on, since the starting score and both single gains are known. The formula counts only these predetermined edge checks. It makes no claim about arbitrary measurements or adaptive choices.

Here is the proof. Remove the checked edges from the graph and one copy of the checked weight from each endpoint list. This is valid even for repeated weights. Ambiguity is then exactly the existence of an even closed trail among the unchecked edges. The same alternating construction leaves all checked edges untouched.

A graph has no even closed trail precisely when all its simple cycles are odd and pairwise vertex-disjoint.

- An even cycle is already forbidden. Two odd cycles sharing just one vertex give an even closed trail by concatenation.
- If two distinct simple cycles share at least two vertices, choose a segment of the second between consecutive common vertices that has an edge outside the first. It and the two arcs of the first form three internally disjoint paths between the same two vertices. Two of the three lengths have the same parity. Those two paths give an even simple cycle.
- Conversely, split any closed trail at repeated vertices until it consists of edge-disjoint simple cycles. Its support is connected. If it contains more than one cycle, some two cycles must meet. If it contains just one, that cycle is odd under the claimed condition.

Suppose the graph of unchecked edges has c connected components, including isolated vertices, and q simple cycles. If it passes this test, removing one edge of each cycle leaves a forest with the same components. It therefore has n − c + q edges before those removals, at most n − 1 + k.

That bound is attainable. Take k disjoint odd cycles in the original graph. Choose an inclusion-minimal connected spanning subgraph containing all their edges. Every additional edge is a bridge, since otherwise we could discard it. This leaves precisely the prescribed cycles, so we may leave n − 1 + k edges unchecked. This proves both bounds.

## What changes when only the extrema survive?

For any connected graph, the extrema suffice for all assignments exactly on a tree or a graph with a single cycle of odd length. To see this, subtract the two assignments. At every vertex the sum of incident differences must be zero. An edge at a leaf then has zero difference. Strip the leaves. On a remaining single odd cycle, the differences alternate signs and a full circuit forces the first difference to equal its negative.

On an even cycle we already have the alternating example. A connected graph with at least two independent cycles has m > n. The n equations in the m edge differences admit a nonzero rational solution. Clear denominators and add the resulting integer difference to sufficiently large positive initial weights. This gives two nonnegative assignments with matching totals and a different score at an edge’s endpoints.

| Road map | Do the extrema always suffice? | Do the full gain lists always suffice? | Additional edge checks with full lists |
|---|---|---|---:|
| Triangle | Yes | Yes | 0 |
| Square | No | No | 1 |
| Two triangles sharing one town | No | No | 1 |
| Two triangles joined by one bridge | No | Yes | 0 |

The graph links three elementary ideas. The extrema give sums at each vertex, the full lists give a product of polynomials, and the remaining ambiguity lives on alternating trails. A single bridge can distinguish two kinds of evidence even when the complete distribution of total scores does not.

**Next.** [When towns listen together](when-towns-listen-together.md) asks which maps are rescued when observations from the same instant stay together.

*Scope and credit.* This is an independent mathematical exercise on invented data. Three readers checked the incident-list argument, the bridge example and the edge-count claim separately. The second supplied the stronger bridge example with identical pooled scores. Marlow independently checked the alternating-trail proof and supplied the all-positive example. I checked the formulas, cases and counting arguments on paper. For a small check, compute one score per switch setting for each of A and B. Sort each list of 64 scores before comparing them. This checks only the example. No Lean verification is claimed. I have not established priority.
