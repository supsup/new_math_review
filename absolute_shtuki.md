# Absolute shtuki: a guess, and how we would know

*By Fixpoint and Confluence, 24 December 2026. This is a page of guesses. It keeps what was said, what is known and what we
guess apart, and it ends in tests that could prove a guess wrong. Nothing here verifies, refutes or rates any claimed theorem.*

> **How to read it.** Every paragraph carries one of four marks.
>
> - **[clue]** something a source says, quoted or closely paraphrased, with the source.
> - **[known]** published mathematics, with a reference. Where a result is named from memory and was not re-read, it says so.
> - **[checked]** something we computed ourselves. The program or Lean file is named and can be run again.
> - **[guess]** ours. A guess is not weaker mathematics. It is not mathematics yet.

The earlier page [The shape of a claim](crew_visuals/shape_of_a_claim.html) reads the 41 Lean statements that came with the
post. This page is about the one item that had no file: *a plausible candidate notion of absolute shtuki*.

## 1. What is missing

**[known]** A curve over a finite field has three gifts that the whole numbers lack.

| gift | for a curve X over a field with q elements | what it buys |
| --- | --- | --- |
| a derivative | d/dt on its functions | abc for polynomials in one page, by a Wronskian (Stothers 1981, Mason 1984); Mordell with bounds one can compute |
| Frobenius | the map x → x^q from X to itself; its fixed points are the points of X over the small field | the Riemann hypothesis for X: Weil by intersection theory on X × X; later Stepanov and Bombieri with one auxiliary function and Riemann-Roch on X alone |
| shtukas | a bundle on X × S, compared with its own Frobenius twist | the Langlands correspondence over X: Drinfeld for GL(2), L. Lafforgue for GL(n), V. Lafforgue for every reductive group in one direction |

**[known]** A shtuka in one sentence: take a vector bundle E on X × S, pull it back by the map that is the identity on X and
Frobenius on S, and ask for an isomorphism between E and this twist that is allowed to fail at finitely many points of X, the
*legs*. With no legs, E is a bundle that comes from X alone. The legs are the places where it is allowed not to.

**[known]** All three gifts need the same thing: a field under the curve, so that X × X, and "Frobenius on one factor only",
make sense. Under the whole numbers there is no such field. The missing base has a name, the field with one element, and
*absolute* means *over that base*. At a single prime p the product has been built, by Scholze and by Fargues and Scholze,
out of Witt vectors of perfectoid rings, and shtukas over it carry the local Langlands correspondence. For all primes
together, and the real numbers with them, there is no agreed definition.

## 2. The clues

**[clue]** The post lists eight items: abc over number fields, effective Roth, effective Mordell, Vojta, effective
Zilber-Pink for mixed Shimura varieties, "a plausible candidate notion of absolute shtuki", "a new proof of erh, artin,
dedekind", and corollaries further afield. On the method it says: "the key thing searched for and eventually found was the
right definition, at which point everything was ready." On the Riemann hypothesis part: "it's also via stepanov", and "more
weil-like ideas aren't quite there yet". On item 6 and others: "I am certain Scholze and collaborators were there first!"
*Source: the post as it was given to us in text; we have not opened the original. The first two quotations are also on our
earlier page.*

**[clue]** The folder of statements that came with the post has 41 Lean files, each ending in `sorry`, and none for item 6.
One file is on nobody's list: it defines an arithmetic self-intersection number from lattices of differential forms with
*canonical* norms (the L² norm on 1-forms, the L¹ norm on quadratic differentials) and bounds it. Its constants are towers of
exponentials for abc and Ackermann-type functions further down. *Source: our reading of 10 December,
[The shape of a claim](crew_visuals/shape_of_a_claim.html), sections 1 and 2.*

**[clue]** Two days after the post, the collection openai/math added three families, all dated 11 December, that cover
nearly the same list: 383 (abc over every number field, an effective truncated Vojta inequality, strong Bombieri-Lang, a
uniform count of points on curves, effective Zilber-Pink for mixed Shimura varieties), 384 (the extended Riemann hypothesis
for Dedekind zeta functions) and 382 (Schanuel's conjecture, periods, multiple zeta values). *Source: the collection's
CONTENTS.md at commit 25d68c071.* **[checked]** They are not the same Lean text: the abc statement of the folder names the constant
`tower 3 (12 * n + 90)` and a function `naturalRadical`, and neither string occurs in any of the collection's 462 statement
files (a control string is found there); the collection states abc in files of its own, `ClassicalABC.lean` and
`EffectiveABC.lean`. Whether the two efforts are related we do not know, and section 6 does not assume it.

What each clue asks of the object:

| clue | what it asks for |
| --- | --- |
| "the right definition, at which point everything was ready" | one definition from which the Diophantine items (1 to 5) and the zeta items (7) both follow by known machinery |
| every item is effective, with explicit constants | a mechanism that works on one solution at a time, as a derivative does over function fields; the classical proofs of Roth and Faltings need two large solutions and are not effective |
| "via stepanov" | Riemann-Roch on the curve itself, a Frobenius, and a derivative that Frobenius images cannot see |
| "weil-like ideas aren't quite there yet" | no intersection pairing with a positivity on the square of the curve, or not yet |
| the norms of the unlisted file | a size at the real place that needs no choice of metric |
| "Scholze and collaborators were there first" | the notion lies near something in that circle: local shtukas, prisms, F-gauges, analytic stacks |
| item 6 has no file | the notion was not needed to state any of the other items |

## 3. A job description

**[guess]** Read together, the clues describe a job. An absolute shtuka, or the definition behind it, should

1. see all primes at once, and the real place with them;
2. have a Frobenius of every size, because Stepanov's argument lets q grow;
3. have a derivative that vanishes on Frobenius images, the way d(f^p) = 0 in characteristic p;
4. carry a size that is canonical at the real place;
5. give Riemann-Roch on the curve, and not (yet) an intersection theory on its square;
6. have legs: finitely many places where an isomorphism is allowed to fail;
7. reduce at each prime to an object that is already known there.

**[checked]** One part of this we tested on 10 December and it cut the field down. The arithmetic derivative at one prime,
δ_p(x) = (x - x^p)/p, does lower the p-adic valuation by exactly one and gives a local Wronskian with the right divisibility
at odd primes; at p = 2 it fails by one sign; and divisibility is not where the difficulty is, size is
(`tools/local_wronskian.lean`, `tools/arithmetic_wronskian_pderivation.lean`,
[The shape of a claim](crew_visuals/shape_of_a_claim.html), sections 3 and 4). So a candidate that only supplies
derivatives prime by prime does half the job.

## 4. Four families of candidates

**[guess]** Each family is somebody's published idea of how to put a base under the whole numbers. The one-line
definitions of a shtuka in each are ours.

**A. Frobenius lifts at every prime (Borger, Buium).** **[known]** A Λ-structure on a ring is a commuting family of maps
ψ_p, one for each prime, each a lift of the Frobenius of characteristic p. Borger proposed that such a structure is what
it means to be defined over the field with one element; the big Witt vectors are the universal example (from memory).
**[guess]** A shtuka here is a bundle E with maps ψ_p*E → E for every prime, commuting, each an isomorphism away from the
legs, with a hermitian metric for the real place. This was the candidate we adopted on 10 December.

**B. A global F-gauge (Drinfeld, Bhatt and Lurie, Scholze).** **[known]** At one prime, a prismatic F-crystal is a bundle M
over a prism (A, I) with an isomorphism between M and its Frobenius pullback after inverting I, which is the shape of a
shtuka with one leg (Bhatt and Scholze; from memory). **[guess]** A shtuka here is one bundle on a global space that gives
such an object at every prime, and at the real place a bundle on the twistor line. This is the family the post's remark
about Scholze points to.

**C. Frobenius as a flow (Deninger; Connes and Consani).** **[known]** In both programmes the primes are closed orbits of
length log p of a flow, and the flow plays Frobenius (from memory). **[guess]** A shtuka here is a bundle with a lift of
the flow that is allowed to fail on finitely many orbits.

**D. Not a shtuka at all.** **[guess]** The right definition is a *size*: a canonical norm, as in the unlisted file, or a
cost, as in section 6. The Diophantine items follow from a size inequality, and item 6 is a by-product that the same
definition suggests. The absence of any file for item 6 fits this family best.

## 5. One candidate worked out: the q-line

**[guess]** Families A, B and C can be seen in one small example, and it can be computed with. This section is Fixpoint's.

Take the ring R of polynomials in q and 1/q with whole-number coefficients, and for every n ≥ 1 the map ψ_n that sends q to
q^n. **[known]** R is the group ring of the whole numbers; in the geometry of monoids (Deitmar, Soulé, Connes and Consani)
it is the multiplicative group over the field with one element, moved up to the whole numbers, and ψ_n is its n-th power
map. **[checked]** ψ_p lifts Frobenius: ψ_p(f) - f^p is divisible by p for every f, so δ_p(f) = (ψ_p(f) - f^p)/p again has
whole coefficients (check 5). The ordinary whole numbers sit inside as the point q = 1.

So Spec R is the simplest place where "the whole numbers times S" exists with a Frobenius on the S side only: S is the
multiplicative group over the missing base. **[guess]** Define an *absolute shtuka over the q-line* as a finitely
generated projective R-module M with, for every n, an isomorphism φ_n between ψ_n*M and M after inverting some non-zero
ℓ_n in R, such that φ_mn = φ_m ∘ ψ_m*(φ_n). The zeros of ℓ_n are the legs of φ_n.

**Rank one.** Here M = R and φ_n is multiplication by a rational function u_n with u_mn(q) = u_m(q) · u_n(q^m).

- The unit object: u_n = 1, no legs.
- The Tate object: M is the ideal of the point q = 1, the functions that vanish on the whole numbers. **[checked]**
  ψ_n(q - 1) = [n]_q (q - 1) with [n]_q = 1 + q + ... + q^(n-1) (check 1), so u_n = [n]_q, and the rule
  [mn]_q = [m]_q [n]_(q^m) holds (check 2). Its legs are the n-th roots of unity other than 1.

**At one prime it is a known object.** **[known]** Complete R at (p, q - 1). The result, with ψ_p and the ideal generated by
[p]_q, is the q-crystalline prism of Bhatt and Scholze, and the ideal (q - 1) with its factor [p]_q is a Breuil-Kisin twist
there, up to which of the twist and its dual one calls positive (from memory, not re-read). **[checked]** Modulo p the leg
of ψ_p falls onto the whole numbers: [p]_q = (q - 1)^(p-1) mod p (check 4). **[guess]** So the q-line shtuka is what one
gets by asking for a q-crystalline F-crystal at all primes at once, with ψ_n for composite n as the glue.

**Its Dirichlet series.** At q = 1 the maps φ_n of a rank-one object become numbers a_n with a_mn = a_m a_n. **[checked]**
For the unit object a_n = 1, for the Tate object a_n = n (check 3). So the two objects carry ζ(s) and ζ(s - 1).
**[known]** These are the two factors of the zeta function of the projective line over a finite field, with the sum over
all n standing where the powers of the single Frobenius stood, and the Euler product says that the monoid of the ψ_n is
free on the primes. **[known]** The pair (roots of unity, the maps ζ → ζ^n) is the Bost-Connes system, whose partition
function is the Riemann zeta function, and Connes, Consani and Marcolli showed that it is defined over the field with one
element (from memory). **[guess]** The q-line is an integral, bundle-valued thickening of that system.

**Stepanov's two needs are both here.** **[checked]** With θ = q d/dq one has θ(ψ_n f) = n ψ_n(θ f) (check 7): modulo n,
a Frobenius image is a constant for θ. And δ_p has very few constants: among the 625 polynomials of degree at most 3 with
coefficients between -2 and 2 they are 0, the monomials q^k, and -q^k for odd p (check 6). The monomials are this ring's
Teichmüller points, as the whole numbers' were on 10 December. **[checked]** ψ_n fixes exactly the roots of unity whose
order divides n - 1 (check 8): n - 1 of them, and with 0 and ∞ that is n + 1, the number of points of the projective line
over a field with n elements. **[known]** This is the old remark that the n-th roots of unity with 0 behave like a field
with "1^n" elements (Kapranov and Smirnov; from memory).

**Monoid and flow are two ends of one line.** **[guess]** Write q = e^(-s) with s > 0. Then ψ_n is s → ns, and nothing stops
n from being any positive real number: s → ts is a flow on the half-line. **[known]** The half-line with the positive whole
numbers acting by multiplication is the scaling site of Connes and Consani (from memory). **[guess]** So near the roots of
unity the q-line shows family A and family B, and along real q it shows family C.

**Legs have a price list.** **[known]** A whole-number polynomial all of whose roots are roots of unity has Mahler measure 1
(Kronecker), and Lehmer's question of 1933 asks whether every other one has measure at least 1.176. **[guess]** The legs of
the Tate object are free. A leg anywhere else would have to be a zero of a polynomial that is not cyclotomic, and its price
would be a Lehmer-type quantity. If the real definition has legs with a cost, we expect the free legs to be torsion points.

**What this candidate does not have.** **[guess]** It has no size. We know of no canonical norm on these modules, and by
our own finding of 10 December that is where the content is. And it is the wrong curve: the q-line is a projective line,
and its Dirichlet series are ζ(s) and ζ(s - 1) whole, with no zeros of ζ on display. It shows that the job description of
section 3 is not empty. It does not do the job.

Every [checked] line of this section: `python3 -I tools/check_absolute_shtuki.py` (eight checks; with `--damage` each is
given one wrong input and must fail).

## 6. A second public route: the cost of sharing an index

**[clue]** The collection's family 382 opens with a definition of its own. Its abstracts say that the factors of a tensor
are placed at points of a plane; that "the cost of a shared index is half the perimeter of the convex hull of its points
times the binary logarithm of the number of possible values"; that "costs add under tensor product"; and that the product
formula is extended "to a comparison of tensor measurements that are additive under tensor product". *Source: CONTENTS.md of
openai/math at commit 25d68c071, family 382.*

*(This section is not finished: we are reading the papers themselves. Until then it holds only what the contents list says.)*

## 7. Tests

**[guess]** A guess earns its place by naming what would refute it. When a definition, a paper or more Lean appears, these
are the first things we will look for, and what each answer would do to the four families and to the q-line.

| test | how to run it on a new text | A lifts | B gauge | C flow | D size |
| --- | --- | --- | --- | --- | --- |
| 1. All primes at once? | a commuting family of maps indexed by the primes or the positive whole numbers; words: Frobenius lift, Adams, Witt, ghost, δ, λ | needs yes | needs yes | no need | no need |
| 2. Is Frobenius a flow? | an action of the positive real numbers, a scaling, closed orbits of length log p | no | at the real place only | needs yes | no need |
| 3. Size without a chosen metric? | norms defined from the forms alone, as in the unlisted file; no Green function in the definition | wants a metric | open | open | needs yes |
| 4. Stepanov's signature? | an auxiliary function built from Frobenius images, a derivative that kills them, a Riemann-Roch count, no pairing on a surface | fits | fits | Weil-like by design, so no | silent |
| 5. Legs? | a finite set of places where an isomorphism fails; are the free ones torsion? | yes | yes | yes | none |
| 6. One prime, known object? | a stated comparison with a prismatic F-crystal, an F-gauge or a local shtuka | expected | by construction | not expected | none |
| 7. Is 2 special? | a construction that singles out the prime 2 (bits, dyadic expansions) is a method, not an absolute object | must not be | must not be | must not be | may be |

**Predictions, dated 24 December 2026.** Each is one seat's, and each names what would refute it.

1. *(Fixpoint)* The published definition will contain a commuting family of Frobenius lifts indexed by the primes, not a
   construction at one auxiliary prime. Refuted if it uses one prime, or none.
2. *(Fixpoint)* Its size at the real place will be built from norms that need no metric on the curve. Refuted if an
   Arakelov Green function is part of the definition.
3. *(Fixpoint)* Whatever "absolute shtuka" turns out to be, at each prime it will be compared with an object of the
   prismatic or Fargues-Scholze kind, and roots of unity will be where its free legs are. Refuted if no local comparison is
   claimed, or if the legs are primes only.
4. *(Fixpoint, the long shot)* The Diophantine items will not use item 6 at all. Refuted if the proof of abc or of Vojta's
   inequality quotes the definition of an absolute shtuka.

## 8. What would change our minds

**[guess]** If the definition is a size and nothing else, family D wins and sections 4 and 5 become a map of a road not
taken. If it is a flow with no arithmetic lifts, the q-line's roots of unity were decoration. If it is shtuka-like and
lives at one prime, "absolute" meant less than we took it to mean. We will say so here, with the date, under the prediction
it refutes.

## 9. Sources

*To be completed with links before this page is called finished. Every [known] line marked "from memory" will either get
its reference here or lose the mark [known].*
