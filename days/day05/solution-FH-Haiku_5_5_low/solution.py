import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day05" / "puzzle_input.txt"


def parse_button(tok):
    body = tok[1:-1]
    if body == "oct":
        return lambda v: int(format(v, "o"))
    if body == "bksp":
        return lambda v: v // 10
    if "->" in body:
        a, b = body.split("->")
        return lambda v: int(str(v).replace(a, b))
    if body.startswith("*"):
        n = int(body[1:])
        return lambda v: v * n
    if body.startswith("/"):
        n = int(body[1:])
        return lambda v: v // n
    # plain digit(s): append
    d = body
    return lambda v: int(d) if v == 0 else int(str(v) + d)


def solve_part2(text):
    buttons = [parse_button(t) for t in re.findall(r"\[[^\]]+\]", text)]
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for f in buttons:
            w = f(v)
            if w >= 10000:
                w = v  # would exceed four digits: button does nothing
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return sum(seen)


def main():
    text = INPUT.read_text()
    buttons = [parse_button(t) for t in re.findall(r"\[[^\]]+\]", text)]
    reachable = {0}
    frontier = {0}
    for _ in range(3):
        nxt = set()
        for v in frontier:
            for f in buttons:
                nxt.add(f(v))
        reachable |= nxt
        frontier = nxt
    print(sum(reachable))
    print(solve_part2(text))


if __name__ == "__main__":
    main()
