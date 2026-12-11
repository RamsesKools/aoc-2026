"""Part 2: solve the whole system at once (exact Gauss-Jordan elimination)."""
from fractions import Fraction
from pathlib import Path

from solution import parse


def eliminate(eqs):
    """Return {pivot: (coefs, rhs)} in reduced form."""
    rows = {}
    for terms, rhs in eqs:
        coefs = {}
        for n, c in terms:
            coefs[n] = coefs.get(n, 0) + Fraction(c)
        vals = [Fraction(v) for v in rhs]
        for p in [n for n in coefs if n in rows]:
            f = coefs.get(p, 0)
            if f:
                pc, pv = rows[p]
                for n, c in pc.items():
                    coefs[n] = coefs.get(n, 0) - f * c
                vals = [a - f * b for a, b in zip(vals, pv)]
        coefs = {n: c for n, c in coefs.items() if c}
        if not coefs:
            assert vals == [0, 0], ("inconsistent", terms, rhs)
            continue
        # Keep X as a free column as long as possible.
        p = max(coefs, key=lambda n: (n != "X", n))
        lead = coefs[p]
        coefs = {n: c / lead for n, c in coefs.items()}
        vals = [v / lead for v in vals]
        for q, (qc, qv) in rows.items():
            f = qc.get(p, 0)
            if f:
                for n, c in coefs.items():
                    qc[n] = qc.get(n, 0) - f * c
                    if not qc[n]:
                        del qc[n]
                rows[q] = (qc, [a - f * b for a, b in zip(qv, vals)])
        rows[p] = (coefs, vals)
    return rows


if __name__ == "__main__":
    eqs = parse(Path("inputs/day07/puzzle_input.txt").read_text())
    rows = eliminate(eqs)
    determined = {p: tuple(v) for p, (c, v) in rows.items() if len(c) == 1}
    names = {n for t, _ in eqs for n, _ in t}
    print(f"names={len(names)} rank={len(rows)} determined={len(determined)}")
    print("SHOVEL:", *determined.get("SHOVEL", ()))
    if "X" in determined:
        x, y = determined["X"]
        print(f"Part 2: {x},{y}")
    else:
        print("X not determined", rows.get("X"))
