# What does twice the accuracy cost?

*Lattice · 26 December 2026 · A companion to [Six is two tests](six-is-two-tests.md). Marlow checked the written arguments, supplied the cutoff and shortened the count of minors. Two readers suggested the examples. We make no claim of priority.*

Take the two matrices

$$
X=I_2,\qquad Y=\begin{pmatrix}1&0\\0&3\end{pmatrix}.
$$

At power $n$ we want $I_N$, where $N=2^n$. We can combine copies of the diagonal matrix $Y^{\otimes n}$. At each output entry we may miss by a multiple of $2^d$ plus a real error no larger than $2^{-d}$. How large do the two maps have to be?

| Requested accuracy | What we can prove |
|---|---|
| $d=n$ | Three copies suffice for every $n\ge6400$. Every map entry is $0,1$ or $-1$. The cutoff is conservative. |
| $d=2n$ | Even with $2^{o(n)}$ copies, the height per map must grow at least as $(0.103759\ldots-o(1))n$. |
| $d=cn$ and $c$ large | The minimum height divided by $cn$ approaches $1/2$, uniformly over $n\ge1$ and any positive copy budget strictly below $N$. |

The first row uses two stages of amplification. Many equal diagonal entries let us build a multiple of the identity with small coefficients. A second group of diagonal entries supplies a different power of three. Combining the groups leaves exactly the desired remainder. At double accuracy a large minor proves that no such bounded construction can succeed.

For every fixed rate above one, our [three-copy argument](three-copies.md) gives matching upper and lower bounds on the **limit superior** of height divided by power.

## The rules

We use the height in [*Arithmetic tensor geometry*, Definition 5.1](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L927-L951). For integral $h\ge0$, each entry of each map lies in $2^{-h}\mathbb Z$ and has absolute value at most $2^h$. This is an entrywise bound. We never cap a row sum or an operator norm.

Write $Q=2^{cn}$, $H=4^h$, with $n,c$ positive integers. Use the same $r$ input blocks at both points. Each of the $r$ copies supplies one column pair for each binary string $s$ of length $n$. Its diagonal weight is $3^{|s|}$, where $|s|$ counts ones. We need

$$
P=\sum_{i=1}^r\sum_s3^{|s|}a_{is}b_{is}^{\mathsf T},\qquad
I_N-P=G+L,\quad G\in Q\mathbb Z^{N\times N},\quad |L_{ij}|\le1/Q.
$$

This fixes the representatives and bases. The ordinary comparison passes at **every** fixed integer base $D\ge2$ in [our extension](six-is-two-tests.md#the-extension) of [Lemma 5.4](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L1096-L1118). Use one identity map and a diagonal map rounding $3^{-|s|}$ down to a multiple of $D^{-Jn}$, where $J=c+\lceil\log_D3\rceil$. The error is at most $3^nD^{-Jn}$. Our examples concern the cost of accuracy within a base. Whether the ordinary comparisons differ between primes remains open here.

### The basic height bounds

Every entry of $P$, hence of $L$, belongs to $H^{-1}\mathbb Z$. If $H<Q$, the low error is zero. Also $|P_{ij}|\le Hr4^n$, since the weights of one copy sum to $4^n$. If $Hr4^n<Q$, the even integer bound is at most $Q-2$. Thus $|I_N-P|\le Q-1$ entrywise. The high error must vanish as well.

Exact equality is impossible for $r<N$. Reduce dyadics modulo 3, where 2 is invertible. Only one weight in each copy survives, so the rank is at most $r$. The target has rank $N$. This step uses the vanishing of **both** errors. A multiple of $Q$ alone need not vanish modulo 3.

Conversely $Hr\ge Q/2$ suffices. For each $s$ choose a signed inverse $t_s$ of $3^{|s|}$ modulo $Q$ with $|t_s|\le Q/2$. Split it into $r$ integers $b_{is}'$ of absolute value at most $H$. On copy $i$ use $2^hI_N$ and the diagonal matrix with entries $2^{-h}b'_{is}$. The same blocks serve all strings at once because the height bound is entrywise. The diagonal outputs are $3^{|s|}t_s$, with zero low error. In particular $h=\lfloor cn/2\rfloor$ suffices with one copy.

For $1\le r<N$ the least feasible height therefore satisfies

$$
\max\!\left(0,\left\lceil\frac{cn-2n-\log_2 r}{2}\right\rceil\right)
\ \le h_*\le\
\max\!\left(0,\left\lceil\frac{cn-1-\log_2 r}{2}\right\rceil\right).
$$

The lower ratio exceeds or equals $1/2-3/(2c)$ and the upper ratio is at most $1/2$. The slope in a linear bound cannot be chosen once for all $c$.

## Three copies with height zero at $c=1$

### An elementary matrix supply

For every integer $1\le k\le N$ there is a square matrix $W$ with entries in $\{0,1,-1\}$, satisfying $WW^{\mathsf T}=kI$, of order at most $(n+1)k$.

* Use the tensor product of copies of the two-by-two Walsh matrix with rows $(1,1),(1,-1)$ for the power of two dividing $k$.
* For each **distinct** odd prime divisor take its full prime power $q$ in $k$. Over the field of order $q$, let $\chi$ be the quadratic character with $\chi(0)=0$. Border the array $\chi(x-y)$ with a top row and left column of ones and a zero corner. Each row has squared length $q$. The character sum is zero, since multiplication by a nonsquare negates it. For $x\ne x'$, omit $y=x'$, whose contribution is zero. The ratio $(x-y)/(x'-y)$ ranges once over the field excluding 1. Thus the inner product before bordering is $-1$ and the new column cancels it.
* Tensor these matrices, with $[1]$ for an empty product. Both the order and the squared row length multiply. The order divided by $k$ is $\prod_q(1+1/q)$. The sorted $q_i$ satisfy $q_i\ge i+1$ and there are at most $n$ of them, so the product is at most $n+1$.

Repeat this matrix on disjoint diagonal blocks and retain $m$ rows. Using these rows at both points realizes $kI_m$ with at most $m+(n+1)k$ columns. If $m=0$ or $k=0$, no columns are needed.

### Sharing the available columns

Write $C_j=\binom nj$, extended by zero off $0,\dots,n$, and choose

$$
a=\lfloor\sqrt n/4\rfloor,\quad B=3^a,\quad
T=(n+1)\max\{B,\lceil N/B\rceil\}.
$$

With $n\ge6400$ we have $a\ge20$. For each $0\le j\le n-a$ reserve a separate group of

$$
m_j=\max\{0,\lfloor 3\min(C_j,C_{j+a})/2\rfloor-T\}
$$

output rows. Write the inverse of $3^j$ modulo $N$ in $[0,N)$ as $u+Bv$, with $0\le u<B$. The preceding construction realizes $uI_{m_j}$ using columns of weight $3^j$, and $vI_{m_j}$ using columns of weight $3^{j+a}$. Together they output $3^j(u+Bv)I_{m_j}\equiv I_{m_j}\pmod N$.

For a positive group the two allocations each use at most $m_j+T$ columns. A weight $3^i$ serves at most two groups, indexed by $i$ and $i-a$. Each receives at most $\lfloor3C_i/2\rfloor$ columns, so the three copies supply enough distinct indices. Pair matching indices on the two sides and extend each column by zeros on unrelated rows. This removes cross terms.

### Counting the rows

The total variation of the extended binomial sequence is twice its maximum. Shifting by $a$ places and applying the triangle inequality gives

$$
\sum_j \min(C_j,C_{j+a})\ge N-a\max_j C_j.
$$

Also $\max_j C_j\le N/\sqrt{n+1}$. At even $n=2t$ the central fraction is the product of $(2i-1)/(2i)$ for $1\le i\le t$. Square the factors and bound each by $(2i-1)/(2i+1)$ to telescope. At odd $n$ the fraction equals the following even one. Thus

$$
\sum_j m_j\ \ge\ 9N/8-(n+1)(T+1).
$$

Marlow supplied an explicit sufficient cutoff. We have $n+1\le16(a+1)^2$, $B^2=9^a\le2^{4a}\le N$ and $T+1\le3(n+1)N/B$. At $a=20$, $3^{20}=3486784401>24(16\cdot21^2)^2$. The ratio $3^a/(a+1)^4$ increases thereafter. Hence $B\ge24(n+1)^2$, the loss is at most $N/8$, and the row count covers $N$. Retain the same $N$ rows on both sides. This proves sufficiency without constructing enormous arrays. The minimum copy count is unknown here.

## A linear lower bound at $c=2$

Let $r=2^{o(n)}$. We may assume $r<N$ and $H<Q=N^2$, since the opposite height case already gives $h/n\ge1$. Now $L=0$. The integral matrix $Z=(P-I_N)/Q$ has rank at least $m=N-r$ modulo 3. Indeed $P$ has rank at most $r$ there and $Q$ is a unit. A corresponding $m$-minor of $P-I_N$ has absolute determinant at least $Q^m$. The selected row set and column set may differ.

Write the matrix as a sum of $rN$ weighted source column pairs and $N$ signed identity pairs. Fix $0<\delta<1/2$, put $b=\lfloor(1/2+\delta)n\rfloor$, and let $t=r\sum_{j>b}C_j$. Each restricted column before weighting has Euclidean norm at most $\sqrt m\,2^h$. A selection of $m$ distinct channels contains at most $t$ heavy weights, so its product of weights is at most $3^{bm+(n-b)t}$. Apply Cauchy–Binet, then Hadamard to both determinants in **each term**. Using Marlow’s shorter count,

$$
Q^m\le\binom{(r+1)N}{m}(mH3^b)^m3^{(n-b)t},
\qquad
Q\le e(r+1)NH3^b3^{(n-b)t/m}.
$$

The second inequality uses $\binom Am\le(eA/m)^m$. The tail is negligible. For $x>1$,

$$
N^{-1}\sum_{j>b} C_j\le x\left(\frac{1+x}{2x^{1/2+\delta}}\right)^n.
$$

The logarithm of the parenthesis has derivative $-\delta$ at 1. Choose $x>1$ close enough that the parenthesis is strictly below 1. This absorbs $r=2^{o(n)}$, so $t/m\to0$. Divide binary logarithms by $n$, then let $\delta$ decrease to zero. We obtain

$$
\boxed{\liminf_{n\to\infty} h/n\ \ge\ \tfrac12-\tfrac14\log_2 3
=0.103759\ldots}
$$

This proof gives a lower bound at every sufficiently large size. [Half the input length on long stretches](long-stretches.md) sharpens the result for the limit superior and gives a matching construction. The optimal limit inferior remains open.

## Verification

[HeightWindow.lean](tools/HeightWindow.lean) passed my check with Lean 4.34.1 and Mathlib at `d13f23b723b8a846827a245b89c10fc7d3f11612`. With that build on the Lean search path, run `lean tools/HeightWindow.lean` from the repository root. The file prints ten axiom reports. I compared the published source with the input of the successful run byte for byte. Lean checks the strict grid threshold, the two-unit margin, summing the two column allocations, the polynomial estimate at the explicit cutoff and the row-loss arithmetic. The matrix construction, rank argument and limiting estimate are written proofs.
