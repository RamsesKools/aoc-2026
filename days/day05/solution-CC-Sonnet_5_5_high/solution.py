import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def make_button(tok):
    body = tok[1:-1]
    if body == "oct":
        return lambda v: int(format(v, "o"))
    if body == "bksp":
        return lambda v: v // 10
    if body.startswith("*"):
        a = int(body[1:])
        return lambda v: v * a
    if body.startswith("/"):
        a = int(body[1:])
        return lambda v: v // a
    if "->" in body:
        a, b = body.split("->")
        return lambda v: int(str(v).replace(a, b))
    return lambda v: int(body) if v == 0 else int(str(v) + body)


def reachable(buttons, presses=3):
    funcs = [make_button(t) for t in buttons]
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {f(v) for v in frontier for f in funcs}
        seen |= frontier
    return seen


def reachable_all(buttons, limit=9999):
    """BFS over all values; a button that would exceed four digits does nothing."""
    funcs = [make_button(t) for t in buttons]
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for f in funcs:
            w = f(v)
            if w > limit or w in seen:
                continue
            seen.add(w)
            stack.append(w)
    return seen


def solve(text):
    return sum(reachable(text.split()))


def solve2(text):
    return sum(reachable_all(text.split()))


if __name__ == "__main__":
    assert solve("[9] [*9] [/2] [1->9] [oct] [bksp]") == 4268
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "inputs/day05/puzzle_input.txt"
    assert solve2("[9] [*9] [/2] [1->9] [oct] [bksp]") == 35332647
    print("Part 1:", solve(path.read_text()))
    print("Part 2:", solve2(path.read_text()))
