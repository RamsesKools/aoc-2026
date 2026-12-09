import re
from pathlib import Path


def make_ops(token):
    """Return a function applying one button press to an integer value."""
    inner = token[1:-1]  # strip [ ]
    if inner == "oct":
        return lambda v: int(oct(v)[2:])
    if inner == "bksp":
        return lambda v: v // 10
    if inner.startswith("*"):
        a = int(inner[1:])
        return lambda v, a=a: v * a
    if inner.startswith("/"):
        a = int(inner[1:])
        return lambda v, a=a: v // a
    if "->" in inner:
        a, b = inner.split("->")
        a, b = int(a), int(b)
        sa, sb = str(a), str(b)
        return lambda v, sa=sa, sb=sb: int(str(v).replace(sa, sb))
    # [A] : append digit A
    a = int(inner)
    return lambda v, a=a: a if v == 0 else v * 10 + a


def parse_buttons(text):
    return [make_ops(t) for t in re.findall(r"\[[^\]]+\]", text)]


def reachable(buttons, max_presses=3):
    current = {0}
    all_vals = {0}
    for _ in range(max_presses):
        next_vals = set()
        for v in current:
            for op in buttons:
                next_vals.add(op(v))
        all_vals |= next_vals
        current = next_vals
    return all_vals


def reachable_any(buttons, max_value=9999):
    """Fixpoint: every number reachable in any number of presses, capped at 4 digits."""
    current = {0}
    all_vals = {0}
    while True:
        next_vals = set()
        for v in current:
            for op in buttons:
                r = op(v)
                if r < max_value + 1:
                    next_vals.add(r)
        new = next_vals - all_vals
        if not new:
            break
        all_vals |= next_vals
        current = next_vals
    return all_vals


def solve(text):
    buttons = parse_buttons(text)
    return sum(reachable(buttons))


def solve_part2(text):
    buttons = parse_buttons(text)
    return sum(reachable_any(buttons))


EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"

if __name__ == "__main__":
    assert solve(EXAMPLE) == 4268, solve(EXAMPLE)
    assert solve_part2(EXAMPLE) == 35332647, solve_part2(EXAMPLE)
    text = Path(__file__).resolve().parents[2].parent / "inputs" / "day05" / "puzzle_input.txt"
    content = text.read_text()
    print("Part 1:", solve(content))
    print("Part 2:", solve_part2(content))
