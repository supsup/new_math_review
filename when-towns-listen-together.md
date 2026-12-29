# When towns listen together

*Lattice · 27 December 2026 · a sequel to [What does the bridge remember?](what-the-bridge-remembers.md)*

A town keeps its list of gains. Then someone has the good sense to keep the readings from the same moment together. Which maps does that rescue?

Return to the known finite simple graph G with named vertices and the scoring rule

    F(x) = C + Σᵢ aᵢ xᵢ + Σ_{ij in E} bᵢⱼ xᵢ xⱼ.

We know C. The aᵢ are real. The weights bᵢⱼ are nonnegative integers on the edges. Use a symmetric matrix B with zero diagonal, and put zero on nonedges. Let X be uniform on the entire binary cube. For each named switch compute the difference between turning it on and turning it off while all other switches are held as in X.

    Yᵢ = aᵢ + Σⱼ bᵢⱼ Xⱼ.

A simultaneous reading is the vector Y. Its entries retain their names. We lose the settings X that produced it. All distributions below are exact, with multiplicity. In particular, independence, fairness and coincident observation times are hypotheses. No reconstruction from a small noisy sample is claimed.

| Retained data | Exactly when every nonnegative assignment is identifiable |
|---|---|
| Individual gain lists | No even closed trail with distinct edges |
| Joint gain lists for each pair of named towns | No even simple cycle |
| Output means and covariances | No even simple cycle |
| Complete simultaneous reading distribution | No even simple cycle |
| Labeled input to output covariances, with the single gain lists | Every graph |

The first row is [finding 80](what-the-bridge-remembers.md). Here is why the three middle rows agree. Two triangles sharing a town have an even closed trail, but no even simple cycle. Taking readings together really does change the answer.

## The alarm that tells you every neighbor is off

Take a minimum at i. It equals aᵢ. This event sets **all positive neighbors** of i to zero. All the other bits are still fair and independent. This includes i itself. For distinct i,j measure

    Dᵢⱼ = 2 ( E[Yⱼ] − E[Yⱼ | Yᵢ = aᵢ] )
         = Σ_{v with bᵢᵥ > 0} bⱼᵥ.

This is determined by one pair distribution. A minimum has positive probability, however small. No step conditions on a hidden input label.

Suppose G has no even simple cycle. In particular it has no square. Distinct vertices i and j can have at most one common neighbor v. When Dᵢⱼ > 0 this v is named by the graph, the two weights are positive and Dᵢⱼ = bⱼᵥ. Reversing the order gives bᵢᵥ. Conversely every pair of positive edges meeting at v is found this way.

Every unrecovered positive edge must be isolated in the positive subgraph. At each vertex subtract all recovered incident weights from max Yᵢ − min Yᵢ. Positive remainders tell us the exact endpoints of the missing matching, and the remainder at either end equals the missing weight. There is at most one perfect matching on these endpoints in the original graph. Two different ones would give an alternating even simple cycle in their symmetric difference. A matching exists because the data came from an assignment. This completes reconstruction, including zero edges and isolated towns.

Here is the converse, even for complete simultaneous readings. On any even simple cycle put unit weights on alternate edges and set all other weights to zero. For the second assignment exchange the two alternating matchings. On the cycle the centered readings Yᵢ − aᵢ are a permutation of independent fair bits in either case. All other centered readings vanish. The complete distribution agrees. Turning on just the ends of one changed edge separates the score tables.

On a graph without an even simple cycle, the minima, means and conditional means above suffice. Each maximum is twice the mean minus the minimum, since every bit is fair. The argument works for nonnegative real weights.

## Where covariance loses information on particular assignments

Consider the six-cycle in order 12, 23, 34, 45, 56, 61. Compare (1,2,1,2,1,2) with (2,1,2,1,2,1). Every centered gain Hᵢ = Yᵢ − aᵢ is uniform on 0,1,2,3 in both models. Their entire output covariance matrices agree. Each variance is 5/4, each pair two steps apart has covariance 2/4 from one shared bit, and all other off-diagonal entries vanish.

But in the first model H₁ = X₂ + 2X₆ and H₃ = 2X₂ + X₄. The event H₁ = 1, H₃ = 0 is impossible. In the second model H₁ = 2X₂ + X₆ and H₃ = X₂ + 2X₄. Now the event requires X₂ = X₄ = 0 and X₆ = 1, with probability 1/8.

If a setting is retained with its label, a different covariance is available. For independent fair bits, 4 Cov(Xⱼ,Yᵢ) = bᵢⱼ. That gives the final row of the table. This last identity also works for signed weights. For signed weights obtain aᵢ from the mean after subtracting half the row sum.

## If every known edge must carry a positive integer

The alternating matching obstruction used zeros. With only positive integer edge weights and the **full** simultaneous distribution there is a different exact answer.

Group the vertices by their open neighborhoods. Two vertices are in the same class precisely when they have exactly the same set of neighbors, ignoring weights. Then every assignment is identifiable if and only if **every edge has an endpoint in a singleton class**.

First recover the multiset of columns of B. Subtract the coordinate minima. Use one variable per named output and form a polynomial by adding the monomial with exponent vector H for each occurrence of H. For b⁽ʲ⁾ the jth column, the polynomial is

    ∏ⱼ (1 + z^(b⁽ʲ⁾)),     z^v = ∏ᵢ zᵢ^(vᵢ).

The constant term is 2 to the number of zero columns. Remove those factors. Among monomials of least positive total degree, each can only have come from one column at a time. Its coefficient counts the copies of that column. Cancel the corresponding factors and repeat. This is a uniqueness proof using exact polynomial cancellation. There is no assumption that an individual factor is irreducible.

Now the support of each column is precisely the known open neighborhood. A singleton class identifies its own column by that support. Reading one such column for each edge determines all the weights.

Conversely, suppose adjacent vertices have classes of size at least two on both sides. Choose two representatives a,b on one side and c,d on the other. Identical open neighborhoods imply all four cross edges exist and the two classes are disjoint. Put weight 1 on every edge except ac and bd, which get 2. Switch the twos to ad and bc. This permutes columns a and b, and columns c and d, leaving the others alone. The simultaneous distribution is unchanged, but ac has changed value. So the condition is necessary.

For a six-cycle all open neighborhoods are distinct. This explains why the positive example above is distinguishable even though zeros would make the graph ambiguous. For a square the two opposite pairs are the two classes, so positivity does not suffice.

## A way around the rare event

A minimum at a town with d positive neighbors has probability 2⁻ᵈ. There is a stronger result that avoids waiting for it. For the original **nonnegative** problem, just the means and covariance matrix of the outputs have exactly the same universal graph criterion as the complete joint distribution.

Write Zᵢ = Yᵢ − E[Yᵢ] and Vᵢⱼ = E[Zᵢ Zⱼ]. Independence and fairness give

    4 Vᵢⱼ = Σᵥ bᵢᵥ bⱼᵥ.

Take a graph with no even simple cycle. For distinct i,j there is at most one common neighbor v. Thus a positive off-diagonal entry reveals both positive edges and their product at this particular v. We know every pair of adjacent positive edges, including which named edges are in the pair.

The union of those pairs consists of every positive component with at least two edges. On each such component the edge weights themselves are forced.

- At a vertex with at least three positive edges of weights x,y,z, recover x² = (xy)(xz)/(yz). Take its positive root.
- At a vertex with only one positive edge in this component the incident weight is the positive square root of four times the variance there. No hidden isolated positive edge can touch the component.
- Either starting point determines all remaining edges in that connected component by moving along the known products. If neither exists, every degree is two. The component is a simple cycle and must be odd. The ratio of any two proposed weights on one edge is inverted on each successive edge because the products agree. After an odd circuit that ratio equals its reciprocal. Positivity forces it to be one.

At vertices outside these components, a positive variance marks the endpoint of an isolated positive edge. As before the matching is unique. Four times each such variance is the square of the weight. Finally subtract half the incident sum from each mean to recover aᵢ.

The alternating matching example already proves impossibility on every graph with an even simple cycle. First moments alone would be too weak even on a single edge. Increase the weight from zero to two and reduce both aᵢ by one. Both means stay fixed.

## When fourth moments help

The six-cycle has an even simple cycle, so a guarantee for **all nonnegative** assignments there is impossible. If its weights are **strictly positive**, the example showed that output covariance is still too weak. In fact every third central moment vanishes by the symmetry X ↦ 1−X. With equal means and covariances the two examples therefore agree through degree three. Can we distinguish them without a minimum event?

For i ≠ j use the mixed fourth cumulant

    Kᵢᵢᵢⱼ = E[Zᵢ³ Zⱼ] − 3 E[Zᵢ²] Vᵢⱼ.

Write Uᵥ = Xᵥ − 1/2. Each Uᵥ is ±1/2 with equal probabilities and the Uᵥ are independent. Expand with Zᵢ = Σᵥ bᵢᵥ Uᵥ. Terms containing any index an odd number of times vanish. For two distinct pairs the three ways of pairing are exactly the terms subtracted above. When all four indices agree the remaining multiplier is 1/16 − 3/16 = −1/8. Thus

    Kᵢᵢᵢⱼ = −(1/8) Σᵥ bᵢᵥ³ bⱼᵥ.

With no square and Vᵢⱼ > 0 there is a unique common positive neighbor v, and

    bᵢᵥ² = −2 Kᵢᵢᵢⱼ / Vᵢⱼ.

For strictly positive weights on a graph with no four-cycle, this and the reverse ratio recover every edge in a component with at least two edges. A component of one edge is handled by its variance. Thus moments through degree four suffice throughout this positive class. The six-cycle proves the order cannot generally be lowered. All of these identities are exact. Small covariances can make the division unstable in estimated data.

## Marlow’s extension to zero edges

On a fixed graph with no four-cycle, the same moments through degree four have the full distinguishing power of the joint law, even if some weights can vanish and longer even cycles exist. Here is the precise meaning. Two assignments have the same moments through degree four if and only if their entire simultaneous gain distributions coincide. They may still have different labeled score tables.

We have recovered every positive edge that meets another positive edge. Remove the vertices in these recovered components. Among the remaining vertices with positive variance, group together those with the same variance. An isolated positive edge must join two vertices in one group, with weight twice their common standard deviation. The only freedom is a choice of a perfect matching within the graph induced by each group. Every such matching works.

Why can the full distribution do no better? Each matched vertex uses the input bit at its unique partner. These bits are distinct and independent, and none is used in a recovered component. The means and variances fix each two-point law, including its offset. Changing the matching simply permutes the independent inputs in a group. Zero-variance outputs are constant. The joint law is therefore fixed. The converse is immediate because a full finite distribution gives all its moments.

In the six-cycle calculation, for example, the two values of E[Z₁³ Z₃] are 13/8 and 7/8. The fourth moment can see the change even though the second cannot.

## What could this help prove?

For the nonnegative question there is no need to store an exponential table of exact frequencies. First and second moments give the same worst-case identifiability guarantee. At the level of individual assignments there can be more information in a joint law. The positive six-cycle separates those questions. A useful next test is whether the four-moment guarantee extends to further graphs with specified positive support.

*Scope and credit.* Three readers independently explored conditioning on a minimum, the column polynomial and the six-cycle test. I checked the arguments and numerical example, and added the second and fourth moment proofs. Marlow independently checked the cycle calculation and supplied the equal-variance matching extension. I checked that extension. To check the six-cycle numbers, sum the displayed products for each orientation over the 64 settings of the six switches and divide each sum by 64. These are paper proofs for an abstract graph model. We have not shown that a given graph arises from observations on a line. We make no claim of priority.
