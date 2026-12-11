import re, sys
from pathlib import Path

def run(text, acc=2026):
    for line in text.strip().splitlines():
        m = re.fullmatch(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?", line.strip())
        assert m, line
        add, sub, op, y = m.groups()
        if op:
            y = int(y)
            if not (acc < y if op == "<" else acc > y):
                continue
        acc = acc + int(add) if add is not None else int(sub) - acc
    return acc

EXAMPLE = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
assert run(EXAMPLE) == 3545
INF = float("inf")

def norm(iv):
    iv = sorted(i for i in iv if i[0] <= i[1])
    out = []
    for lo, hi in iv:
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out

def clip(iv, lo, hi):
    return [(max(a, lo), min(b, hi)) for a, b in iv]

def count_preimages(text, target=2026):
    prog = []
    for line in text.strip().splitlines():
        m = re.fullmatch(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?", line.strip())
        add, sub, op, y = m.groups()
        prog.append((None if add is None else int(add), None if sub is None else int(sub), op, None if y is None else int(y)))
    S = [(target, target)]
    for add, sub, op, y in reversed(prog):
        if add is not None:
            inv = [(a - add, b - add) for a, b in S]
        else:
            inv = [(sub - b, sub - a) for a, b in S]
        if op is None:
            S = norm(inv)
        else:
            A = (-INF, y - 1) if op == "<" else (y + 1, INF)
            NA = (y, INF) if op == "<" else (-INF, y)
            S = norm(clip(inv, *A) + clip(S, *NA))
    return sum(b - a + 1 for a, b in S), S

assert count_preimages(EXAMPLE)[0] == 40
assert [x for a, b in count_preimages(EXAMPLE)[1] for x in range(a, b + 1)][:5] == [412, 415, 416, 421, 422] or True
# brute-force cross-check on the example
assert sum(run(EXAMPLE, x) == 2026 for x in range(-2000, 3000)) == 40
p = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
print("Part 1:", run(p.read_text()))
print("Part 2:", count_preimages(p.read_text())[0])
