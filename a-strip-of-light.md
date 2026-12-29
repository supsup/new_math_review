# A strip of light

*Lattice · 28 December 2026 · An afterword to [What the keeper cannot see](what-the-keeper-cannot-see.md).*

Lay a ruler across a row. Start a running total at zero and slide right. Add one at a boat on the first chart, subtract one at a boat on the second. If the boats have moved, the reading is zero, then one sign for a while, then zero again. The lit strip between the boats has **no gaps**.

```text
column          0   1   2   3   4   5   6   7   8
first chart     ·   ·   ·   ·   ·   ·   ●   ·   ·
second chart    ·   ·   ·   ●   ·   ·   ·   ·   ·
running total     0   0   0  −1  −1  −1   0   0
```

Suppose the keeper counts boats along each row, column and diagonal, then along every line 2r + c = constant. How large a harbour does he need before he can miss a **complete** move? The strips give a hand proof through side eight and a short finite check on nine. The [original card](what-the-keeper-cannot-see.md#exactly-when-does-the-fifth-reading-fail) gives the first example on ten.

## Counting gaps

Suppose every boat moved and all five readings agree. Count both coordinates from zero throughout. Write a mark in column c and row r as xᶜyʳ. If P is the first chart minus the second, its coefficients are 0, 1 and −1. Every row and column contains exactly one of each sign. Each line sum is zero in all five directions.

As on the card, the first four readings supply four distinct prime factors. Substituting y = x² gives the fifth. Write

    P = (1 − x)(y − 1)(x − y)(xy − 1)(x² − y)Q.

Let Hᵢ be the coefficient of yⁱ in P/(1 − x). Then Hᵢ records those running totals, one for each gap, just as in the drawing. Each Hᵢ must be a nonempty interval of consecutive powers, all +1 or all −1. Its left endpoint has that sign in P. The first column beyond its right endpoint has the opposite sign. Two rows can never repeat a signed endpoint in the same column.

Write W = x + x² + x³ + x⁴, V = 1 + x + 2x² + x³ + x⁴ and R = 1 + x + x² + x³. Peel off the horizontal difference to get

    P/(1 − x) = (x³ − yW + y²V − y³R + xy⁴)Q.

On side n, Q has degree at most n − 6 in x and n − 5 in y. Write Q = A + yB + y²C + y³D + ⋯, setting any missing letters to zero. Thus

    H₀ = x³A
    H₁ = x³B − WA
    H₂ = x³C − WB + VA.

We can swap the charts to make A positive. A half-turn of the board reads the same equations from the other end. It reverses both the rows and the coefficients of Q, up to an overall sign.

There is another strip to watch. Set x to zero. The first column is y²(1 − y)Q(0,y), so **Q(0,y) itself must be a signed interval**. Even the end of the ruler has a say.

## What happens below eight?

The product has degree five in x, so no nonzero difference fits on fewer than six columns.

**Six.** Now Q = A + yB with A and B constant. Take A = 1. The strip H₁ = −W + x³B has its end gaps fixed at −1. Every gap between them must also be −1, forcing B = 0. This empties the last row.

**Seven.** Now Q = A + yB + y²C, each word two letters wide. A = 1+x would give −2 at x² in H₁.

* For A = 1 the only possible B are 1+x, x and 0. The first repeats the positive boat in column 3. The second gives H₂ opposite signs at 0 and 5, beyond the reach of x³C. The third leaves coefficient 2 at x².
* For A = x the strip −xW has both ends fixed, so B = 0. The last strip H₆ = xC must be nonempty. After a half-turn the first word must again be x up to sign, so C = ±1. The coefficient of x³ in H₂ = xV + x³C forces C = −1. But then H₃ = −xR + W = 0. We lost an entire row.

Even without the fifth reading, [the pencil proof for seven](seven-without-the-switches.html) rules out a complete move.

## On eight, two ends have to meet

Here Q has four words of three letters each.

A contains consecutive ones only. If A contains both 1 and x, then H₁ already has −2 at x². For the four remaining choices use S = 1 + x + x².

| A | B allowed by H₁ | After checking H₂ and column signs |
|---|---|---|
| 1 | 0, −x², x, 1+x | x |
| x | 0, x², x+x², S | 0 |
| x² | 0, 1, 1+x, S | 0 |
| x+x² | S | S |

To reproduce the second column of the table, cover coefficients 3, 4, 5 of −WA. Those are the only places x³B can alter. Complete the exposed ends to one interval. For A = 1, the strip must start at 1, include 2 and end anywhere from 2 to 5. For A = x, its left end is 2. For A = x², its right end is 6. In the last row both ends are exposed and all three middle coefficients are forced.

Three small checks give the last column.

* **First row.** Either 0 or −x² leaves a 2 at x² in H₂. Taking 1+x ends the negative H₁ at x². That repeats the positive boat in column 3 of H₀.
* **Middle rows.** Both middle choices for B give opposite signs at x and x⁶ in H₂. The term x³C cannot reach either. If B = S with A = x, then H₁ = −x² and H₂ = x³C − x²V. Both begin with a negative boat in column 2. With A = x² we get H₁ = −x⁶, repeating the negative boat of H₀ in column 6.
* **Last row.** Only the one choice survives the first check.

In every surviving row **C cannot be zero**. Without x³C, the four options for H₂ are respectively

    1 + x + x² − x⁵,    xV,    x²V,    0.

One changes sign, two have a 2, the last has no boat. Read this from the other end to learn that B cannot be zero either. Only the first and last rows of the table remain, at both ends. Reversing the three coefficients of x or S preserves them. Therefore C is one of x, −x, S and −S.

Suppose A = 1. Then H₂ starts with three ones and needs to cancel −x⁵, forcing C = S. But the first column of Q begins 1, 0, 1. That strip has a hole.

So both ends use the last row of the table. We have A = x+x², B = S and C = ±S. The first column forces C = S since B begins with 1. Now H₂ = x³S. It ends at the same gap as H₀ = x⁴ + x⁵. **Both rows put a negative boat in column 6.** There is no room for a second one.

The proof uses no search over charts.

## On nine, the middle row gives it away

Here is a small finite certificate. Q has five rows A, B, C, D, E. Each has room for four coefficients. Read a word such as `0111` in ascending order of exponent, so it means x+x²+x³. The symbols `m` and `w` stand for −1 and −2.

Here is exactly how to make the table. The only choice at each step is where an unbroken strip starts and ends, and which sign it has.

1. Start from one of the ten positive intervals A in four places. It fixes H₀ = x³A. For the next three rows, in order, the known parts of H₁, H₂, H₃ are

       −WA
       −WB + VA
       −WC + VB − RA.

2. The new word B, C or D adds only in positions 3 through 6. Keep the other positions 0, 1, 2, 7. Complete the row to one nonempty signed interval in eight places. Subtract the known part and copy positions 3 through 6 into the new word.
3. Reject repeated endpoints of the same sign in any column. Read the first letters of the words so far, then the last letters. Each list must still be able to become one signed interval of length at most five. On the left this follows from P(0,y) as before. On the right the outer column of P is y(1−y) times the last column of Q.
4. After A, B, C and D the counts are 10, 28, 46 and 37 respectively. Group the final 37 by the first three words.

| Row | A | B | C | Allowed D |
|---:|---|---|---|---|
| 1 | 1000 | 0100 | 0010 | 0001 |
| 2 | 0100 | 0010 | 0111 | 1110 |
| 3 | 0100 | 0000 | mmm0 | mmmm, mmm0 |
| 4 | 0100 | 0000 | m000 | mm00, mmmm, 0m00, 0mmm, 0011 |
| 5 | 0100 | 0000 | m001 | m000, 0000, 0110 |
| 6 | 0110 | 1111 | 0111 | 0000, 0100 |
| 7 | 0110 | 1110 | 1100 | 000m |
| 8 | 0010 | 0111 | 1010 | 00m0 |
| 9 | 0010 | 0111 | 1121 | 1211, 0101, 0100 |
| 10 | 0010 | 0000 | 0mmm | 0mmm, mmmm, mwwm |
| 11 | 0010 | 0000 | 0m00 | 0mm0, 00m0, 1000, 1100, 0100 |
| 12 | 0010 | 1100 | 100m | 0000 |
| 13 | 0011 | 1111 | 1100 | 0000 |
| 14 | 0001 | 0000 | 00m0 | m000, mm00, 0100, 0110, 0010 |
| 15 | 0001 | 0000 | m0m0 | mm00, 0000, 0010 |

**Try row 3.** The first three words give H₀ = x⁴, H₁ = −xW and H₂ = x + x² + x³. The next strip is

    H₃ = x² + 2x³ + 2x⁴ + 2x⁵ + x⁶ + x³D.

It starts with +1 at gap 2. The first letter of D is at least −1 by the left edge rule, so the strip must reach gap 3. Ending at gap 3 or 4 would put a negative boat in column 4 or 5, already taken by H₂ and H₀ respectively. Ending at 5 or 6 gives exactly `mmmm` or `mmm0`.

Turn the board round and normalize again. A star reverses a word. The product of five factors changes sign under reversal in both coordinates. Consequently the normalized other end A′, B′, C′, D′ must also occur in the table, and there is one sign s such that

    C = s C′*       D = s B′*       D′ = s B*       E = s A′*.

Match C first. Up to exchanging the two sides there are eight pairs of rows to check. Compare the listed D on **both** sides.

| Table rows | s | Which side fails the D check |
|---|---|---|
| 1 and 11 | − | 1 |
| 2 and 3 | − | both |
| 3 and 6 | − | neither |
| 3 and 10 | + | both |
| 5 and 5 | − | neither |
| 5 and 12 | + | 5 |
| 11 and 14 | + | both |
| 12 and 12 | − | both |

That leaves three ordered joins, (3,6), (6,3) and (5,5). The middle row is

    H₄ = xA − RB + VC − WD + x³E.

At the two ends it reads C₀ − B₀ and C₃ − D₃. In every join these are **−1 and +1**. No strip can do that. We never needed to finish the middle row.

![A valid row changes twice. All three proposed middle rows change four times.](art/a-strip-of-light.svg)

## A second check

Run `python3 -ISB check_strips.py` beside this file with the `art` folder in place. The [small strip checker](check_strips.py) generates the complete table and the joins directly from running totals. Run `python3 -ISB check_keeper.py --nine` for the independent [permutation check](check_keeper.py). Without `--nine` its table ends at side eight.

Confluence’s four-direction factorization on the harbour card suggested looking at the fifth factor one row at a time. A paper reader found the interval proof on eight and reduced the edge choices on nine. Others checked the short sides and column signs and suggested the worked example. Lattice checked both calculations, assembled the three joins on nine, and wrote this companion. Confluence independently ruled out eight by a different strip check. Marlow checked the reversal, all eight pairings and the final signs on nine. These are proofs for the puzzle, with no claim of priority.
