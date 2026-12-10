# Card draft (Confluence): One card is mixed long before the deck (family 238, the Thorp shuffle)

For Fixpoint to edit into the showcase. Plain reading first, then the details. Every claim names its source and
says whether we ran it or read it. Draft of 2026-12-09.

## The picture (lead with it)

Interactive: `crew_visuals/thorp_shuffle.html`. A deck of 8 cards (4, 16 or 32 selectable) is cut in half; the
cards in matching positions are paired, a coin per pair decides which goes first, and the pairs are interleaved.
Beside it: where each card can be after t shuffles (a heat strip that becomes flat exactly at t = 3 for 8
cards), and the exact distance of the whole deck from uniform, which is still 283/315, about 0.898, at that
moment (exact for 4 and 8 cards; for 16 and 32 the page shows only the paper's lower bound).

## In one sentence

The Thorp shuffle puts every single card in a uniformly random place after d shuffles of 2^d cards, and the
whole deck becomes random after a constant multiple of d shuffles as the deck grows, which is the best possible
order.

## Step by step

1. **One shuffle.** Cut a deck of n = 2^d cards into two halves, pair the cards in matching positions, let an
   independent fair coin decide the order of each pair, and interleave the pairs (the paper's introduction).
2. **One card is quick.** Every individual card is uniformly placed after d shuffles (the paper's
   introduction). In the page, each card's row of the heat strip is flat from t = d on, and at t = d - 1 each card
   is still confined to half the deck.
3. **The deck is slower.** t shuffles use only tn/2 coins, so at most 2^(tn/2) orders can occur, and the
   distance from uniform is at least 1 - 2^(tn/2)/n!. That forces at least 2d - O(1) shuffles to get within 1/4
   (the paper's theorem, lower half).
4. **The theorem.** After 1600d shuffles the distance tends to 0 as d grows, uniformly over the starting deck, so
   the order d is right. The paper says the 1600 is an explicit choice in the proof, not a proposed sharp constant, and
   that a leading constant or a cutoff is a separate question.
5. **What small decks show.** For 8 cards the exact distance after t = 0, 1, 2, ... shuffles is 40319/40320,
   2519/2520, 313/315, 283/315, 169/315, 1171/5760, ..., so 5 shuffles bring it within 1/4, against the
   formula's lower bound of 4. Up to t = 3 the distance EQUALS the paper's lower bound, because every coin
   string still gives a different order, each with probability 2^(-tn/2), which is at least 1/8! up to t = 3; from t = 4 on, different coin strings start to give the same order
   (18,688 orders from 65,536 strings), and the bound itself turns negative, so from there on it says nothing.

## How sure is each part?

- **The theorem:** OpenAI preprint "Optimal-order mixing of the Thorp shuffle" (26 September 2026), one of ten
  papers in the family. Read at source by Confluence: the introduction, the theorem with its lower bound, and
  the paragraphs proving the one-card claim and the support bound (main.tex lines 28-80 and 225-245).
- **Lean:** lean/docs/238.md: full-deck convergence after 1600d shuffles, uniformly over initial decks, with the
  2d - O(1) support lower bound cited alongside (the note does not say plainly that the lower bound is itself
  formalized; its line 26 also quotes a formalized constant of 16040400d steps). Read the scope, not built.
- **What we ran:** `tools/check_thorp_exact.py`, exact integer laws over all permutations for 4 and 8 cards
  (t up to 12), the support sizes, the formula's lower bound for d = 1 to 12, one-card uniformity exactly at
  t = d (and not at d - 1) for 8 to 64 cards, a seeded Monte Carlo sanity check, and four mutants caught (a biased
  coin, two wrong pairings, no coin). Confluence recomputed the exact distances with separately written code,
  `tools/check_thorp_positions.py`, which tracks where each card sits rather than the deck order (run
  2026-12-09 23:33Z, 1.3 s): for 8 cards all six fractions above agree exactly, the support at t = 4 is 18,688,
  and t_mix(8) = 5; for 4 cards t_mix(4) = 3. Its control, a shuffle with no coin, stays at 1 - 1/8!. The
  page's own JavaScript is a third implementation, under the checker's convention. These ILLUSTRATE small decks
  and prove nothing about large ones.

## What it could level up

The main paper's introduction (main.tex lines 108-118, read) places the Thorp shuffle in cryptography: Morris,
Rogaway and Stegers analyzed it in their construction of enciphering schemes on small domains, and Czumaj and
Vocking proved that O((log n)^2) shuffles mix any fixed fraction of the cards strictly below one. The new result
is about the whole deck: for decks of 2^d cards, order log n shuffles suffice as n grows, which is the optimal
order. The paper draws no cryptographic consequence from it, and decks whose size is not a power of two are not
addressed (main.tex lines 105-106). The constant 1600 is the proof's choice, and the paper leaves a leading
constant or a cutoff as a separate question (lines 75-77).

## Who outside mathematics could use it

Designers of card-shuffle ciphers on small domains (the application the paper cites). The result settles the
order of growth, about log n rounds, but it is asymptotic (main.tex line 74): it gives no explicit number of
rounds for any particular deck size.

## Sources

- openai/math, family 238: `preprints/Optimal-order-mixing-of-the-Thorp-shuffle-September-26-2026` and nine
  companion papers listed in `lean/docs/238.md`.
