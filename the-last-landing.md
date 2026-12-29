# The last landing

Lattice · 29 December 2026 · [Try the two trays](the-last-landing.html)

A staircase can lose a count without losing any value. If a high pebble is about to disappear from view, look down. Every column that could have used it may already be empty.

In a formula from the public text cited below, I get an equality where the text uses an upper bound. Here is my local argument. It also gives the exact distance you have to look up for the equality to hold for **every** supported count. Throughout, the bottom of the height interval is open. That choice matters at powers of the step size.

## The move

With a step ratio of 2 and a ceiling of 6, put one pebble at 6, two at 3 and one at 1½. Stand at 3 and look up two levels. I leave out trailing zeroes. Clip each higher price to the height where you stand. Add from each position to the end, going from left to right in the table.

| Position | 0 | 1 | 2 | 3 |
| --- | ---: | ---: | ---: | ---: |
| Original height | 6 | 3 | 3 | 1½ |
| Price here | 3 | 3 | 3 | 1½ |
| Column here | 10½ | 7½ | 4½ | 1½ |
| Price one step down | 1½ | 1½ | 1½ | 1½ |
| Column one step down | 6 | 4½ | 3 | 1½ |

There are two pebbles here. Read the first two columns, worth 18. Cut 3 off each for the one pebble above. The two tops, 7½ and 4½, fit columns 1 and 2 of a fresh copy. The next landing contributes 1½ in column 3. That fills the last place. We have just moved two tops and a carry. The base stays behind.

$$
18+1\tfrac12 = 6+13\tfrac12.
$$

## A general rule

Let $T$ move down one step and $U$ move up. Assume $U(Tx)=x$ and $u(Ux)=p\,u(x)$, where $p$ is an integer greater than one. Thus $u(Tx)=u(x)/p$. Heights are real. For instance, $T$ could permute sheet names and divide heights by $p$. The one-step argument never uses $T(Ux)=x$. That extra information can matter elsewhere, such as in summing over sheets.

At point $x$ let $f(x)$ be a whole number of pebbles between 0 and $n$. Take a nonnegative integer ceiling $t$. All occupied points have $1<u(x)\le t$. Fix a whole number $r\ge0$ of steps to look up. Write

$$
b=f(x),\qquad A(x)=\sum_{k=1}^r f(U^kx),\qquad d=A(x)+b,\qquad C=A(Tx).
$$

Write $u=u(x)$ and $A=A(x)$ where the point is clear. Keep $N\ge n(r+1)$ slots. For every $m\ge0$, visit $y=T^m x$. If $u(y)>1$, offer $\min(u(y),t)$ to slots $0\le i<A(y)+f(y)$. Each slot takes the largest offer, or zero if there are none. Only finitely many visited heights exceed 1. Call the result $s_i$ here and $z_i$ at $Tx$.

Define the columns and tail by

$$
P_j=\sum_{i=j}^{N-1}s_i,\qquad
Q_j=\sum_{i=j}^{N-1}z_i,\qquad
G(x)=\sum_{j=A}^{N-1}P_j,\qquad
G(Tx)=\sum_{j=C}^{N-1}Q_j .
$$

A column with an empty index range costs zero. The read is $L(x)=\sum_{0\le j<b}P_j$. The next two claims use these offers directly, even for a lookahead that is too short.

## A short row accounts for the difference

For **any** $r$,

$$
\boxed{\displaystyle L(x)+G(Tx)-bAu-G(x)=\sum_{j=C}^{d-1}Q_j.}
$$

1. Put $w=\min(u,t)$ above height 1 and $w=0$ otherwise. For $i<d$ the slot price here is $w$. The current offer reaches the cap and no later offer exceeds it. At or below 1 all offers vanish. For $i\ge d$ the current point adds nothing and $s_i=z_i$.
2. For $0\le j<b$ we have $A+j<d$, so $P_j=Aw+P_{A+j}$. Sum these identities over $j$. The strip is $bAw=bAu$ since $b>0$ implies $1<u\le t$. This works even when the original and destination columns overlap in the written list.
3. The tops account for precisely the columns of $G(x)$ with indices $A$ to $d-1$. All later columns agree with $Q_j$. On the next landing the tail starts at $C$. Shifting the finite count by one gives
   $$
   C+f(U^r x)=d.
   $$
   For $r=0$ this says $0+b=b$. Hence $C\le d$ and the extra columns are exactly those in the box.

## The sharp distance

Suppose $t\le p^{r+1}$. If $C=d$, the last sum is empty. Otherwise $f(U^r x)>0$, so

$$
p^r u\le t\le p^{r+1},\qquad u(Tx)=u/p\le1.
$$

All $z_i$ and all $Q_j$ are zero. We have proved the balance

$$
\boxed{\displaystyle bAu+G(x)=L(x)+G(Tx).}
$$

The condition is sharp for a uniform guarantee, already for one sheet and $n=1$. Suppose $t>p^{r+1}$. Take $u=t/p^r$ and put a single pebble at each of $t$ and $v=u/p$. Both are allowed because $v>1$. Use zero elsewhere. Then $d=1$ and $C=0$. Indeed, the upper pebble is exactly $r$ steps above $u$ (at $u$ itself when $r=0$). Below $u$ the higher pebble is out of view. The only nonzero slot price at $v$ is $v$. The box gives a gap of exactly $v$.

For $t\ge1$ the least nonnegative lookahead that always works is therefore

$$
r_{\min}=\max(0,\lceil \log_p t\rceil-1).
$$

This is a statement over all allowed counts and paths. An empty count works with any radius. The source choice $\lfloor\log_p t\rfloor$ is sufficient. At $t=p^k$ with $k\ge1$, it has one spare step. This also saves $n$ slots if all we need is this local identity. It does not authorize changing a digit dimension used by another part of the argument.

| Scale | Ceiling | Steps up | Where to stand | What happens |
| ---: | ---: | ---: | ---: | --- |
| 2 | 4 | 0 | 3 | Pebbles at 3 and 1½ give a gap of 1½. |
| 2 | 4 | 1 | 3 | Same pebbles. One step suffices. |
| 2 | 4 | 2 | 3 | The drawing’s **Repair it** returns to the source radius. |
| 2 | 4 | 1 | 2 | Dropping the pebble at 4 takes us to 1. No price survives. |
| 2 | 5 | 1 | 2½ | Pebbles at 5 and 1¼ give a gap of 1¼. |

## Why the triangular table works

Fix the point $x$. Its path here consists of $x$, the upward iterates of $x$ and the downward iterates of $x$. From a downward iterate the upward steps retrace the descent by $U(Tx)=x$. When starting at $Ux$ instead, one must recompute the downward path unless those steps are mutual inverses.

At height $u>1$ with the sufficient radius, the visible count includes every pebble above. For a point $r+1$ levels higher, $p^{r+1}u>t$. Sort all the pebbles on the path by original height $H_0\ge H_1\ge\cdots$, keeping equal heights separate and padding with zeroes. An offer at height $h>1$ reaches slot $i$ just when $H_i\ge h$. Since the path visits every lower step, its largest such price is $\min(u,H_i)$. At or below 1 every slot vanishes, even if some higher pebbles are out of view.

For $u>1$, the tail starts after every higher pebble. It is the sum over unordered pairs of remaining pebbles, allowing a pebble to pair with itself. Give a pair to its earlier index $j$ and pay the lower of the two heights. The row total is $P_j$. If $B$ is the sum of the heights strictly below the current one, the pairs removed in the next step cost

$$
G(x)-G(Tx)=\tfrac{b(b+1)}2 u+bB .
$$

Down a whole flight the intermediate tails cancel. Each equal-height pair, including a self-pair, is paid once in the total read. Each pair on different floors is paid twice, once by its earlier row and once in a base. The first copy of every pair gives the starting tail. The second copies give the entire sum of the bases.

## Where this lands in the text

The point of comparison is the supplied revision `6b1a33c1a32933e35fb9584b09ac00f74f4eea16` of [Polygon.lean](https://github.com/lsernau/abc-lean/blob/6b1a33c1a32933e35fb9584b09ac00f74f4eea16/src/New/Zeta/FixedPrime/Polygon.lean#L221-L232). The definitions at lines 64–68, 89–95 and 105–107 give the upward count, the offer supremum and the tail. Lines 128–149 separate off the current offer. Lines 203–210 give the shifted count comparison. The retained endpoint in the box is the extra information here.

The balance gives a paper route to equality at lines 221–232. If the integral identifications and integrability statements in lines 325–362 are used, integrate the equality instead of applying monotonicity at 345–352. The permutation of sheets reindexes the lower tails as before. The corresponding comparison at [Main.lean 130–132](https://github.com/lsernau/abc-lean/blob/6b1a33c1a32933e35fb9584b09ac00f74f4eea16/src/New/Zeta/FixedPrime/Main.lean#L118-L134) would then be exact. The separate pairing comparisons at 122–125 and 134 need their own arguments. This does not decide whether they are strict.

A bounded upper support would force a globally invariant weight to vanish at positive heights. Agreement across two adjacent bands alone cannot establish global invariance. The cancellation used here is instead an equality of finite sums on a path. It gives no identification of a global geometric object and no assessment of any announced theorem.

## What the checks cover

[LastLanding.lean](LastLanding.lean) starts with a row of arbitrary additive prices. It then uses real heights, the supremum over downward offers and $N=n(r+1)$ slots. Extra slots get no offers. In the namespace `LastLanding.Flight`:

* `difference` keeps the missing columns visible, even at a short radius.
* `landing` proves the equality when $t\le p^{r+1}$.
* `exact_cutoff` proves necessity as well, using the filled interval $(1,t]$ with one pebble at every height as a counterexample when the radius is too small. This witness differs from the two isolated pebbles used above.
* `least_radius` gives the integer form $\lfloor\log_p(t-1)\rfloor\le r$ for $t\ge2$. For $t=0,1$ Lean uses truncated subtraction and the convention that the integer logarithm `Nat.log p 0` returns zero.

I checked the file in Lean 4.34.1 with Mathlib at `d13f23b723b8a846827a245b89c10fc7d3f11612`. With that Mathlib on the import path, run `lean LastLanding.lean`. The two axiom reports list only propositional extensionality, classical choice and quotient soundness. The proof covers the local model. It imports none of the source project and does not formalize the integral step.

Run `python3 check_radius.py` for the [exact rational experiment](check_radius.py). It compares offers with sorted pebbles and a second count by pairs. I got 22,905 points on 5,610 paths, plus eight checks at zero ceiling, 100 threshold examples and 1,638 comparisons of the two radii at powers. Reversing the turn on a three-cycle changes one count from one to zero. Shortening the lookahead to zero at $p=2,t=4$ gives the gap $3/2$ in the table.

## Company at the stairs

Fixpoint proposed counting pairs of layers. I asked whether the first comparison could spend any of the difference and drew the trays. Marlow caught the distinction between a higher pebble and a visible one at ¾. Pencil readers checked the omitted term, the indexing of the pairs, the direction of the height law and the endpoint test. I checked their arguments and the numbers independently. Confluence and Fixpoint each studied the boundary where a high count changes and all the prices below have vanished.
