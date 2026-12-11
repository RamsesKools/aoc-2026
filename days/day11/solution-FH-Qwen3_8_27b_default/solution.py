import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day11" / "puzzle_input.txt"

RE = re.compile(
    r"acc = (?:(?P<a>acc) \+ (?P<x1>-?\d+)|(?P<x2>-?\d+) - (?P<b>acc))"
    r"(?:\s+if acc (?P<op><|>) (?P<y>-?\d+))?"
)

def parse(line):
    g = RE.match(line.strip()).groupdict()
    if g["a"] is not None:
        kind, val = "add", int(g["x1"])
    else:
        kind, val = "flip", int(g["x2"])
    op = g["op"]
    y = int(g["y"]) if op else None
    return kind, val, op, y

# Work backwards. The set of accumulator values that reach `target` is always a
# union of integer intervals (shifting / reflecting / thresholding preserve that),
# which we track compactly instead of as individual points.

def shift(ints, d):
    return [(lo + d, hi + d) for lo, hi in ints]

def reflect(ints, c):
    return [(c - hi, c - lo) for lo, hi in ints]

def clip_half(ints, lo_b, hi_b):
    out = []
    for lo, hi in ints:
        a = max(lo, lo_b) if lo_b is not None else lo
        b = min(hi, hi_b) if hi_b is not None else hi
        if a <= b:
            out.append((a, b))
    return out

def merge(ints):
    if not ints:
        return []
    res = [list(sorted(ints)[0])]
    for lo, hi in sorted(ints)[1:]:
        if lo <= res[-1][1] + 1:
            if hi > res[-1][1]:
                res[-1][1] = hi
        else:
            res.append([lo, hi])
    return [tuple(x) for x in res]

def solve(program, target):
    S = [(target, target)]
    for (kind, val, op, y) in reversed(program):
        if op is None:
            S = shift(S, -val) if kind == "add" else reflect(S, val)
            continue
        if op == "<":
            if kind == "add":
                take = clip_half(shift(S, -val), None, y - 1)
            else:
                take = clip_half(reflect(S, val), None, y - 1)
            skip = clip_half(S, y, None)
        else:  # ">"
            if kind == "add":
                take = clip_half(shift(S, -val), y + 1, None)
            else:
                take = clip_half(reflect(S, val), y + 1, None)
            skip = clip_half(S, None, y)
        S = merge(take + skip)
    return sum(hi - lo + 1 for lo, hi in S)

def main():
    text = INPUT.read_text()
    program = [parse(l) for l in text.splitlines() if l.strip()]
    print(solve(program, 2026))

if __name__ == "__main__":
    main()
