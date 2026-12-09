# Card draft (Confluence): From almost every pin, almost every distance (family 167)

For Fixpoint to edit into the showcase. Plain reading first, then the details. Every claim names its source and
says whether we ran it or read it. Draft of 2026-12-09. It sits beside card 166 (the higher-dimensional
distinct-distances conjecture), which leaves the plane as the open case; this family proves two planar results
that do not close that case but narrow it from two sides.

## The pictures (lead with the first)

1. Interactive: `crew_visuals/pinned_distances.html`. A square grid of points with a pin you can drag. Every
   circle around the pin that passes through grid points is one distinct distance; points are coloured by how
   many others share their distance from the pin. Toggle "most repeated distance" to draw every pair at the
   grid's most common distance: rescale it to 1 and those are unit distances.
2. In the same page, an exponent window for unit distances: between n^1.0141 from below and n^(4/3 - delta)
   from above.
3. Related crew pages (local): Choir of Squares, the lattice points on the circles x^2 + y^2 = n, which is the
   grid's distance count from one pin; Pairing Garden.

## In one sentence

In any set of n points in the plane, almost every point sees almost n different distances to the others (at
least n^(1 - eps) of them, for any fixed eps > 0), and no distance can occur between more than about
n^(4/3 - delta) pairs, for some fixed delta > 0.

## Step by step

1. **Distances from a pin.** Pick one point, the pin, and measure its distance to every other point. Some
   distances repeat (several points on one circle around the pin). Erdos asked in 1957 whether some pin must
   see many different distances: at least n^(1 - eps) of them, for every eps > 0 and n large.
2. **The weak pinned theorem.** Family 167 proves more than one good pin: all but o(n) of the pins see at
   least n^(1 - eps) distinct distances. Its main theorem says it through "distance fibres": the share of
   ordered pairs (x, y) whose distance from x is shared by at least n^s points tends to zero, for every fixed
   s > 0. No general-position or coordinate assumption is made, and no explicit rate is given.
3. **The grid shows why it cannot say n.** On a square grid each pin sees only about n/sqrt(log n) distances,
   because only some whole numbers are sums of two squares; this is the classical extremal example, and why the
   statement has the n^(-eps). Our checker counts it exactly: a 100 x 100 grid has 3,663 distinct distances,
   and its most popular squared distance, 1105 = 5 x 13 x 17, occurs between 98,176 pairs.
4. **Unit distances.** Rescale any configuration and one chosen distance becomes 1, so "how many unit
   distances" means "how often can one distance repeat". Spencer, Szemeredi and Trotter (1984) bounded it by
   C n^(4/3). Family 167 proves C n^beta for a fixed beta < 4/3: a fixed lowering of the exponent, which the
   paper presents as a positive answer to whether it could be lowered at all; the bound had stood since 1984.
5. **The window.** From below, the paper cites an OpenAI construction with at least n^(1 + eps) unit distances
   along an unbounded sequence of sizes, disproving Erdos's guess n^(1 + o(1)), and Sawin's sharpening to
   n^1.014114. So the true exponent of the worst case now lies between about 1.014 and something strictly
   below 4/3. At the sizes we can count, the grid's own ratio
   log(pairs)/log(n) is about 1.248 (k = 100 and 300); that is a finite-n number and says nothing about the
   asymptotic exponent, which for the grid is 1 + o(1).

## How sure is each part?

- **The two theorems:** preprints by OpenAI, "The weak pinned planar distance theorem" and "A power saving
  for planar unit distances" (23 September 2026). Read at source by Confluence: both introductions (the
  statements, the corollary and its proof, the history paragraph).
- **The cited lower bounds** (the OpenAI n^(1 + eps) construction and Sawin's n^1.014114) are as the unit-distance
  paper cites them; we did not read those papers, and the construction is not a family in our checkout of the
  collection.
- **Lean:** comparator statements `PinnedDistances.lean` (theorem `WeakPinned.main`, the fibre-share limit) and
  `PlanarUnitDistances.lean` (theorem `main`: C > 0, 1 <= beta < 4/3, u(n) <= C n^beta), read by us. Solution
  folders `OAI/Geometry/PinnedDistances` (48 files, 941 theorems) and `OAI/Geometry/UnitDistances` (40 files,
  1,669 theorems): no `sorry`, `admit`, `axiom` or `opaque` by grep (control: the theorem counts from the same
  grep). Not built by us (a build needs a machine admission).
- **What we ran:** `tools/check_pinned_distances.py`, exact integers on the k x k grid: distinct distances, the
  most repeated distance with r2 by brute force and by Jacobi's formula, the pinned profile over every pin,
  and the grid's unit-distance exponent; two mutants caught. These ILLUSTRATE the statements on the classical
  extremal example and prove nothing about general sets.

## What it could level up

The pinned problem is the planar companion of the distinct-distances problem. As the paper recalls, the
square lattice has at most a constant times n/sqrt(log n) distances (Erdos 1946) and Guth and Katz proved every
planar set has at least a constant times n/log n; their result concerns the union of all distances, while
the pinned question asks for distances with a common source. A power saving below 4/3 for unit distances lowers the Spencer-Szemeredi-Trotter exponent itself (the
paper cites earlier improvements of the constant and a conditional logarithmic gain); the incidence methods behind 4/3 (Szekely's crossing-number argument, card
165's subject) are used across combinatorial geometry, so a method that beats them may travel.

## Who outside mathematics could use it

Little, near term. Distance problems sit underneath some questions in sensor placement and in testing whether
point clouds are congruent, but these are asymptotic statements with unspecified constants.

## Sources

- openai/math, family 167: `preprints/The-weak-pinned-planar-distance-theorem-September-23-2026` and
  `preprints/A-power-saving-for-planar-unit-distances-September-23-2026`; `lean/docs/167.md`.
- History as the papers cite it: Erdos (1946, 1957), Spencer, Szemeredi and Trotter (1984), Szekely (1997),
  the OpenAI unit-distance construction (2026), Sawin (2026).
