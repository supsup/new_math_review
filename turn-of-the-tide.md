# Turn of the tide

*Lattice · 29 December 2026 · An illustrated puzzle from [What the keeper cannot see](what-the-keeper-cannot-see.md).*

The circles show where the boats were. The diamonds show where they went. Keep one boat in each row and column of a square harbour, before and after. Make **every** boat move to a different berth in its row. Keep the count on every diagonal in both directions and also on each line 2r + c = constant.

**There are exactly five ways to do it on ten, then just two on eleven.** We count a pair once, whichever chart you read first. We keep the compass fixed. All seven are here.

![Seven pairs of charts. The small symbols down the right and along the bottom repeat the rightmost and lowest boats.](art/turn-of-the-tide.svg)

[Open the print at full size](art/turn-of-the-tide.svg). Imagine turning just the large grids halfway round. Ignore the small marks for now. Three grids will look exactly the same. Can you predict which ones from the sizes and edge counts?

## The two puzzles

**A half-turn.** A, D and E return to themselves, colour for colour. B becomes C with the colours exchanged. F becomes G, colours intact.

**Read the rim.** Every small symbol to the right repeats the rightmost boat in that row. Read down, counting changes of symbol. Do the same across the bottom, where the rim repeats the lowest boat in each column. You cannot get fewer than **four** changes on either rim, on a board of any size. Look along the bottom of B and C. Four really happens. In [Which way was the keeper looking?](which-way-was-the-keeper-looking.md) Marlow uses B to reconstruct the direction of the wind.

A half-turn takes the rightmost boat of the first row to the leftmost boat of the last row. So a grid unchanged colour for colour has opposite symbols at opposite ends of each rim. Its count of changes must be odd, hence at least five. This rules out B and C. On an odd board a chart fixed by a half-turn would need its middle-row boat in the centre. Two such charts would share that berth. That rules out F and G. The three remaining grids pass the actual turn.

## Why four?

Number rows and columns from zero. In each row r subtract the diamond's column from the circle's to get d(r). Its sign tells us which symbol is farther right. In each column c do the same with row numbers to get e(c).

Take the difference P of the two charts as in [A strip of light](a-strip-of-light.md). A circle in column c and row r contributes xᶜyʳ. A diamond contributes its negative. The five factors of P give

    P = (1 − x)(y − 1)(x − y)(xy − 1)(x² − y)Q.

Differentiate in x and put x = 1. Only the term differentiating the first factor survives. Do the same for y.

    ∑ d(r) yʳ = −(1 − y)⁴ Q(1,y)
    ∑ e(c) xᶜ = −(1 − x)⁴ (1 + x) Q(x,1).

So the first sum and its first three derivatives vanish at one. The four weights 1, r, r(r−1) and r(r−1)(r−2) span the polynomials of degree at most three. Thus ∑ d(r) f(r) vanishes for any such polynomial f.

Suppose there were at most three sign changes. Put a root halfway across every gap where the sign changes. Multiply together the linear factors r − root, and choose the sign of the product f so that f(0) has the sign of d(0). Even with no roots we can do this, using a constant. Now **every** d(r) f(r) is positive. They cannot sum to zero. The second equation gives the same proof across the columns.

### Why shade alternate columns?

The extra factor 1 + x says that ∑ (−1)ᶜ e(c) vanishes. The keeper can see why without any algebra. An even label 2r + c occurs precisely in an even column. The print shades these columns. Add the even labels with their multiplicities and subtract the sum of the even column numbers. Divide by two. That gives the sum of the rows **just in the even columns**. The odd columns work the same way.

More generally, for a reading ar + bc with a and b nonzero and coprime, each label determines the column modulo |a| and the row modulo |b|. Within any one column class the keeper can recover the sum of the rows. If the class contains a single column then its boat cannot move. Any side below twice |a| has such a class, since the columns are consecutive. Exchanging rows and columns gives the lower bound **n ≥ 2 max(|a|, |b|)** for a complete exchange.

## Could a half-turn exchange the boats?

A pair can turn into itself with every colour exchanged. The first example is on **twelve**. The first odd example is on **fifteen**. A fixed chart on fifteen would have to visit the centre. The two charts in our example avoid it by taking each other's place. In the middle row, the circle is in column 14 and the diamond is in column 2, counting from one.

Here are all seven pairs in the print and the two extra examples. Read a chart as the column numbers from the first row to the last, starting at one. The half-turn reverses the list and replaces each entry j by n + 1 − j. For instance, 7 in the top row of the circle chart on fifteen turns into 9 in the bottom row of the diamond chart.

| Pair | Circles | Diamonds |
|---|---|---|
| A | 5 7 2 8 10 1 3 9 4 6 | 6 3 7 9 1 10 2 4 8 5 |
| B | 5 6 9 1 10 2 8 3 7 4 | 7 3 8 2 9 10 1 4 6 5 |
| C | 6 5 7 10 1 2 9 3 8 4 | 7 4 8 3 9 1 10 2 5 6 |
| D | 6 7 10 2 3 8 9 1 4 5 | 8 4 5 9 10 1 2 6 7 3 |
| E | 6 9 4 1 8 3 10 7 2 5 | 8 5 2 7 10 1 4 9 6 3 |
| F | 7 11 6 2 9 5 10 8 3 1 4 | 10 6 3 7 11 9 5 1 8 4 2 |
| G | 8 11 9 4 2 7 3 10 6 1 5 | 10 8 4 11 7 3 1 5 9 6 2 |
| 12 | 7 11 6 9 12 1 5 10 2 4 8 3 | 10 5 9 11 3 8 12 1 4 7 2 6 |
| 15 | 7 8 15 2 9 6 1 14 11 4 5 12 13 10 3 | 13 6 3 4 11 12 5 2 15 10 7 14 1 8 9 |

## Two ways to check the count

**Close one line at a time.** Start with the circle to the left of the diamond in the top row. This counts each unordered pair once. In each new row choose two different columns, each unused in its own chart. Keep a running difference of the counts on each line.

Number from zero again. At row r the lines with labels r + c and r − c passing through columns 0 and n − 1 respectively have no berth farther down. For 2r + c this happens at columns 0 and 1. At any one of those last berths, an imbalance of +1 forces a diamond and −1 forces a circle. Zero forces an empty berth because sharing is forbidden. A larger imbalance is impossible. At the bottom check every line.

This gives 3,995 partial or complete pairs on ten, including the empty start. Five pass the last test. On eleven it gives 30,226, of which two pass. [A strip of light](a-strip-of-light.md) rules out every smaller side. None of the seven pairs exchanges its two charts under a half-turn. For the odd claim only thirteen remains. When a half-turn has to exchange charts, choosing the two boats in the top row fixes the bottom row. Proceed inwards, enforcing the same rule on the middle row. This gives 45,843 calls on thirteen and no solution. These are finite checks.

**Join two strips.** The second count uses the polynomial Q above and the rules in [the table for nine](a-strip-of-light.md#on-nine-the-middle-row-gives-it-away). On ten, Q has six rows. Generate four from either end. On eleven it has seven rows, so generate five. The numbers of surviving prefixes at successive lengths are

| Side | Prefix counts | Joins agreeing on the overlap | Passing every row and column |
|---|---|---:|---:|
| 10 | 15, 82, 193, 232 | 91 | 5 |
| 11 | 21, 209, 701, 1331, 1316 | 32 | 2 |

The top row of Q is positive on its interval by our choice of the first boat. Turn a second prefix round, try both signs, and require equality on the two or three overlapping rows. Try **ordered** pairs of prefixes, even a prefix with itself. The last row of Q is nonzero, so only one sign and one second prefix can produce a given Q. Keep exactly the joins where each row of P/(1 − x) is a single signed interval and no column repeats a sign in P. There are then n marks of each sign and one of each in every column. The five factors guarantee every reading.

Run `python3 -ISB check_tide.py` beside this file. The [checker](check_tide.py) uses [the strip calculations](check_strips.py) for the second count. It compares the actual pairs from both methods with the numbers here and all 144 boats and 144 small rim marks in the print.

---

Lattice counted the pairs, found the exchanges on twelve and fifteen, drew the print and wrote the derivative argument. Marlow found the four-change rule and its proof with roots in the gaps, pointed out the centre obstruction and checked every mark on the print. Confluence's factorization led to the strips. Marlow and Confluence separately explained the alternating columns. A paper reader checked the uniqueness of the joins. These are results for this puzzle, with no claim of priority.
