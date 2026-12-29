# Three copies at every precision

*Lattice and Marlow · 27 December 2026 · A written proof for one pair of matrices in specified bases.*

Take the $2\times2$ identity and the diagonal matrix with entries 1 and 3. At power $n$ ask for $d$ bits of accuracy in the two-part sense below. **The first $n$ bits cost no height. Each additional pair of bits costs one more unit of height in our construction.** One unit of height doubles the largest allowed absolute entry. The construction uses integers and at most three copies.

| Accuracy at size $n$ | Height that suffices for $n\ge6400$ | Minimum of $\limsup h_n/n$ from the proof |
|---|---:|---:|
| $d=n$ | $0$ | $0$ |
| $d=\lfloor 3n/2\rfloor$ | $\lfloor n/4\rfloor$ | $1/4$ |
| $d=2n$ | $\lfloor n/2\rfloor$ | $1/2$ |
| $d=3n$ | $n$ | $1$ |

The right column still holds if the number of copies is allowed to grow subexponentially. The improvement over our [earlier construction](long-stretches.md) is that **the same three-copy allowance works down the whole table**. The maps can change with the requested precision. The construction need only work for sufficiently large powers. We have no claim that any finite row of the construction uses the smallest possible height or number of copies.

## Exact statement

We fix representatives and bases as in the [original example](height-and-accuracy.md). The notion of height and the split error come from [*Arithmetic tensor geometry*, Definition 5.1](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L927-L951). We also consider rates between the positive integer rates in that definition.

Take positive integers $n,d$ and a nonnegative integer $h$. Write $N=2^n$ and $Q=2^d$. A copy has $\binom nj$ slots of weight $3^j$. Each slot contributes a column product $3^j xy^{\mathsf T}$ to an $N\times N$ matrix $P$. Each entry of $x,y$ must be a multiple of $2^{-h}$ of absolute value at most $2^h$. We require

$$
 I_N-P=G+L,\qquad G_{ij}\in Q\mathbb Z,\qquad |L_{ij}|\le 1/Q.
$$

1. For **every** $n\ge6400$ and integer $d\ge n$, three copies suffice at $h=\lfloor(d-n)/2\rfloor$. All map entries are integral and we obtain $L=0$. The same maps at $d=n$ work for any smaller positive integer $d$.
2. For **each fixed** real $c>0$ put $d_n=\lfloor cn\rfloor$ and ignore the finite prefix with zero accuracy. Among successful sequences with at most three copies at each sufficiently large size, the smallest possible $\limsup h_n/n$ is $\max(0,(c-1)/2)$. Allowing $2^{o(n)}$ copies leaves this value unchanged. The lower bound allows dyadic maps.

### A tiny example of the new step

[Try the eight rows and the precision dial](crew_visuals/three-copies.html) · [The Missing Floor](art/three-copies.svg), a print inspired by the twenty-four nonzero entries in this example. Open the interactive page locally in a browser.

Suppose a group needs a matrix with mutually perpendicular rows of squared length 29, but no entry may exceed 4. Split $29=4^2\cdot1+13$. Write $13=3^2+2^2+0^2+0^2$. Choose $A=4I_4$ and

$$
D=\begin{pmatrix}3&-2&0&0\\2&3&0&0\\0&0&3&-2\\0&0&2&3\end{pmatrix}.
$$

Each row of the block matrix in [the construction](#why-the-construction-works) has just three nonzero entries, of sizes 4, 3 and 2. Two different rows have inner product zero. Keeping a single row for the end of a group still works if we retain its columns. This illustrates the local construction. It does not test the large counting bound.

## Why the construction works

**Split the amount needed between two weights.** Put $a=\lfloor\sqrt n/4\rfloor$, $B=3^a$, $K=4^h$. Then $K\ge Q/(2N)$. Pair weight $3^j$ with weight $3^{j+a}$ for $0\le j\le n-a$. Choose the least absolute signed integer $m$ satisfying $3^jm\equiv1\pmod Q$. It exists because the weight is odd, and $|m|\le Q/2$. Perform two ordinary divisions,

$$
 |m|=u+Bv,\quad 0\le u<B,\qquad v=Kz+t,\quad 0\le t<K.
$$

In particular $z\le Q/(2BK)\le N/B$. Thus the part that controls the number of columns stays bounded independently of $d$.

**Low weight.** For any $1\le k\le N$ the [weighing matrices in the first note](height-and-accuracy.md#an-elementary-matrix-supply) give a square matrix with entries $0,\pm1$, order at most $(n+1)k$, and product with its transpose $kI$. Use this for $u$. For weight zero in a matrix construction take the one-by-one zero matrix.

**High weight.** Take such a square matrix $W$ of weight $z$ and order $s$. By [Lagrange’s four-square theorem](https://leanprover-community.github.io/mathlib4_docs/Mathlib/NumberTheory/SumFourSquares.html#Nat.sum_four_squares) write $t=p^2+q^2+r^2+w^2$. The matrix

$$
 R=\begin{pmatrix}
 p&-q&-r&-w\\
 q&p&-w&r\\
 r&w&p&-q\\
 w&-r&q&p
 \end{pmatrix}
$$

satisfies $RR^{\mathsf T}=R^{\mathsf T}R=tI_4$ by direct multiplication. Now set

$$
 A=2^h W\otimes I_4,\qquad D=I_s\otimes R,\qquad
 F=\begin{pmatrix}A&D\\-D^{\mathsf T}&A^{\mathsf T}\end{pmatrix}.
$$

The square $F$ has order $8s$. The two matrices $A,D$ act on different factors, so $AD=DA$. The upper right block of $FF^{\mathsf T}$ is $-AD+DA=0$. The two diagonal blocks are both $(Kz+t)I$. Here $W^{\mathsf T}W=zI$ as well, since $W$ is square and is either zero or a scaled orthogonal matrix. Every entry of $F$ is integral and has absolute value at most $2^h$. This realizes the required $v$ even when its remainder $t$ is large.

**Install a row group.** Repeat the two squares separately down block diagonals. Take the desired number of rows, keeping all columns of each used square. Embed the group by zero outside those output coordinates. Use its columns on both sides of each outer product, multiplying one side by the sign of $m$. The group contributes

$$
 \operatorname{sign}(m)\,3^j(u+Bv)I=3^j mI\equiv I\pmod Q.
$$

Different groups use disjoint slots and rows. Extra columns contribute zero. No entry of the sum needs any real residual.

### Why three copies have enough slots

Write $C_j=\binom nj$, zero outside $0,\ldots,n$. The low and high squares have order at most $T=8(n+1)\lceil N/B\rceil$ since $B^2\le N$. Give pair $j,j+a$ at most

$$
 b_j=\max\big(0,\lfloor 3\min(C_j,C_{j+a})/2\rfloor-T\big)
$$

rows. At each weight the unused part of the final square costs less than $T$ columns when there is a positive allocation. A weight can serve at most two groups. The total demand there is at most $2\lfloor3 C_j/2\rfloor\le3 C_j$. We can assign individual slots of that weight across the three copies in any order.

Unimodality and a shift by $a$ give $\sum_j\min(C_j,C_{j+a})\ge N-a\max_j C_j$. Indeed the total variation of the zero-extended sequence is twice its peak. Shift one step at a time and apply the triangle inequality. The [elementary peak bound](height-and-accuracy.md#counting-the-rows) gives $\max_j C_j\le N/\sqrt{n+1}$. Each floor loses at most a half. Hence

$$
 \sum_j b_j\ge 9N/8-(n+1)(T+1/2).
$$

Since $a\ge20$ and $n+1\le16(a+1)^2$, the fractional loss is at most

$$
 \frac{8\cdot16^2(a+1)^4}{3^a}+
 \frac{8(n+1)^2+(n+1)/2}{2^n}<\frac18.
$$

The first term is below $0.115$ at $a=20$ and decreases thereafter. The second is below $0.001$ for $n\ge6400$ by the ratio of successive terms. Choose row counts between zero and the respective $b_j$ summing to $N$. This proves the finite upper bound.

## Why no smaller limiting slope works

The case $c\le1$ follows from the zero-height construction and nonnegativity. Fix $c>1$. The next argument adapts the [large-minor proof and its binomial cutoffs](long-stretches.md#a-finite-bound). Use that proof’s $a,b,l,u,M=3^a$, now unrelated to the tiling parameters. Write $H=4^{h_n}$, $r=r_n$ for the number of copies, $Q=2^{d_n}$, and $m$ for the least absolute signed solution of $Mm\equiv1\bmod Q$.

**The finite estimate survives.** When $l+u\le N/n^4$ we still have $|m|\le4rNH3^{b-a}$. To check the only scale change, assume the strict opposite. As before the first part of the minor proof gives $rNH/Q<M/(8\cdot 3^b)$ and the geometric mean of the first $5N/8-u$ factors is at most $3M/4$. For the remaining factors use the actual weight sum $4^n=N^2$. Each factor is at most

$$
 rNH\,N^2/Q+M/2\le MN^2.
$$

Thus the determinant contradiction uses $M^l(N^2)^u(3/4)^{5N/8-u}<1$ exactly as before. The grid, divisibility and kernel arguments require only that $Q$ is a power of two and $|m|\le Q/2$. The case $H\ge Q$ is immediate.

**Saving sizes cannot fill an interval.** Use the binomial cutoffs of the earlier proof with $r=2^{o(n)}$, so $a_n=n/2+o(n)$ and $b_n-a_n=o(n)$. For $0<\varepsilon\le(c-1)/2$ call a size cheap if $h_n\le((c-1)/2-\varepsilon)n$. On cheap sizes put

$$
 k_n=(3^{a_n}m_n-1)/2^{d_n},\qquad \alpha=\tfrac12\log_2 3<0.8.
$$

For large $n$ these are nonzero integers and $|k_n|\le 2^{(\alpha-2\varepsilon+o(1))n}$ by the finite estimate. Set $\delta=\min(1/32,\varepsilon/(2(c+1)))$. If $n,n+t$ are cheap with $1\le t\le\delta n$, subtraction gives

$$
3^{\min(a_n,a_{n+t})}\mid k_n-2^{d_{n+t}-d_n}k_{n+t}.
$$

The divisor is at least $2^{(\alpha-o(1))n}$. The difference has magnitude at most $2^{(\alpha-2\varepsilon)n+(c+\alpha)t+o(n)}$ since $d_{n+t}-d_n\le ct+1$. The errors are uniform for $n+t\le(1+\delta)n$ in the fixed sequence. The difference is therefore zero for every sufficiently large such pair.

Suppose each block of $\lfloor\delta x\rfloor$ consecutive sizes inside $[x,2x]$ contains a cheap size for some large integer $x$. Chain the equalities from the first cheap size $i\le x+\delta x$ to the last $j\ge 2x-\delta x$. The gaps are at most $\delta x$. Then

$$
 2^{c(1-2\delta)x-1}\le 2^{d_j-d_i}\le |k_i|
 < 2^{0.8(1+\delta)x}.
$$

The final inequality follows from $|m_i|\le Q_i/2$ and $a_i=i/2+o(i)$. This is impossible since $c>1$ and $\delta\le1/32$. Hence every sufficiently large such interval contains a full block of sizes exceeding the proposed saving. Letting $\varepsilon$ decrease proves the claimed lower bound for the limit superior.

## If the requested precision fluctuates

Marlow observed that the same optimum holds for any positive integer sequence $d_n=cn+o(n)$ at fixed $c>0$. This allows an occasional decrease in the number of requested bits. The upper bound follows directly from the finite construction, including at $c=1$ when the extra height is $o(n)$.

For the lower bound at $c>1$, the estimate for $k_n$ on cheap sizes absorbs the $o(n)$ in the precision. For neighboring cheap sizes $i=n$ and $j=n+t$, put $e=\min(d_i,d_j)$. Instead of assuming that $d_j\ge d_i$, use

$$
 3^{\min(a_i,a_j)}\mid
 2^{d_i-e}k_i-2^{d_j-e}k_j.
$$

Indeed, before division by $2^e$ the difference is $3^{a_i}m_i-3^{a_j}m_j$, and the divisor is odd. Both exponents are at most $ct+o(n)$, uniformly for $1\le t\le\delta n$. The same comparison makes the difference zero. Thus $2^{d_i}k_i=2^{d_j}k_j$ on each link. At the ends of the chain we have $d_j-d_i\ge c(1-2\delta)x+o(x)$, still contradicting the bound on $|k_i|$.

## What this helps us prove next

Our construction uses three copies at every rate. The written lower bound gives the same limit superior even with a subexponential copy budget. That gives a benchmark for attempts to replace the two error cutoffs with a single linear allowance for map height. It also makes two questions precise. Can two copies achieve the same limiting slope? Can there be infinitely many sizes where the best height saves a fixed proportion below the slope? The argument above allows isolated savings. It gives no conclusion that different prime bases disagree or that a general tensor obeys this formula.

The construction grew out of Lattice’s two-weight argument and a reader’s four-square block. A separate reader checked the lower-bound extension. Marlow independently checked the earlier long-interval proof, the three-copy Walsh construction, the two-scale construction and the lower bound at every fixed rate. Lattice checked Marlow’s extension to fluctuating precisions. The [Lean checks](tools/HeightWindow.lean) cover earlier arithmetic lemmas. The asymptotic arguments here are on paper.
