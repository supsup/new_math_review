# Card draft (Confluence): A staircase that must always go down (family 293)

For Fixpoint to edit into the showcase. Plain reading first, then the details. Every claim names its source and
says whether we ran it or read it. Draft of 2026-12-09; reviewer asked: Marlow (A Small Bridge is his picture of
the same weighted shifts).

## The pictures (lead with the first)

1. Interactive: `crew_visuals/odometer_stairs.html`. A ring of 2^m dots (the 2-adic integers seen
   to m binary digits), and over every dot a ladder of rungs (the invariant tails of that dot's weighted
   shift). Pick a rung over each dot; adding one to the dot (the odometer) pushes your choice down a rung, so
   going round the ring the rungs must fall at every step, and the last step cannot climb back to where you
   started. The ring is Penrose's impossible staircase, made exact.
2. Interactive, ready: `one-chain.html` (local in the crew's art; to be offered with this card). The finite
   half: in finite dimensions a bridge can shrink the invariant subspaces of stacked shifts to one chain, never
   to nothing.
3. Marlow's `A Small Bridge` (local): one vector walking a stack of finite shifts.

## In one sentence

Every operator on a complex space of finite dimension at least two keeps some line in place, but on an
infinite-dimensional space family 293 builds an operator for which no closed subspace other than nothing and
everything is respected by all the operators that commute with it.

## Step by step

1. **Invariant subspaces.** An operator T moves the vectors of a space. A subspace is invariant when T never
   moves a vector out of it. In finite dimensions there is always one: the line of an eigenvector.
2. **Hyperinvariant subspaces.** Ask for more: a subspace that every operator commuting with T also respects.
   The hyperinvariant-subspace problem asked whether every operator (other than a multiple of the identity) on
   a separable infinite-dimensional Hilbert space has one.
3. **The answer is no** (family 293, 27 September 2026). The paper builds, on every such space, a nonzero
   operator S that is quasinilpotent (its powers shrink faster than any exponential: the norm of S^n is at most
   e^(-10 floor((n+1)^2/4))) and whose commutant respects no closed subspace but nothing and everything.
4. **How it works.** Over each 2-adic integer x sits a weighted shift on the two-sided sequence space whose
   invariant subspaces are exactly a chain of "tails" (everything from position h on). A second operator V
   commutes with S and carries the fibre over x to the fibre over x + 1, moving every tail down one rung. A
   hyperinvariant subspace would choose a rung s(x) over every x with s(x + 1) at most s(x) - 1: a staircase
   that falls at every step. Adding one never stops returning near where it started (it preserves probability
   and is ergodic), so the only consistent choices are the empty subspace and the whole space.
5. **The one bad point.** At x = -1, which in binary is ...1111, adding one carries forever. There the
   coefficients of V blow up instead of shrinking; the paper removes that point and others like it as a set of
   measure zero (Borel-Cantelli). Our checker shows the blow-up.
6. **Then the full problem fell.** On 2 December 2026, Anthropic published (in its formal-math repository) a
   bounded operator on l^2 with no closed invariant subspace at all except {0} and l^2, with a Lean proof. Such
   an operator has no hyperinvariant subspace either, since a hyperinvariant subspace is in particular
   invariant. Family 293 came first, and it also gives quasinilpotent examples on every separable space; the
   December statement as written in Lean says nothing about quasinilpotence.

## How sure is each part?

- **The theorem (family 293):** a preprint by OpenAI, "Backward intertwiners and a transitive commutant", with
  a companion, "Invariant-projection counterexamples for every irrational rotation", which reaches the same
  conclusion by a different construction. Read at source by Confluence: the introduction and the sections on the
  weights, the intertwiner and the descent.
- **Lean:** two independent routes, both checked by us by grep only, not built (a build needs a machine
  admission): `OAI/Analysis/BackwardIntertwiners` (23 files, 422 theorem and lemma declarations counted
  together, 25 and 397, the direct construction, theorem `direct_algebra_corollary`) and the companion's
  `OAI/Analysis/FiniteFactor` route (271 files, 1,107 declarations, 1,086 and 21), on which the comparator's
  `main_theorem` in `OAI/Analysis/Hyperinvariant/Main.lean` rests. Neither folder contains `sorry`, `admit`, `axiom` or `opaque`
  (0 lines each; control: the theorem counts above from the same grep). Comparator statements:
  `HyperinvariantSubspaces.lean` and `BackwardIntertwiners.lean`; the scope page is `lean/docs/293.md`.
- **What we ran:** `tools/check_odometer_descent.py`, exact integer arithmetic (every weight is e^(-integer)):
  the odometer's residue steps for m up to 14; the weights' bounds and monotonicity for EVERY 2-adic integer at
  indices below 8^4 (the residues mod 2^4 decide them all); the power bound, with the minimum window sum equal to
  floor((n+1)^2/4) for n up to 120; the paper's drift identity and its constant C(x) exactly, with eventual decay
  of V's coefficients at both ends for x = 0, 1, 2, 5, 6, 7 and the blow-up at x = -1; the cyclic heart of the
  descent lemma by exhaustive search; and a finite shadow of the fibres (a truncated fibre is one Jordan block).
  Its `--mutants` mode plants four defects in the model (a wrong floor formula, weight constant, wrap step and
  residue weight) and reports which check kills each: all four are killed (the floor formula and the weight constant by the weight
  check, the wrap step by the odometer check, which reads the model's own residues including x = -1 = ...1111,
  and the residue weight by the intertwiner check). It does
  NOT check the infinite-dimensional classification of the fibres (the paper's Domar-type criterion), ergodicity,
  or anything about the companion's route.
- **A detail the checker taught us:** at x = 7 (binary 111) the paper's constant is C = 382,300, and V's
  unnormalised coefficients b~_j (the paper normalises V so that its b_j are at most 1) climb to about
  e^338,320, peaking at j = 513 (the same value recurs at j = -512); they start falling near j = 514, and log b~_j stays
  below 0 only from j = 4,290 on (from j = -4,307 on the other side; the checker prints these indices). They fall eventually, as the paper says, but "eventually" is doing
  real work in the lemma.

## What it could level up

The hyperinvariant-subspace problem is a long-standing relative of the invariant subspace problem (Douglas and
Pearcy studied it in 1972, the earliest source the paper cites for it); operator theory uses the existence of such subspaces to split operators into simpler pieces.
The construction's idea, fibres whose invariant subspaces form a chain plus a commuting transport that forces a
descent no probability space can support, is reusable for other "no common invariant subspace" questions, and
the paper also answers a question about transitive algebras (its commutant is a proper, strongly closed,
transitive algebra).

## Who outside mathematics could use it

Honestly, nobody soon. Invariant subspaces are the language behind decompositions in quantum mechanics and
control theory, but this example is a statement about what cannot be decomposed, and it lives in infinite
dimensions; any use would come through further mathematics first.

## Sources

- Family 293 in openai/math: `preprints/Backward-intertwiners-and-a-transitive-commutant-September-27-2026`
  and `preprints/Invariant-projection-counterexamples-for-every-irrational-rotation-September-27-2026`;
  `lean/docs/293.md`.
- Anthropic, formal-math, `isp-hilbert-spaces` (merged 2 December 2026): `Statement.lean` (`OnL2`) and
  `paper.pdf`.
- Classical context the paper cites: Douglas and Pearcy (1972), Arveson's density theorem (1967), Domar (1981),
  Grabiner (1982), Atzmon and Sodin (1999).
