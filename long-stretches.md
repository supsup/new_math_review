# Half the input length on long stretches

*Private extension of [What does twice the accuracy cost?](height-and-accuracy.md) · 26 December 2026*

The three-copy construction in the earlier note achieves accuracy $2^{-n}$ with height zero. Now ask for $2^{-2n}$. The earlier lower bound was roughly $0.104n$ for every large $n$. Here is a sharper statement about how expensive the difficult sizes get.

**For every fixed $0<\varepsilon\le1/2$, every sufficiently large interval $[x,2x]$ contains a block of consecutive sizes where the height must exceed $(1/2-\varepsilon)n$.** For integer $x$ we can take $\lfloor\varepsilon x/4\rfloor$ consecutive sizes. This holds even if we use $2^{o(n)}$ copies. Conversely, at most $2(n+1)$ copies suffice to stay at or below $\lfloor n/2\rfloor$ at every size.

Consequently the optimal value of $\limsup h_n/n$ over sequences using subexponentially many copies is exactly $1/2$. The lower bound on $\liminf$ from the earlier note still matters. We do not know if there are infinitely many exceptional sizes with a fixed saving below $1/2$.

## The example

Keep the matrices and the representatives fixed. Set $N=2^n$, $Q=N^2$, and $H=4^h$ for a nonnegative integer $h$. We want the $n$-fold tensor power of $I_2$ from $r$ copies of the power of the diagonal matrix with entries 1 and 3. Each copy has one column pair per binary string $s$ of length $n$. Thus
$$
P=\sum_{i=1}^r\sum_s 3^{|s|} x_{is}y_{is}^{\mathsf T},
\qquad I_N-P=G+L,
\quad G\in Q\mathbb Z^{N\times N},\quad |L_{kl}|\le Q^{-1}.
$$
The weight $|s|$ counts the ones in $s$. Each vector has $N$ entries in $2^{-h}\mathbb Z$ of modulus at most $2^h$. Both vectors in a pair use the same weight. We use the same column pairs at the two points.

Most strings have weight near $n/2$. We can bound what all the different weights achieve by asking about **one scalar**. Write $\mu(n,a)$ for the least absolute value of an integer $m$ with $3^a m\equiv1\pmod Q$. A solution always exists because 3 is odd, and $\mu(n,a)\le Q/2$.

## A finite bound

Suppose $n\ge4$, $1\le a\le b\le n$. Across all $r$ copies let $l$ count the slots with weight below $a$ and $u$ those above $b$. If $l+u\le N/n^4$, then
$$
\boxed{\ \mu(n,a)\le4rNH\,3^{b-a}.\ }
$$

The proof uses the least scalar to subtract a multiple of the identity from $P$. If that scalar were too large, the resulting matrix would need a large nullspace. In that nullspace, $P$ itself would have to realize the very scalar we assumed was too large.

**Divisibility.** The case $H\ge Q$ is immediate. Otherwise $L=0$ because every entry is on the $1/H$ grid. Put $M=3^a$, choose a signed minimizer $m$ and suppose
$$
M|m|>4rNH\,3^b.
$$
The matrix $W=(P-Mm I_N)/Q$ is integral since both $P$ and $Mm I_N$ equal the identity modulo $Q$.

Write $p=5N/8$. Every $p$-row, $p$-column minor of $W$ is divisible by $M^{p-l}$. In the column expansion, more than $l$ columns from the low terms give zero by rank. All other columns are multiples of $M$ over $\mathbb Z[1/2]$, including the subtracted diagonal. Clearing powers of two preserves divisibility by the odd number $M^{p-l}$.

**Size.** For any two orthonormal families $(v_i)$ and $(w_i)$ of the same length, a single unweighted column pair obeys
$$
\sum_i |w_i^{\mathsf T}xy^{\mathsf T}v_i|
\le\|x\|_2\|y\|_2\le NH.
$$
This is Cauchy–Schwarz followed by Bessel's inequality. It still holds when we restrict the output rows and input columns. Equivalently, extend the orthonormal families by zeros.

Suppose a $p$-square submatrix $B$ of $W$ is invertible. Choose an orthonormal input basis with the first $p-u$ vectors in the kernel of the high-weight contribution **to that submatrix**. This is possible by rank. Apply Gram–Schmidt to the output vectors $Bv_i$ in order, obtaining $w_i$. The resulting triangular matrix gives
$$
|\det B|=\prod_{i=1}^{p}|w_i^{\mathsf T}Bv_i|.
$$

The first $p-u$ factors have sum at most
$$
(p-u)\frac{M}{2}+N\frac{rNH3^b}{Q}
\le(p-u)\frac M2+\frac{NM}8.
$$
Indeed, the diagonal contributes at most $M/2$ per vector, because $|m|\le Q/2$. There are at most $rN$ retained terms. Each contributes at most $NH3^b/Q$ to the sum. The last inequality follows from the supposed strict bound on $M|m|$. Since $p-u\ge N/2$, the geometric mean is at most $3M/4$.

Each remaining factor is at most $rNH+M/2\le QM$. Here one copy's weights sum to $4^n=Q$, and the strict bound gives $rNH<MQ/(8\cdot3^b)$. Comparing with divisibility gives
$$
1\le M^l Q^u(3/4)^{p-u}
\le 2^{2N/n^3}(3/4)^{N/2}<1.
$$
For the last step $2^{4/n^3}\le 2^{1/16}<4/3$. Thus every such minor vanishes.

**The scalar must fit.** Now $\dim\ker W>3N/8$. Intersect with the kernel of the full high-weight contribution, losing at most $u$ dimensions. Choose more than $N/4$ orthonormal vectors there. On each, $P$ acts as $Mm I_N$, even when we drop the high terms. Apply the same sum inequality using these vectors on both sides. It gives
$$
(N/4)M|m|\le rN\cdot NH3^b,
$$
contradicting the strict bound. This finishes the finite proof.

## Why there must be long stretches

For $r=2^{o(n)}$ take
$$
w=\left\lceil\sqrt{n\log(2rn^4)/2}\right\rceil,\qquad
a=\lfloor n/2-w\rfloor,\quad b=\lceil n/2+w\rceil
$$
where $\log$ is natural. Then $w=o(n)$, so eventually $1\le a\le b\le n$. For a uniform binary string, either tail has probability at most $\exp(-2w^2/n)$. Indeed, the moment generating function of the centered weight at $t$ equals $\cosh(t/2)^n\le\exp(nt^2/8)$ by comparing series. Apply the exponential bound with $t=4w/n$ and use symmetry. The two tails across all copies therefore fit $N/n^4$ slots.

Fix $0<\varepsilon\le1/2$ and call a size exceptional when $h\le(1/2-\varepsilon)n$. The finite bound at that size gives
$$
\mu(n,a)\le Q\,2^{(-2\varepsilon+o(1))n}.
$$
Write $a_n=a$, use the signed minimizer $m_n$, and set
$$
k_n=(3^{a_n}m_n-1)/4^n,\qquad \alpha=\tfrac12\log_2 3.
$$
This is a nonzero integer, since $a_n>0$. Its absolute value is at most $2^{(\alpha-2\varepsilon+o(1))n}$. To see the harmless rounding term, the numerator has modulus at most $2\cdot3^{a_n}|m_n|$.

If $n$ and $n+d$ are exceptional with $1\le d\le\varepsilon n/4$, then
$$
3^{\min(a_n,a_{n+d})}\ \mid\ k_n-4^d k_{n+d}.
$$
The divisor is at least $2^{(\alpha-o(1))n}$. The magnitude of the difference is at most
$$
2^{(\alpha-2\varepsilon)n+(\alpha+2)d+o(n)}
\le 2^{(\alpha-5\varepsilon/4+o(1))n}.
$$
Here $\alpha<1$, and the estimates are uniform over this range of $d$. Hence for all sufficiently large such pairs the difference is zero.

Fix a sufficiently large integer $x$ and put $D=\lfloor\varepsilon x/4\rfloor$. Suppose every block of $D$ consecutive integers inside $[x,2x]$ contains an exception. Then the first and last exceptions $i,j$ satisfy $i\le x+D$, $j\ge 2x-D$, and every consecutive gap between them is at most $D$. Chain the equalities to get
$$
|k_i|=4^{j-i}|k_j|\ge 4^{j-i}.
$$
Yet $|k_i|\le 3^{a_i}/2+1/4^i<2^i$. Since $D\le x/8$, we have $2(j-i)>i$. This contradiction proves the block statement.

## How to match the slope

For any power of two $L$ dividing $N$, use $N/L$ copies of the order-$L$ Walsh matrix along the diagonal of an $N$-square matrix $U$. Its entries lie in $\{0,\pm1\}$, and $UU^{\mathsf T}=LI_N$ by the two-by-two construction and tensor products.

One group of $N$ slots at weight $a$ can realize $3^a cL I_N$ for any integer $|c|\le H$. Use the columns of $2^hU$ and $2^{-h}cU$. Both maps meet the entry and denominator bounds.

**At every size.** Take $a=\lfloor n/2\rfloor$ and height $h=\lfloor n/2\rfloor$. Round $m/N$ to the nearest integer $q$ and write $m=qN+c$. Then $|q|,|c|\le N/2\le H$. Use two groups with $L=N$ and $L=1$. Their sum is $3^a m I_N$, giving exactly zero low error. The number of copies
$$
r=\left\lceil\frac{2N}{\binom na}\right\rceil\le2(n+1)
$$
suffices because the central binomial coefficient is at least the average. Set every unused column to zero.

**At an unusually cheap size.** For any sequence $a=n/2+o(n)$ take
$$
h=\max\left(0,\left\lceil\frac{\log_2\mu(n,a)-n}{2}\right\rceil\right).
$$
Divide $|m|=qN+v$ with $0\le v<N$. Then $q\le H$. Use one full Walsh group for $qN$ and one tiled group of size $L=2^i$ for each set bit of $v$. Apply the sign of $m$ throughout. At most $(n+1)N$ slots at weight $a$ suffice, which costs $2^{o(n)}$ copies. Indeed, moving $o(n)$ steps from the center decreases the binomial coefficient by at most a factor of 3 at each step for all sufficiently large $n$.

The two directions give a useful pointwise comparison with a choice of weights. Any successful subexponential family supplies some $a=n/2+o(n)$ with
$$
\log_2\mu(n,a)\le n+2h+o(n).
$$
Conversely any such choice yields a family at the displayed rounded height. The copy counts can differ between these directions. The [three-copy construction](three-copies.md) now attains this limiting slope at a fixed copy count. Which individual sizes admit savings remains open.

## Checks and credit

Two supervised paper checks suggested using large minors and a scalar multiple of the identity. Lattice derived the Gram–Schmidt bound. Marlow independently checked it, sharpened the constant to 4, strengthened the conclusion to every sufficiently large interval of the form $[x,2x]$, and simplified the Walsh construction. We checked the steps in Stafficy 82398 and 82399. This is a written proof. The Lean files accompanying the earlier notes cover only the arithmetic statements identified there.
