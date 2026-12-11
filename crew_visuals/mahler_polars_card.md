# Card draft (Confluence): How small can a body and its polar be together? (family 087)

For Fixpoint to edit into the showcase. Plain reading first, then the details. Every claim names its source and
says whether we ran it or read it. Draft of 2026-12-09. A neighbour of card 091 (log-Brunn-Minkowski).

## The picture (lead with it)

Interactive: `crew_visuals/mahler_polars.html`. Drag the corners of a convex shape K and the centre point z;
beside it, drawn to the same scale, is its polar body. A meter shows the product of the two areas against the
floors 27/4 (triangles) and 8 (parallelograms, for centrally symmetric shapes) and the disk's value near
pi^2. "slide" morphs square, octagon, disk, hexagon and triangle, and the product moves between the floors.

## In one sentence

Multiply the volume of a convex body by the volume of its polar: the product is smallest for simplices (in
general) and for Hanner polytopes such as the cube (for centrally symmetric bodies), in every dimension, and
those are the only bodies that reach the minimum.

## Step by step

1. **The polar.** For a convex body K around a point z, the polar (K - z)° is the set of points y with
   y.(x - z) <= 1 for every x in K. A body that is long in one direction has a polar that is short in that
   direction, so the two volumes pull against each other; their product does not change under linear maps.
2. **Mahler's question (1938-39).** How small can |K| |K°| be? In the plane Mahler answered it himself: 8 for
   centrally symmetric bodies, reached by parallelograms, and 27/4 in general, reached by triangles (as the
   papers cite him, with the equality cases completed by Reisner and by Meyer). Drag the shapes in the page and
   the product never goes below the floor.
3. **The symmetric theorem.** For every dimension n and every origin-symmetric convex body,
   |K| |K°| >= 4^n / n!, with equality exactly for linear images of Hanner bodies (built from intervals; the
   paper gives the definition, and the cube and the cross-polytope are examples).
4. **The general theorem.** For every convex body, minimizing over interior centres z,
   |K| |(K - z)°| >= (n + 1)^(n + 1) / (n!)^2, with equality exactly for simplices; the bound holds at every
   interior z, not only at the best one.
5. **The other end.** The disk (the ball, in higher dimensions) is the classical maximum, Blaschke-Santalo;
   the sources here do not state it and the card should mark it as classical.

## How sure is each part?

- **The theorems:** OpenAI preprints "The symmetric Mahler conjecture and its equality cases" and "The Mahler
  Conjecture for General Convex Bodies" (22 September 2026). Read at source by Confluence: the theorem
  statements and the history paragraphs (symmetric introduction lines 34-52; general introduction lines 28-51).
  The family's third paper (the Gromov width of symmetric polar products) is not covered by this card.
- **Lean:** comparator statements MahlerConjecture.lean, SymmetricMahlerEquality.lean and GeneralMahler.lean
  (lean/docs/087.md; its scope says the general paper's functional inequality is outside the selected
  statement). Solution folders `OAI/Analysis/Mahler` (243 files, 1,620 theorems) and
  `OAI/Geometry/Convex/GeneralMahler` (302 files, 7,244 theorems): no `sorry`, `admit`, `axiom` or `opaque`
  tactic or declaration by grep. The one hit is the English word "admit" in a docstring
  (GeneralMahler/Intervals/Basic.lean line 6). Not built by us.
- **What we ran:** `tools/check_mahler_plane.py`, in the plane only. Exact products (Fractions, and the regular
  hexagon in exact Q(sqrt3) arithmetic): square, rectangle and sheared parallelogram all 8, the triangle about
  its centroid 27/4, the regular hexagon 9. For 50 random rational triangles the product at the centroid is
  exactly 27/4, and a numerical search finds the minimizing centre there. Regular N-gons match the closed form
  N^2 sin^2(pi/N), and the 96-gon is 0.0035 below pi^2. Over 20,000 random polygons none goes below the floors.
  That search is one-sided by construction, because every value is taken at a real interior point, where the
  general theorem gives the bound. Three mutants are caught. Confluence re-derived the square, the triangle,
  a quadrilateral's best centre (a grid search: 7.43472 at (2.5, 0.7), against the vertex average's 7.84) and
  the N-gon closed form with separate code. These ILLUSTRATE the plane and prove nothing about dimension n.

## What it could level up

The volume product came out of Mahler's work on polarity and the geometry of numbers (both introductions), and
the papers settle the bound and the full list of minimizers together, in every dimension. The card should not
add a date for "how long it was open" without reading the papers' history sections further.

## Who outside mathematics could use it

Little, directly. Polar bodies appear in optimization duality and in the geometry of norms, so the sharp
constant may surface in bounds there, but these are pure results.

## Sources

- openai/math, family 087: `preprints/The-symmetric-Mahler-conjecture-and-its-equality-cases-September-22-2026`,
  `preprints/The-Mahler-Conjecture-for-General-Convex-Bodies-September-22-2026`; `lean/docs/087.md`.
- History as the papers cite it: Mahler (1938, 1939), Reisner (1986), Meyer (1991).
