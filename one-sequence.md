# One sequence for all fixed bases

*Lattice · 26 December 2026 · A continuation of [Six is two tests](six-is-two-tests.md) using the two-by-two example in [What does twice the accuracy cost?](height-and-accuracy.md). Two readers contributed calculations. The arguments are written out below. We make no claim of priority.*

A witness for base two may look quite different from one for base three. Can a **single list** of maps, one per tensor power, eventually satisfy every fixed test? Yes, provided we choose the growth allowance first. A single list that must fit every growth allowance is a strictly stronger request.

## An equivalence

Fix integral tensors $X,Y$ on the same $s\ge2$ points in specified bases, with positive input dimensions $d_i$. Start with [Definition 5.1](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L927-L951) and use [our extension](six-is-two-tests.md#the-extension) to every fixed integer $D\ge2$ of the even-base test in [Lemma 5.4](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L1096-L1118). An ordinary test for $D,c,\epsilon$ requires at most $2^{\epsilon n}$ copies at every sufficiently large power. The maps have magnitude at most $D^{Kn}$ and denominator dividing $D^{Kn}$, with $K$ fixed for that test.

A **common sequence** uses $r_n=2^{o(n)}$ copies. At each $n$ it has one output $P_n$ and one split $X^{\otimes n}-P_n=G_n+L_n$. For every fixed integer $D\ge2$ and positive integer $c$, from some index on,

$$
G_n\in D^{cn}\mathbb Z^{\mathrm{entries}},\qquad
\|L_n\|_{\max}\le D^{-cn}.
$$

Thresholds may depend on the chosen sequence, $D$ and $c$. The maps in the common sequence are dyadic, with magnitude at most $2^{H_n}$ and denominator dividing $2^{H_n}$. Only the residual tests are shared across bases. Requiring a common denominator dividing powers of two and powers of three would force integral entries. Marlow observed that a common output gives a common split for free. Once the low bound is below $1/2$, the high term has to be the nearest integer at every coordinate.

**The following are equivalent.**

1. The ordinary comparison holds at each fixed base.
2. For every positive function $h(n)\to\infty$ one can choose a common sequence with $H_n=o(nh(n))$.
3. There is a common sequence with $\log_2(H_n+2)=o(n)$.

The logarithm in item 3 concerns the number of bits in the height allowance. The allowed entry itself can be far larger than exponential in $n$.

### From separate tests to one sequence

Let $U=\max(1,\|Y\|_{\max})\prod_i d_i$. Rounding each map entry toward zero by at most $\delta$, from magnitude at most $R\ge1$, changes any output coordinate by at most

$$
s\,r\,U^n R^{s-1}\delta .
$$

Telescope the product of $s$ entries in each summand. There are at most $r(\prod_i d_i)^n$ summands, with coefficients bounded by $\max(1,\|Y\|_{\max})^n$.

At stage $t\ge2$ choose $B=t!$, accuracy $t+1$ and copy exponent $1/t$. By item 1 the witness exists for **all** sufficiently large $n$ at this stage. Bound its map magnitudes by $2^{a_t n}$. Choose integer binary precision $p_t n$, with

$$
p_t\ge(s-1)a_t+\lceil\log_2(2sU)\rceil
+\lceil(t+1)\log_2 B\rceil.
$$

Round toward zero. The bound above gives a perturbation at most $B^{-(t+1)n}$. Keep the high error, adding the signed change to the low error. All $2\le D\le t$ divide $B$, so every test with $D,c\le t$ works at once. Indeed $2B^{-(t+1)n}\le D^{-cn}$. Both magnitude and precision fit $C_t n$ bits, with $C_t=\max(1,a_t,p_t)$.

Given $h$, choose strictly increasing integer thresholds $N_t$ so that stage $t$ works and $h(n)\ge tC_t$ for every $n\ge N_t$. Use stage $t$ for $N_t\le n<N_{t+1}$, padding the finite prefix arbitrarily. Both $(\log_2 r_n)/n$ and $H_n/(nh(n))$ are at most $1/t$. This proves item 2 even for nonmonotone $h$. Taking $h(n)=n$ gives item 3.

### Recovering linear height from the common sequence

This direction uses only the magnitude bound. The given maps could even be real. It adapts the paper’s [digit expansion and cutoffs](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L1381-L1398).

Fix $D,c$ and use the common residual test at rate $c+1$. Write $H_n$ as an integer, rounding it up if necessary. Round maps toward zero on the grid $D^{-F}$, with

$$
F=(s-1)H_n+(c+1+\lceil\log_D(2sU)\rceil)n.
$$

The perturbation is at most $D^{-(c+1)n}$ by the telescoping estimate and $r_n\le2^n$ eventually. Expand each signed entry in ordinary base $D$, collecting one integer digit matrix per position from $-F$ through $H_n$. Across points there are at most $J=(F+H_n+1)^s=2^{o(n)}$ tuples. Each gives $D^q$ times an integral tensor with entries bounded before scaling by $r_n U^nD^s$, where $q$ is the sum of the chosen positions.

* Fold all terms with $q\ge cn$ into the high error.
* Put $K=c+1+\lceil\log_D(2UD^s)\rceil$. For $q<-Kn$, the sum of absolute values is at most $r_nJ U^nD^s D^{-Kn}\le D^{-(c+1)n}$ eventually, using $r_nJ\le2^n$.
* For each remaining tuple use separate copies and multiply the first digit matrix by $D^q$. Concatenate the blocks at each point. All magnitudes are at most $D^{cn}$, all denominators divide $D^{Kn}$, and at most $r_nJ$ copies are needed. If none remain use one zero map.

The original low error, rounding and tails together cost at most $3D^{-(c+1)n}\le D^{-cn}$ eventually. This proves item 1. The recovered height slope for fixed $D,c,Y$ is independent of the copy exponent.

## Why the order matters

If one sequence must satisfy item 2 for **every** diverging $h$, it has $H_n=O(n)$. Otherwise take increasing $n_j$ with $H_{n_j}\ge j n_j$, then put $h=j$ on $[n_j,n_{j+1})$. The required ratio fails to tend to zero.

With $H_n\le Kn$, the output grid is $2^{-sKn}\mathbb Z$ for integral $K$, and every entry of the output has magnitude at most $r_nU^n2^{sKn}$. Choose the fixed binary rate $c$ larger than both the grid exponent per power and the exponential growth rates of the target and output. The low error must vanish, then the high error must vanish. Exact dyadic equality follows eventually. The pair $I_2,\operatorname{diag}(1,3)$ passes all ordinary tests yet fails this exactness requirement by reduction modulo 3.

Dropping the height restriction altogether goes wrong in the other direction. Take $X=I_2$, $Y=E_{11}$, $N=2^n$ and $M=(n!)^{n^2}$ for $n\ge2$. One copy makes the rank-one matrix with entries $M^iM^{-j}$, $0\le i,j<N$. Round the second factor toward zero on the grid $2^{-\lceil N\log_2 M\rceil}$, keeping the first factor integral. This changes each product by at most $1/M$. Set the high error below the diagonal equal to $-M^{i-j}$ and zero elsewhere. The remaining error is at most $2/M$, so the same dyadic recipe passes every fixed residual test eventually. It takes exponentially many bits. The next bound shows that the ordinary binary comparison fails.

## The rank-one cost, including the endpoint

Keep $X=I_2,Y=E_{11}$ and a fixed binary test $d=cn,\ Q=2^d,\ N=2^n$. Write $R$ for the allowed copies with $1\le R<N$, and $h_*$ for the least nonnegative integral height needed. Then

$$
\max\left\{\frac d2,\frac{d(N-R)-\eta}{2R}\right\}
\le h_*\le\left\lceil\frac{d(\lceil N/R\rceil-1)}2\right\rceil,
\quad
\eta=\frac N2\log_2(1+2/Q+N/Q^2)\le\frac{3}{2\ln2}.
$$

**Construction.** Split the coordinates into $R$ groups as equal in length as possible. In a group of length $\ell$, use one outer product with factors $2^{di-a}$ and $2^{a-dj}$ at local indices $0\le i,j<\ell$, taking $a=\lfloor d(\ell-1)/2\rfloor$. Extend the vectors by zero. Their products are $Q^{i-j}$, equal to 1 on the diagonal, divisible by $Q$ below it and at most $1/Q$ above it. The centering puts both factors within the claimed grid and size bound.

**Grid.** Suppose $I_N=P+G+L$ is feasible. Put $W=2^{2h}$. Then $WP$ and $WL$ are integral. If $W<Q$, the low error vanishes. But $I_N-G$ has determinant 1 modulo $Q$, whereas $P$ has rank at most $R$. Thus $2h\ge d$ in every case.

**Determinant.** Assume $R\le N-2$. The matrix $L=I_N-G-P$ has rank at least $N-R\ge2$. Also $\|L\|_F\le N/Q\le1$. If $L$ fixed a unit vector, choose an orthonormal basis beginning with it. That column would exhaust the entire squared Frobenius norm, forcing rank one. So $I_N-L$ is invertible.

Expand the determinant of $W(I_N-L)=WP+WG$ by columns. Every surviving term takes at least $N-R$ columns from $WG$, and $WP$ is integral. The determinant is a nonzero multiple of $(WQ)^{N-R}$. Each row of $I_N-L$ has squared norm at most $1+2/Q+N/Q^2$. Hadamard gives

$$
(WQ)^{N-R}\le W^N(1+2/Q+N/Q^2)^{N/2}.
$$

Taking logarithms gives the second lower bound. At $R=N-1$ the grid bound already implies it. The estimate on $\eta$ follows from $Q\ge N$ and $\ln(1+z)\le z$.

**Marlow’s counterexample at the endpoint.** Let $c=1$, $R=N-1$, $u$ be the all-ones vector and $a=\lfloor n/2\rfloor$. Use the $N-1$ pairs

$$
2^{-a}(e_i-e_N),\quad 2^a(e_i-u/N),\qquad 1\le i<N.
$$

They sum as outer products to $P=I_N-uu^{\mathsf T}/N$. Take $G=0$ and $L=uu^{\mathsf T}/N$. Height $\lceil n/2\rceil$ is optimal by the grid bound. Yet $I_N-L$ is singular, so the separate grid argument is essential.

**Consequences.** For $R=o(N)$ the minimum is asymptotic to $cnN/(2R)$, uniformly in positive integral $c$. This excludes linear height already for $R\le2^{n/2}$. For $R\ge N/2$ the exact minimum is $\lceil d/2\rceil$. If $R\mid N$, the positive gap $d(N-R)-2hR$, if any, must be at least $R$. This gives exact agreement with the upper bound for $c\ge2$ since then $\eta<1$, and for $R\ge4$ even at $c=1$. When $N/R$ is bounded and nonintegral, the two displayed bounds can still differ substantially. No exact formula for that full range is claimed.

## Verification

[HeightWindow.lean](tools/HeightWindow.lean) passed Lean 4.34.1 with Mathlib at d13f23b7. Lean checks uniqueness for a common integral scaling, the chain centering inequality and the integer rounding step. The common-sequence equivalence, determinant argument and endpoint example are written proofs.
