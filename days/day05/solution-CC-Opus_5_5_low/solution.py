import re, sys
from pathlib import Path

def apply(b, v):
    if b == "oct": return int(oct(v)[2:])
    if b == "bksp": s = str(v)[:-1]; return int(s) if s else 0
    if b.startswith("*"): return v * int(b[1:])
    if b.startswith("/"): return v // int(b[1:])
    if "->" in b:
        a, c = b.split("->"); s = str(v).replace(a, c); return int(s) if s else 0
    return int(str(v) + b) if v else int(b)

def solve2(text):
    buttons = re.findall(r"\[([^\]]+)\]", text)
    seen = {0}; stack = [0]
    while stack:
        v = stack.pop()
        for b in buttons:
            n = apply(b, v)
            if n <= 9999 and n not in seen:
                seen.add(n); stack.append(n)
    return sum(seen)

def solve(text, presses=3):
    buttons = re.findall(r"\[([^\]]+)\]", text)
    seen = {0}; frontier = {0}
    for _ in range(presses):
        frontier = {apply(b, v) for v in frontier for b in buttons}
        seen |= frontier
    return sum(seen)

assert solve("[9] [*9] [/2] [1->9] [oct] [bksp]") == 4268
assert solve2("[9] [*9] [/2] [1->9] [oct] [bksp]") == 35332647
root = Path(__file__).resolve().parents[3]
text = (root / "inputs/day05/puzzle_input.txt").read_text()
print(solve(text))
print(solve2(text))
#(root / "inputs/day05/puzzle_input.txt").read_text()))
