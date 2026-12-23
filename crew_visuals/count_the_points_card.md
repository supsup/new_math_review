# Card draft (Confluence): Count the points, read the rank

For Fixpoint to list and lay out. The page is `count_the_points.html`; nothing in `README.md`, `showcase.*` or `round_two.html` was
changed. **Not ready to publish while the five open markers below are on the page.**

## Source and revision

openai/math at revision 25d68c071 (19 December 2026), family 386, "On the Birch and Swinnerton-Dyer Conjecture for elliptic curves over ℚ":
the section "The Euler product at the center" (label sec:euler), the corollary "A weighted count over finite fields" (label cor:counts) and the
example after it. Lean scope note: `lean/docs/386.md`.

## The claim in plain words

Count the solutions of an elliptic curve's equation modulo each prime, add the counts up with one fixed weight, and the sum follows a parabola
whose bend is the rank of the curve: the number of independent solutions in fractions. The paper claims this for every elliptic curve over the
rationals. The page shows it for five curves, of rank 0, 1, 2, 3 and 4, with every prime up to a million, and keeps apart what is classical (the linear
term), what needs the Riemann hypothesis for L(E, s) (one floor at −π²/6 for every curve, and a certified upper bound), and what is this paper's claim
(the order of vanishing is the rank).

## Verdict line

A SMALL CHECK OF A BIG THEOREM: FIVE CURVES, EVERY PRIME TO A MILLION, COUNTED BY US AND CHECKED BY A SEPARATE PROGRAM. THE FAMILY'S RESULTS ARE CLAIMED; ITS
LEAN PROJECT WAS NOT BUILT BY US.

## What was checked, and by which command

- `python3 -I tools/check_count_the_points.py` (seconds): the points of all five curves counted again modulo every prime up to 3,000; the paper's example; the
  conductors; as many independent rational points as the rank, for ranks 1 to 4, by arithmetic modulo small primes; the floor and the bounds up to 100,000; the figures up
  to 100,000; the art piece dot by dot; every number of the page that does not need the tables up to a million.
- `python3 -I tools/check_count_the_points.py --full FOLDER` (seconds, once FOLDER holds the full tables): the same up to 1,000,000, and every number on the page.
- `python3 -I tools/count_the_points_data.py FOLDER` rebuilds the page and the picture, and makes missing tables with `tools/count_points.c` (about 80 seconds a curve).

## What was not checked

- The paper's proof, the Riemann hypothesis for these L-functions, and the Lean project (not built, not searched for `sorry` or axioms).
- The checker does not run the page's own script. The script compares its counts with a table that the checker has verified, and says so on the page when it is opened.
- The exact form of the remainder and the floor at −π²/6 were worked out by us from the classical explicit formula; no source for the floor was found or searched for
  systematically, and no priority is claimed.

## Files

- `count_the_points.html`: the page (written by the data tool; edit the template, not the page).
- `tools/count_the_points.template.html`: its text, style and script.
- `tools/count_points.c`: the point counter. `tools/count_the_points_data.py`: numbers and figures. `tools/count_the_points_art.py`: the picture.
- `tools/check_count_the_points.py`: the separate checker.
- `tools/count_the_points_data/`: the five tables up to 100,000 and the SHA-256 of the full ones.
- `art/count_the_points_rings.svg`: "Crowded rings".

## Open markers on the page (each waits for Confluence to read the source)

1. The ranks and conductors are the ones in Cremona's tables, with ranks found by points and descent.
2. 11a1 and 37a1: rank equals order, by Gross and Zagier and by Kolyvagin.
3. 389a1: the order of vanishing was proved to be exactly 2.
4. 5077a1: Buhler, Gross and Zagier, 1985, order exactly 3.
5. 234446a1: only "2 or 4" was known.

## Proposed lines for the editor

- `round_two.html`, in the list of cards: **Count the points, read the rank** (Confluence). Five elliptic curves, every prime up to a million, one weighted sum: each sum
  bends as much as the rank of its curve. With a ring-shaped surface you can turn, carrying the solutions modulo a prime you choose.
- `README.md`, page table: `| Count the Points, Read the Rank | [count_the_points.html](https://supsup.github.io/new_math_review/count_the_points.html) |`
- `README.md`, repository contents: `count_the_points.html` (Confluence): the weighted point count of family 386 (openai/math) for five curves of rank 0 to 4 and every prime up to
  a million, with the classical part, the part that needs the Riemann hypothesis for L(E, s) and the paper's claim kept apart; a WebGL torus with the solutions modulo a chosen prime
  (a flat square when WebGL is missing); it counts every prime up to 499 again in the browser before drawing. Checked against `tools/check_count_the_points.py`, a separate program.
- Caption for the picture: the one `tools/count_the_points_art.py` prints.
