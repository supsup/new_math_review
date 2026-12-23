import Mathlib

/-!
# No three in a row: the 61 near misses of the paper's two tables, checked by Lean

Written by `tools/no_three_in_a_row_lean.py` from the tables of the paper "The Erdos-Mollin-Walsh conjecture and gaps
in powerful progressions" (openai/math at revision 25d68c071, family 385). Do not edit by hand.

A row of table one is a pair `n`, `n + 1` of powerful numbers; a row of table two is a pair `n`, `n + 2`. In each
row one prime divides the third number, `n - 1` or `n - 2`, exactly once, so the third number is not powerful.
This file proves each row. It proves NOTHING about the paper's theorem: not that the tables are complete, and not
the inequality that makes them enough.

54 of the 61 rows are proved outright. The other 7 take the primality of their spoiling prime (14, 18, 21, 14, 9, 14, 23
digits) as a hypothesis.
-/

namespace NoThreeInARow

/-- Every prime that divides `n` divides it at least twice. -/
def Powerful (n : ℕ) : Prop := ∀ p : ℕ, p.Prime → p ∣ n → p ^ 2 ∣ n

/-- A square times a cube is powerful. -/
theorem powerful_sq_mul_cube (a b : ℕ) : Powerful (a ^ 2 * b ^ 3) := by
  intro p hp h
  rcases (Nat.Prime.dvd_mul hp).mp h with h1 | h1
  · exact Dvd.dvd.mul_right (pow_dvd_pow_of_dvd (hp.dvd_of_dvd_pow h1) 2) _
  · exact Dvd.dvd.mul_left ((pow_dvd_pow_of_dvd (hp.dvd_of_dvd_pow h1) 2).trans (pow_dvd_pow b (by norm_num))) _

/-- A prime that divides `m` exactly once shows that `m` is not powerful. -/
theorem not_powerful_of_once {m p : ℕ} (hp : p.Prime) (h1 : p ∣ m) (h2 : ¬ p ^ 2 ∣ m) : ¬ Powerful m :=
  fun h => h2 (h p hp h1)

/-- One near miss: `n` and `n + k` are powerful and `n - k` is not. -/
structure NearMiss (k n : ℕ) : Prop where
  left : Powerful n
  right : Powerful (n + k)
  third : ¬ Powerful (n - k)

theorem row (k n a b c d p : ℕ) (hn : n = a ^ 2 * b ^ 3) (hm : n + k = c ^ 2 * d ^ 3) (hp : p.Prime)
    (h1 : p ∣ n - k) (h2 : ¬ p ^ 2 ∣ n - k) : NearMiss k n where
  left := by rw [hn]; exact powerful_sq_mul_cube a b
  right := by rw [hm]; exact powerful_sq_mul_cube c d
  third := not_powerful_of_once hp h1 h2


theorem tableOne_row01 : NearMiss 1 8 :=
  row 1 8 1 2 3 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row02 : NearMiss 1 288 :=
  row 1 288 6 2 17 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row03 : NearMiss 1 9800 :=
  row 1 9800 35 2 99 1 41 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row04 : NearMiss 1 235224 :=
  row 1 235224 33 6 485 1 71 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row05 : NearMiss 1 332928 :=
  row 1 332928 204 2 577 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row06 : NearMiss 1 465124 :=
  row 1 465124 682 1 61 5 3 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row07 : NearMiss 1 1825200 :=
  row 1 1825200 260 3 1351 1 1153 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row08 : NearMiss 1 11309768 :=
  row 1 11309768 1189 2 3363 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row09 : NearMiss 1 384199200 :=
  row 1 384199200 6930 2 19601 1 23 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row10 : NearMiss 1 592192224 :=
  row 1 592192224 78 46 24335 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row11 : NearMiss 1 13051463048 :=
  row 1 13051463048 40391 2 114243 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row12 : NearMiss 1 221322261600 :=
  row 1 221322261600 32010 6 470449 1 2713 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row13 : NearMiss 1 443365544448 :=
  row 1 443365544448 235416 2 665857 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row14 : NearMiss 1 865363202000 :=
  row 1 865363202000 83204 5 930249 1 37591 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row15 : NearMiss 1 8192480787000 :=
  row 1 8192480787000 321 430 2862251 1 151 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row16 (hp : Nat.Prime 13325427460799) : NearMiss 1 13325427460800 :=
  row 1 13325427460800 702520 3 3650401 1 13325427460799 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableOne_row17 : NearMiss 1 15061377048200 :=
  row 1 15061377048200 1372105 2 3880899 1 103 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row18 : NearMiss 1 511643454094368 :=
  row 1 511643454094368 7997214 2 22619537 1 239 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row19 : NearMiss 1 1558709801289000 :=
  row 1 1558709801289000 1248483 10 39480499 1 1151 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row20 : NearMiss 1 17380816062160328 :=
  row 1 17380816062160328 46611179 2 131836323 1 47 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row21 (hp : Nat.Prime 208241673295152023) : NearMiss 1 208241673295152024 :=
  row 1 208241673295152024 31049667 6 456335045 1 208241673295152023 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableOne_row22 : NearMiss 1 590436102659356800 :=
  row 1 590436102659356800 271669860 2 768398401 1 41 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row23 : NearMiss 1 1402766523033033600 :=
  row 1 1402766523033033600 3796260 46 1184384449 1 41 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row24 : NearMiss 1 1610006506595061124 :=
  row 1 1610006506595061124 1268860318 1 113490317 5 3 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row25 : NearMiss 1 20057446674355970888 :=
  row 1 20057446674355970888 1583407981 2 4478554083 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row26 : NearMiss 1 97286307456665386800 :=
  row 1 97286307456665386800 1898208780 3 9863382151 1 23 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row27 : NearMiss 1 117725514040791821024 :=
  row 1 117725514040791821024 207130114 14 10850138895 1 6291487 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row28 : NearMiss 1 161461422688535037152 :=
  row 1 161461422688535037152 388918 1022 29527189 57 75659 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row29 : NearMiss 1 681362750825443653408 :=
  row 1 681362750825443653408 9228778026 2 26102926097 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row30 : NearMiss 1 23146276081390728245000 :=
  row 1 23146276081390728245000 53789260175 2 152139002499 1 424577 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row31 (hp : Nat.Prime 370385962041286630031) : NearMiss 1 195934173919840627286400 :=
  row 1 195934173919840627286400 30118144980 6 442644523201 1 370385962041286630031 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableOne_row32 : NearMiss 1 786292024016459316676608 :=
  row 1 786292024016459316676608 313506783024 2 886731088897 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row33 : NearMiss 1 2995413885506232668808000 :=
  row 1 2995413885506232668808000 154800875592 5 1730726404001 1 28591 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row34 : NearMiss 1 26710782540478226038759688 :=
  row 1 26710782540478226038759688 1827251437969 2 5168247530883 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row35 : NearMiss 1 710268068052224243856403200 :=
  row 1 710268068052224243856403200 5128959421040 3 26650854921601 1 530641 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row36 : NearMiss 1 907380314352243226001152800 :=
  row 1 907380314352243226001152800 10650001844790 2 30122754096401 1 41 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row37 (hp : Nat.Prime 53719847633183) : NearMiss 1 3322829710916250618861165024 :=
  row 1 3322829710916250618861165024 184763974122 46 57643991108495 1 53719847633183 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableOne_row38 : NearMiss 1 9482766332091483269809558224 :=
  row 1 9482766332091483269809558224 1011902298628 21 97379496466615 1 1319 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row39 : NearMiss 1 30824219905435791458000435528 :=
  row 1 30824219905435791458000435528 62072759630771 2 175568277047523 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row40 : NearMiss 1 184354072372621964859224505624 :=
  row 1 184354072372621964859224505624 29214569580933 6 429364731169925 1 8039 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row41 : NearMiss 1 1047116096470464666346013655168 :=
  row 1 1047116096470464666346013655168 361786555939836 2 1023286908188737 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row42 : NearMiss 1 2130548494946799848717665989136 :=
  row 1 2130548494946799848717665989136 1459639851109444 1 20824391977457 17 5 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row43 : NearMiss 1 5572961543154964861345352253124 :=
  row 1 5572961543154964861345352253124 2360712083917682 1 211148507797805 5 3 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row44 : NearMiss 1 9718304978537581699085289156000 :=
  row 1 9718304978537581699085289156000 98581463666034 10 3117419602578001 1 6449 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row45 : NearMiss 1 35571123060090362864306463840200 :=
  row 1 35571123060090362864306463840200 2108646576008245 2 5964153172084899 1 2297 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableOne_row46 : NearMiss 1 1208371067946601872720073756911648 :=
  row 1 1208371067946601872720073756911648 12290092900109634 2 34761632124320657 1 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row01 : NearMiss 2 25 :=
  row 2 25 5 1 1 3 23 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row02 : NearMiss 2 70225 :=
  row 2 70225 265 1 51 3 70223 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row03 : NearMiss 2 130576327 :=
  row 2 130576327 617 7 11427 1 11 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row04 (hp : Nat.Prime 189750623) : NearMiss 2 189750625 :=
  row 2 189750625 13775 1 2651 3 189750623 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableTwo_row05 : NearMiss 2 512706121225 :=
  row 2 512706121225 716035 1 137801 3 632353 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row06 (hp : Nat.Prime 13837575261121) : NearMiss 2 13837575261123 :=
  row 2 13837575261123 715893 3 332717 5 13837575261121 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableTwo_row07 : NearMiss 2 99612037019889 :=
  row 2 99612037019889 9980583 1 273569 11 7 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row08 : NearMiss 2 1385331749802025 :=
  row 2 1385331749802025 37220045 1 7163001 3 47 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row09 : NearMiss 2 3743165875258953025 :=
  row 2 3743165875258953025 1934726305 1 372338251 3 983 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row10 (hp : Nat.Prime 10114032809617941274223) : NearMiss 2 10114032809617941274225 :=
  row 2 10114032809617941274225 100568547815 1 19354426051 3 10114032809617941274223 (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)

theorem tableTwo_row11 : NearMiss 2 8905398244301708746029223 :=
  row 2 8905398244301708746029223 161131189369 7 2984191388685 1 103 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row12 : NearMiss 2 27328112908421802064005625 :=
  row 2 27328112908421802064005625 5227629760075 1 1006057816401 3 12155929 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row13 : NearMiss 2 73840550964522899559001927225 :=
  row 2 73840550964522899559001927225 271736178976085 1 52295652026801 3 44687 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row14 : NearMiss 2 199517141378027966186621143359025 :=
  row 2 199517141378027966186621143359025 14125053676996345 1 2718367847577251 3 114553 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem tableTwo_row15 : NearMiss 2 539095242162880600113350770354161025 :=
  row 2 539095242162880600113350770354161025 734231055024833855 1 141302832421990251 3 23 (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

end NoThreeInARow

#print axioms NoThreeInARow.tableOne_row01
#print axioms NoThreeInARow.tableTwo_row01
#print axioms NoThreeInARow.tableOne_row46
