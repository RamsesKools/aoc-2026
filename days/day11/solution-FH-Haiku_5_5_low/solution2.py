import re
from pathlib import Path

LINE = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc (<|>) (-?\d+))?$"
)
INF = 10**30


def normalize(ivs):
    ivs = sorted((a, b) for a, b in ivs if a <= b)
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def intersect(A, B):
    out = []
    for a, b in A:
        for c, d in B:
            lo, hi = max(a, c), min(b, d)
            if lo <= hi:
                out.append((lo, hi))
    return normalize(out)


def complement_cond(op, y):
    # integers where condition holds / fails
    if op == "<":
        return [(-INF, y - 1)], [(y, INF)]
    return [(y + 1, INF)], [(-INF, y)]


def preimage(instr, S):
    add, sub, op, y = instr
    if op is None:
        cond, ncond = [(-INF, INF)], []
    else:
        cond, ncond = complement_cond(op, int(y))
    # x such that f(x) in S
    if add is not None:
        c = int(add)
        f_pre = [(a - c, b - c) for a, b in S]
    else:
        X = int(sub)
        f_pre = [(X - b, X - a) for a, b in S]
    return normalize(intersect(cond, f_pre) + intersect(ncond, S))


def count_preimage(lines, target=2026):
    S = [(target, target)]
    for raw in reversed([l.strip() for l in lines if l.strip()]):
        m = LINE.match(raw)
        if not m:
            raise ValueError(raw)
        S = preimage(m.groups(), S)
    return sum(b - a + 1 for a, b in S)


def main():
    path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    print(count_preimage(path.read_text().splitlines()))


if __name__ == "__main__":
    main()
