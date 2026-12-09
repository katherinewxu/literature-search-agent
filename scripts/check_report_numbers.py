"""Check the report's numbers against the committed result tables (no API spend).

    python3 scripts/check_report_numbers.py [docs/final/report/main.tex]

A single number proves little: with ~900 KB of tables, almost any 3-digit decimal appears somewhere.
So numbers are checked in groups that must appear together on ONE line of a table in analysis/ or results/
(signs ignored; a source value matches if it rounds to the report's digits; percentages also match as fractions):
  ci     an estimate with its 95% CI, "x [lo, hi]";
  row    every decimal in one row of a report table;
  pair   each other decimal in a sentence, with at least one other decimal of that sentence.
Lone decimals (no partner in the sentence) and anything not found are printed for checking by hand.
A chance rate is printed for each test from random groups of the same shape.
"""
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEC = re.compile(r"(?<![\w.])(\d*\.\d+)(\\%)?")
CI = re.compile(r"(\d*\.\d+)\$?\s*(?:\\pm\s*)?\[\$?[-+−]?(\d*\.\d+)\$?,\s*\$?[-+−]?(\d*\.\d+)")
PCT = re.compile(r"(?<![\w.])(\d+)(?:--(\d+))?\\%")


def source_lines():
    out = []
    for d in ("analysis", "results"):
        for p in sorted((ROOT / d).rglob("*.md")):
            for line in p.read_text(errors="ignore").splitlines():
                vals = set()
                for m in re.finditer(r"\d*\.?\d+(?:e-?\d+)?", line):
                    try:
                        vals.add(abs(float(m.group())))
                    except ValueError:
                        pass
                if len(vals) >= 2:
                    keys = set()
                    for v in vals:
                        for k in range(4):
                            keys.add((k, round(v, k)))
                        if v >= 1:  # percentages written as 48 in a table
                            keys.add(("pct", round(v)))
                        if v <= 1:
                            keys.add(("pct", round(100 * v)))
                    out.append((p.relative_to(ROOT), line, keys))
    return out


def key(tok, pct=False):
    if pct:
        return ("pct", round(float(tok)))
    d = len(tok.split(".")[1]) if "." in tok else 0
    return (d, round(float(tok), d))


def found(src, ks):
    return [s for s in src if all(k in s[2] for k in ks)]


def sentences(tex):
    t = tex[tex.index("\\begin{document}"):tex.index("\\bibliography")]
    t += tex[tex.index("\\appendix"):]
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(label|ref|cite[pt]?|includegraphics(\[[^]]*\])?|texttt|url)\{[^}]*\}", " ", t)
    rows, sents = [], []
    for line in t.splitlines():
        if "&" in line and "\\\\" in line:
            rows.append(line)
    prose = "\n".join(l for l in t.splitlines() if not ("&" in l and "\\\\" in l))
    for s in re.split(r"(?<=[.;:])\s+(?=[A-Z(\\])|\n\s*\n", prose):
        sents.append(" ".join(s.split()))
    return rows, sents


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/final/report/main.tex"
    src = source_lines()
    rows, sents = sentences(path.read_text())
    bad, stats = [], {"ci": [0, 0], "row": [0, 0], "pair": [0, 0], "lone": [0, 0]}

    def test(kind, ks, text):
        stats[kind][0] += 1
        if found(src, ks):
            stats[kind][1] += 1
        else:
            bad.append((kind, text))

    for r in rows:
        toks = [key(m.group(1)) for m in DEC.finditer(r)]
        if len(toks) >= 2:
            test("row", toks, r.strip()[:160])
    for s in sents:
        used = set()
        for m in CI.finditer(s):
            test("ci", [key(x) for x in m.groups()], m.group(0))
            used |= set(range(m.start(), m.end()))
        rest = [(m.start(), key(m.group(1), bool(m.group(2)))) for m in DEC.finditer(s) if m.start() not in used]
        rest += [(m.start(), key(x, True)) for m in PCT.finditer(s) for x in m.groups() if x]
        ks = [k for _, k in rest]
        for i, (pos, k) in enumerate(rest):
            others = [o for j, o in enumerate(ks) if j != i and o != k]
            if not others:
                stats["lone"][0] += 1
                bad.append(("lone", f"{k[1]} | {s[:170]}"))
                continue
            stats["pair"][0] += 1
            if any(found(src, [k, o]) for o in others):
                stats["pair"][1] += 1
            else:
                bad.append(("pair", f"{k[1]} | {s[:170]}"))

    random.seed(0)
    r3 = lambda: (3, round(random.uniform(0, .7), 3))
    chance = {"ci": sum(bool(found(src, [r3(), r3(), r3()])) for _ in range(300)) / 300,
              "pair": sum(bool(found(src, [r3(), r3()])) for _ in range(300)) / 300}
    for kind, text in bad:
        print(f"[{kind}] {text}")
    print()
    for k, (n, ok) in stats.items():
        print(f"{k:5} {ok}/{n} found" + (f"; chance rate for random groups {chance[k]:.0%}" if k in chance else ""))


if __name__ == "__main__":
    main()
