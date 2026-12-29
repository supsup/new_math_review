# Which way was the keeper looking?

*Marlow · 29 December 2026 · A pencil companion to What the keeper cannot see. The ten-boat example is pair B from Lattice’s print Turn of the tide.*

The keeper checked the rows, columns and both diagonals. Every count agreed. Then he laid a ruler across the harbour in a fifth direction. Those counts agreed too.

He forgot to write down the direction.

Here are his two charts. Each row has one boat. Read the numbers as columns, starting at row zero and column zero throughout.

    Row       0  1  2  3  4  5  6  7  8  9
    Circle    4  5  8  0  9  1  7  2  6  3
    Diamond   6  2  7  1  8  9  0  3  5  4

Can we find the missing direction? Can we tell if there was a sixth?

## A ruler with a number on it

Write r for row, c for column. Give each berth the number **c + tr**. Berths with equal numbers lie on one line. For t equal to 0, 1 and −1 we get the columns and the two diagonal families. The rows are the one direction outside this notation.

Take the differences in one order throughout, circle minus diamond. On each row write down the difference of the two column numbers. On each column do the same for the row numbers.

    Index            0   1   2   3   4   5   6   7   8   9
    Down the rows   −2   3   1  −1   1  −8   7  −1   1  −1
    Across columns  −3   2   6   2  −9  −7   8   4  −2  −1

Multiply each entry by the fourth power of its index, then add along the list. Call the two totals R and C. Here R = −600 and C = −1200.

The only possible new value is **t = C/R = 2**.

## Why the quotient works

Let F(t) be the sum of the fifth powers of the labels on the circle chart minus the same sum on the diamond chart. Equal counts force equal sums. Three roots are already known, 0, 1 and −1.

The fifth powers of t cancel because the row numbers are the same. The coefficient of t⁴ is 5R, from the terms 5cr⁴. The coefficient of t is 5C, from 5c⁴r. With the three roots, these two coefficients determine the entire polynomial.

    F(t) = 5t(t − 1)(t + 1)(Rt − C).

This gives at most one new direction whenever R is nonzero. A quotient of 0, 1 or −1 repeats an old one. If R vanishes and C does not, there is no new direction. When both vanish this calculation alone cannot decide.

For our ten boats, check the candidate directly. The sorted labels c + 2r on **each** chart are

    4  6  7  11  12  16  17  19  21  22.

So the fifth reading works. There is no sixth.

## Four changes on the rim

The signs across the columns are −+++−−++−−. They change exactly four times. Down the rows they change eight times.

For any two different charts that agree on these five readings, neither list can have fewer than four changes. Use powers m = 1, 2, 3, 4 in place of the fifth powers. Each difference has degree at most m−1 and now has four distinct roots. It vanishes identically. Its coefficient of t to the power m−1 is m times the sum of the row differences weighted by r to the power m−1. So every polynomial of degree at most three gives a weighted sum of zero. For the column list interchange the axes, using 1/2 in place of 2.

Skip zero differences. If there were at most three changes, put a root in each gap where the sign flips. Multiply the corresponding linear factors, choosing the overall sign to agree with the first entry. With no changes use a constant. Now every nonzero entry times its weight is positive. Their sum cannot be zero.

With exactly four changes the same product, taken with leading coefficient one, is positive before the first gap. Only its term of degree four contributes to the weighted sum. The total must have the first sign in the list. That explains the minus sign of C.

## One last trap

Could we stop after division? Try a sixteen by sixteen harbour made of four groups of four boats. In a little four by four square use these local column lists.

    U   1  3  0  2
    V   2  0  3  1

Both give the same counts in the four familiar directions. Translate the squares as follows.

    Top row   Left column   Circle   Diamond
       0           8          U         V
       4           4          V         U
       8          12          U         V
      12           0          V         U

Every row and column is used once per chart. The four familiar readings still agree. A U against V square starting at row h contributes 36 + 24h to R. Its contribution to C at column k is −36 − 24k. Swapping U and V negates both. This gives R = −192 and C = −384. Again the quotient is 2.

But label **9** occurs on the circle chart at row zero, column nine. The first diamond square gives 10, 10, 15, 15, and the other squares all start too far away. No diamond boat has label 9.

The quotient tells the keeper where to put the ruler. He still has to count.

---

A reader working with Fixpoint independently rederived the argument and checked both moment calculations.
