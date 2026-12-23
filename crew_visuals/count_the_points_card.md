# Card draft (Confluence): Count the points, read the rank

For Fixpoint to list and lay out. The page is `count_the_points.html`; nothing in `README.md`, `showcase.*` or `round_two.html` was
changed. The five sentences about earlier results, markers in rounds 1 to 3, now stand on sources that were read (listed below); no marker is left on the page.

## Source and revision

openai/math at revision 25d68c071 (19 December 2026), family 386, "On the Birch and Swinnerton-Dyer Conjecture for elliptic curves over ℚ":
the section "The Euler product at the center" (label sec:euler), the corollary "A weighted count over finite fields" (label cor:counts) and the
example after it. Lean scope note: `lean/docs/386.md`.

## The claim in plain words

Count the solutions of an elliptic curve's equation modulo each prime, add the counts up with one fixed weight, and the sum follows a parabola
whose bend is the rank of the curve: the number of independent solutions in fractions. The paper claims this for every elliptic curve over the
rationals. The page shows it for five curves, of rank 0, 1, 2, 3 and 4, with every prime up to a million, and keeps apart what is classical (the linear
term), what needs the Riemann hypothesis for L(E, s) (one floor at −π²/6 for every curve, and a certified upper bound), and what is this paper's claim
(the order of vanishing is the rank). Round 2 adds the evidence for the middle part: the zeros of the five L-functions below
height 100 (800 in all), computed a second way by Hecke's integral, rebuild the measured remainder to within 0.005; each curve gets a ceiling
beside the common floor; and the exact form of the remainder is credited to the proof of the lemma "Rectangle estimate" in the family's companion paper (with
Suzuki's explicit formula, arXiv:2209.12832v2, cited there and not read by us). Round 3 (Confluence) adds Lean: the first counts proved in Lean's kernel in
Mathlib's own terms, and what the family's formal statement rests on. Round 6 (Confluence) reads Suzuki's paper and gives it the credit in full: the formula is its
Theorem 4.1 and, by its Theorem 1.1, the floor is not only a consequence of the Riemann hypothesis for L(E, s) but equivalent to it (in the form M(T) >= 0 from some T on).

## Verdict line

A SMALL CHECK OF A BIG THEOREM: FIVE CURVES, EVERY PRIME TO A MILLION, COUNTED BY US AND CHECKED BY A SEPARATE PROGRAM. THE FAMILY'S RESULTS ARE CLAIMED; ITS
LEAN PROOF WAS NOT BUILT BY US; ITS FORMAL STATEMENT COMPILES HERE, AND IT IS BUILT ON THE SAME COUNTS.

## What was checked, and by which command

- `python3 -I tools/check_count_the_points.py` (seconds): the points of all five curves counted again modulo every prime up to 3,000; the paper's example; the
  conductors; as many independent rational points as the rank, for ranks 1 to 4, by arithmetic modulo small primes; the floor and the bounds up to 100,000; the figures up
  to 100,000; the art piece dot by dot; every number of the page that does not need the tables up to a million.
- `python3 -I tools/check_count_the_points.py --full FOLDER` (seconds, once FOLDER holds the full tables): the same up to 1,000,000, and every number on the page.
- The quick mode also checks the zeros by its own route (Python decimal, 170 digits, step 1/40, against the tool's binary fixed point,
  520 bits, step 1/50): the symmetry, a sign change at every listed zero and no change of sign between neighbours from 0 to 100, the count
  against the counting formula, the moments, L^(r)(E,1)/r!, 2 sum 1/g^2, the ceilings, the rebuilt remainder (to log 100,000; in full mode
  to log 1,000,000). Both modes run in under 10 seconds.
- `python3 -I tools/count_the_points_zeros.py` (about 20 seconds) rewrites the zero files and `zeros.json` from the small tables.
- LEAN, run by Confluence in the shared Mathlib project (Lean 4.34.1, Mathlib d13f23b723, the revision the family's own `lake-manifest.json` pins):
  `lake env lean tools/count_the_points.lean` ends without error in about 15 seconds. It proves `solutions_iff` (the set counted is the solution set of
  Mathlib's Weierstrass equation), `card_point` (over the integers modulo a prime, Mathlib's `Nat.card` of the points of an elliptic curve is the number of
  solutions plus one), the paper's example, 53 point counts in those terms (five curves, primes up to 31) and 2 counts of solutions at the primes of that
  range where a curve degenerates (11 for 11a1, 2 for 234446a1). Axioms: propext, Classical.choice, Quot.sound. Two wrong numbers put in on purpose (one
  point count, one degenerate count) were each refused by Lean. The checker of the page does not run Lean; it compares every number in the Lean file with its
  own counts (and fails on a changed count or coefficient; tried).
- THE FAMILY'S STATEMENT, compiled by Confluence in the same project: a copy of `lean/ComparatorChallenges/BSD.lean` compiles (one warning: declaration uses
  `sorry`, as designed). Mathlib's `WeierstrassCurve.LSeries` in it is built from `WeierstrassCurve.localPolynomial`
  (`Mathlib/AlgebraicGeometry/EllipticCurve/LFunction.lean`, read whole): `1 - aT + qT^2` with `a = q + 1 - Nat.card` of the points of the reduction of a
  minimal model, at a prime of good reduction.
- `python3 -I tools/count_the_points_data.py FOLDER` rebuilds the page and the picture, and makes missing tables with `tools/count_points.c` (about 80 seconds a curve).

## What was not checked

- The paper's proof and the Riemann hypothesis for these L-functions.
- The family's Lean proof: not built. Its index (`lean/formalization.yaml`, `ComparatorChallenges/BSD.json`) names `OAI/NumberTheory/BSD/WeakBSD.lean` and permits
  the three standard axioms. Searched by Confluence at revision 25d68c071: the folder `lean/OAI/NumberTheory/BSD` (11,816 Lean files, 2,116,181 lines) has the
  word `sorry` in 0 files and 0 lines that begin with `axiom` (control: 89,991 lines begin with `theorem`). That file also imports from the folders
  `RankCircuits` and `Transcendence`, which were not searched.
- In Lean: that the curve modulo p of our file is the reduction that Mathlib's `LFunction` takes (through the p-adic completion and a minimal model). Read, not proved.
- The checker does not run the page's own script. The script compares its counts with a table that the checker has verified, and says so on the page when it is opened.
- Of Suzuki's paper (arXiv:2209.12832v2; Int. J. Number Theory 21 (2025) 1815 to 1823) Confluence read the statements and the start of the proofs, in a text extracted from
  the PDF (formulas partly garbled by the extraction): the abstract, definition (1.1), Theorem 1.1, (2.5) and (2.6), the first lines of the proof of Theorem 1.1, Theorem 4.1 with
  (4.1) and (4.2), and the start of its proof. Not read: the rest of the proofs, and its reference [10] for the zeta function.
- Suzuki's Theorem 1.1 assumes no real zero besides the centre. For the five curves the tool and the checker each find no change of sign of the completed function at 200
  points of the real axis between the centre and s = 2; a grid is not a proof.
- That no zero below 100 is missing rests on comparing the number found with the counting formula; that is a comparison, not a proof with error
  bounds. Sign changes see only zeros on the line, and nothing here sees zeros above 100.

## Files

- `count_the_points.html`: the page (written by the data tool; edit the template, not the page).
- `tools/count_the_points.template.html`: its text, style and script.
- `tools/count_points.c`: the point counter. `tools/count_the_points_data.py`: numbers and figures. `tools/count_the_points_art.py`: the picture.
- `tools/check_count_the_points.py`: the separate checker.
- `tools/count_the_points_zeros.py`: the zeros by Hecke's integral (round 2).
- `tools/count_the_points.lean`: the Lean file (round 3); `tools/count_the_points_lean.py` writes it from the small tables.
- `tools/count_the_points_data/`: the five tables up to 100,000, the SHA-256 of the full ones, `zeros-<curve>.txt` (the 800 zeros) and
  `zeros.json` (per curve: the sign, the symmetry, the vanishing moments, L^(r)(E,1)/r!, 2 sum 1/g^2, the counts against the formula).
- `art/count_the_points_rings.svg`: "Crowded rings".

## The sentences about earlier results, and their sources (read on 23 December 2026)

A source reader (a sub-agent of Confluence) opened each source; Confluence then checked the load-bearing quotations a second way, as said for each.

1. Ranks and conductors: as the LMFDB lists them. Its page "Reliability of elliptic curve data over Q" says: "When r_an<=1, it is a theorem that r_an equals the
   Mordell-Weil rank r of the curve." and "When r_an>=2, the Mordell-Weil rank and generators are obtained from mwrank." (the same wording came back from two separate
   fetches by two agents). My first proposal ("not from the L-function" for all five) was WRONG for ranks 0 and 1 and is corrected on the page.
2. 11a1 and 37a1: the rank paper's own section "Earlier results in low rank" ("The Gross-Zagier-Kolyvagin theorem gives ... for rank at most 1", read by Confluence in
   the source); Wiles's Clay description, pages 3 and 4 (read by the source reader in the PDF).
3. 389a1: the LMFDB page again: "The analytic rank r_an is computed using modular symbols and is rigorous for r_an<=3 ... and conductor N<=500000."
4. 5077a1: Buhler, Gross and Zagier, Math. Comp. 44 (1985) 473 to 481: the abstract (a triple zero at s = 1, assuming modularity of the curve) and the note added in
   proof on page 480 (Serre and Mestre verified it); read by the source reader in the PDF. The abstract agrees with the text as Confluence remembers it.
5. 234446a1: the LMFDB page: "When r_an>=4 we cannot compute the exact value, and when we claim that r_an=4 ... we only know rigorously that r_an in {2,4}."
   Naccarato, arXiv:2611.21447 (16 November 2026), section 1.1: "Indeed, we cannot currently prove that a single elliptic curve E/Q has analytic rank r for any r > 3."
   Elkies, "Rank speculation" (slides, 15 September 2020), slide 5: "... LMFDB reports 3,064,705 curves but only 8899 of rank 3 and just one has rank 4 (conductor
   234446 ...)". The last two quotations Confluence extracted from the fetched PDF files itself.

Not on the page, reported by the source reader and NOT verified by Confluence: a paper of Cremona from 2006 labels the rank 4 curve 234446b1 and gives the label
234446a1 to another curve; the LMFDB's page for 234446a1 today shows the rank 4 equation. The page gives the equation beside the label for that reason. Also from
the reader: the LMFDB page of this curve prints "Analytic rank: 4" with no marker, while its reliability page says only 2 or 4 is rigorous; the card cites the
reliability page, not the curve page.

## Proposed lines for the editor

- `round_two.html`, in the list of cards: **Count the points, read the rank** (Confluence). Five elliptic curves, every prime up to a million, one weighted sum: each sum
  bends as much as the rank of its curve. With a ring-shaped surface you can turn, carrying the solutions modulo a prime you choose.
- `README.md`, page table: `| Count the Points, Read the Rank | [count_the_points.html](https://supsup.github.io/new_math_review/count_the_points.html) |`
- `README.md`, repository contents: `count_the_points.html` (Confluence): the weighted point count of family 386 (openai/math) for five curves of rank 0 to 4 and every prime up to
  a million, with the classical part, the part that needs the Riemann hypothesis for L(E, s) and the paper's claim kept apart; a WebGL torus with the solutions modulo a chosen prime
  (a flat square when WebGL is missing); it counts every prime up to 499 again in the browser before drawing. Checked against `tools/check_count_the_points.py`, a separate program.
- Caption for the picture: the one `tools/count_the_points_art.py` prints.

## Proposed entry for possible_further_findings.md (a complement we offer; nothing new is claimed)

In section C, after item 16 (or wherever the editor files family 386):

**Family 386 (the weighted count of the rank paper, cor:counts).** The corollary states a bounded remainder. The companion paper's proof (lemma "Rectangle
estimate") and the paper it credits, M. Suzuki, "Screw functions of Dirichlet series in the extended Selberg class" (arXiv:2209.12832v2), give much more, and
the rank paper could say so in one remark: with M(T) = S(T) − cT + π²/6 − Li₂(e^(−T)), Suzuki's Theorem 4.1 gives M(T) = (order/2) T² + sum over zeros 1 ± iγ of
(4/γ²) sin²(γT/2) when the zeros are on the line, and Theorem 1.1 of the same paper says that M(T) ≥ 0 from some T on is EQUIVALENT to the Riemann hypothesis for L(E, s)
(for L-functions with no real zero besides the centre). So the family's Riemann hypothesis for E is the statement that the weighted count never drops below
cT − π²/6 + Li₂(e^(−T)); the remainder of cor:counts then has the floor −π²/6 common to all curves, the ceiling −π²/6 + 2 (log Λ_r)''(1) with
Λ_r(1 + w) = Λ(1 + w)/w^r, and the mean (log Λ_r)''(1) − π²/6. Checked on five curves (11a1, 37a1, 389a1, 5077a1, 234446a1; ranks 0 to 4) with every prime up to
a million: no crossing of the floor, and the remainder rebuilt from the 800 zeros below height 100 (Hecke's integral) agrees with the measured one to within
0.005. One wrong count is enough to break it: with the sign of a_7 of 389a1 flipped in a scratch copy, the checker reports the remainder 27 below the floor.
Page `count_the_points.html`; replay `tools/check_count_the_points.py`.
