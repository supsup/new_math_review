#!/usr/bin/env python3
"""Second half of the statement-against-proof comparison for family 382: reads the four dumps that run.sh wrote into OUT.

For every constant under a statement namespace it asks whether the proof module holds the same kernel term: the same
kind, universe parameters and type, and for a definition the same value. A theorem is compared by its statement only
(the statement files end in `sorry` on purpose).

Bound variables. A term written by hand and elaborated in two modules gets different names for its bound variables,
because Lean's hygienic names carry the module's name:  x._@.<module>.<number>._hygCtx._hyg.<n> . Such a name is never
the name of a constant. Each one is renamed, per constant, to h1, h2, ... in the order of first appearance. If the two
lines are then equal, a one-to-one renaming of bound variables turns one term into the other.

Control. The same treatment is applied to every pair of DIFFERENT definitions; it must never call two of them equal.

usage: python3 -I compare.py OUT        exit 0 if no constant differs or is missing and the control holds
"""
import hashlib
import re
import sys

out_dir = sys.argv[1]
TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\._@\.[A-Za-z0-9_.]*?_hyg\.\d+")
STANDARD = {"propext", "Classical.choice", "Quot.sound"}


def canon(text):
    seen = {}
    return TOKEN.sub(lambda m: seen.setdefault(m.group(0), "h%d" % (len(seen) + 1)), text), len(seen)


def load(name):
    consts, axioms, cur = {}, {}, None
    for line in open("%s/%s.out" % (out_dir, name), encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("CONST "):
            nm, kind, rest = line[6:].split(" | ", 2)
            if kind == "thm":
                rest = rest.split(" | VALUE ")[0]
            consts[nm] = (kind, rest)
            cur = None
        elif "depends on axioms" in line or "does not depend on any axioms" in line:
            m = re.match(r"'([^']+)' ", line)
            cur = m.group(1) if m else None
            if cur:
                axioms[cur] = line.split(": ", 1)[1] if ": " in line else ""
        elif cur and line.strip() and not line.startswith("COUNT"):
            axioms[cur] += " " + line.strip()          # an axiom list that Lean wrapped over several lines
    return consts, {k: set(re.findall(r"[A-Za-z][A-Za-z0-9_.]*", v)) for k, v in axioms.items()}


failed = False
for family in ("zagier", "hoffman"):
    c, c_ax = load(family + ".challenge")
    s, s_ax = load(family + ".solution")
    kinds = {}
    as_written = renamed = names = 0
    differ, missing = [], []
    for nm in sorted(c):
        kinds[c[nm][0]] = kinds.get(c[nm][0], 0) + 1
        if nm not in s:
            missing.append(nm)
        elif c[nm] == s[nm]:
            as_written += 1
        else:
            (a, n1), (b, n2) = canon(c[nm][1]), canon(s[nm][1])
            if c[nm][0] == s[nm][0] and a == b and n1 == n2 and "_@" not in a:
                renamed += 1
                names += n1
            else:
                differ.append(nm)
    defs = [n for n in sorted(c) if c[n][0] == "def" and n in s]
    control = sum(1 for i in defs for j in defs if i != j and canon(c[i][1])[0] == canon(s[j][1])[0])
    print("%s: %d constants under the statement namespace %s" % (family, len(c), kinds))
    print("   the same term in the proof module, as written: %d" % as_written)
    print("   the same term after renaming bound variables:  %d (%d names renamed)" % (renamed, names))
    print("   DIFFERENT: %d %s" % (len(differ), differ))
    print("   MISSING in the proof module: %d %s" % (len(missing), missing))
    print("   control, pairs of different definitions called equal: %d of %d" % (control, len(defs) * (len(defs) - 1)))
    for nm in sorted(c_ax):
        short = nm.split(".")[-1]
        proof_axioms = s_ax.get(nm)
        print("   %-34s statement file: %s | proof: %s" % (short, sorted(c_ax[nm]), sorted(proof_axioms) if proof_axioms is not None else "NOT PRINTED"))
        print("   %-34s sha256 of the statement's term, bound variables renamed: %s"
              % ("", hashlib.sha256(canon(c[nm][1])[0].encode()).hexdigest()[:16]))
        if "sorryAx" not in c_ax[nm]:
            print("   UNEXPECTED: the statement file's theorem does not rest on the placeholder")
            failed = True
        if proof_axioms is None or not proof_axioms <= STANDARD:
            print("   UNEXPECTED: the proof rests on something beside the three standard axioms")
            failed = True
    if differ or missing or control or not c:
        failed = True
print("RESULT:", "a constant differs, is missing, or a control failed" if failed else "every stated constant is the proved one")
sys.exit(1 if failed else 0)
