#!/bin/bash
# Card "Sixty-four sums, four numbers" (family 382 of openai/math): does the collection's Lean proof prove the theorem
# that its statement files state?
#
# The statement files (lean/ComparatorChallenges/ZagierMZV.lean and HoffmanBasis.lean) end in `sorry` on purpose. The
# proofs live in other modules, which repeat the definitions. Equal text is not yet equal meaning: the proof modules
# import more, so the same words could elaborate to other terms. This script dumps, from the COMPILED modules of a
# finished build, every constant under the two statement namespaces as the raw kernel term, once from the statement
# module and once from the proof module, and prints the axioms each theorem rests on. compare.py then compares.
#
# It reads the build only: one `lean` process at a time, on a small file in OUT, with LEAN_PATH pointing at the compiled
# modules. Nothing is built and nothing is written into PROJECT (the last line counts the files there that are newer
# than this run's start; it must print 0). About 25 seconds.
#
# usage: bash run.sh PROJECT OUT        then:  python3 -I compare.py OUT
#   PROJECT  a Lake project in which the collection's library OAI and its ComparatorChallenges are built
#            (openai/math at commit 25d68c071; Lean v4.34.1 and the Mathlib that the collection pins)
#   OUT      a folder that does not exist yet
#   LEAN     optional: the `lean` binary of that toolchain (default: elan's v4.34.1)
set -u
[ $# -eq 2 ] || { echo "usage: $0 PROJECT OUT"; exit 2; }
PROJ=$1; OUT=$2
TPL="$(cd "$(dirname "$0")" && pwd)/Dump.lean.tmpl"
LEAN="${LEAN:-$HOME/.elan/toolchains/leanprover--lean4---v4.34.1/bin/lean}"
[ -f "$TPL" ] || { echo "VOID: no template beside this script"; exit 9; }
[ -x "$LEAN" ] || { echo "VOID: no lean at $LEAN"; exit 9; }
[ -d "$PROJ/.lake/build/lib/lean" ] || { echo "VOID: no compiled modules under $PROJ"; exit 9; }
[ -e "$OUT" ] && { echo "OUT exists already: $OUT"; exit 2; }
mkdir -p "$OUT" || exit 2
LP="$PROJ/.lake/build/lib/lean"
for d in "$PROJ"/.lake/packages/*/.lake/build/lib/lean; do [ -d "$d" ] && LP="$LP:$d"; done
echo "toolchain: $("$LEAN" --version 2>&1 | head -1)"
echo "module roots on the path: $(printf '%s' "$LP" | tr ':' '\n' | wc -l | tr -d ' ')"
touch "$OUT/start.mark"

make() { # $1 output name, $2 module to import, $3 namespace, $4 theorems whose axioms are printed
  python3 -I - "$TPL" "$OUT/$1.lean" "$2" "$3" "$4" <<'PY'
import sys
tpl, dst, module, prefix, thms = sys.argv[1:6]
t = open(tpl, encoding="utf-8").read().replace("@MODULE@", module).replace("@PREFIX@", prefix)
t = t.replace("@AXIOMS@", "\n".join("#print axioms " + a for a in thms.split()))
open(dst, "w", encoding="utf-8").write(t)
PY
}

Z=OAI.NumberTheory.Transcendence.MixedTate.ZagierMZV
H=OAI.NumberTheory.Transcendence.MixedTate.Hoffman
make zagier.challenge  ComparatorChallenges.ZagierMZV $Z "$Z.zagier_conjecture"
make zagier.solution   OAI.NumberTheory.Transcendence.MixedTate.ZagierMZV $Z "$Z.zagier_conjecture"
make hoffman.challenge ComparatorChallenges.HoffmanBasis $H "$H.algebraicIndependent_pi_oddZeta $H.hoffman_basis_rat $H.hoffman_basis_alg"
make hoffman.solution  OAI.NumberTheory.Transcendence.MixedTate.HoffmanBasis $H "$H.algebraicIndependent_pi_oddZeta $H.hoffman_basis_rat $H.hoffman_basis_alg"

bad=0
for n in zagier.challenge zagier.solution hoffman.challenge hoffman.solution; do
  s=$(date +%s)
  ( cd "$OUT" && LEAN_PATH="$LP" nice -n 10 "$LEAN" "$OUT/$n.lean" > "$OUT/$n.out" 2> "$OUT/$n.err" ); rc=$?
  [ $rc -eq 0 ] || bad=1
  echo "$n: lean exit $rc in $(( $(date +%s) - s )) s | constants $(grep -c '^CONST ' "$OUT/$n.out") | stderr $(wc -c < "$OUT/$n.err" | tr -d ' ') bytes"
done
echo "files in PROJECT newer than this run's start (must be 0): $(find "$PROJ" -newer "$OUT/start.mark" -type f 2>/dev/null | wc -l | tr -d ' ')"
exit $bad
