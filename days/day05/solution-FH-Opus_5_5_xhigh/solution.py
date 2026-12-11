import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day05" / "puzzle_input.txt"

EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def parse(text):
    return re.findall(r"\[([^\]]*)\]", text)


def press(value, button):
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        s = str(value)
        return 0 if len(s) <= 1 else int(s[:-1])
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        a, b = button.split("->")
        return int(str(value).replace(a, b))
    # append
    if value == 0:
        return int(button)
    return int(str(value) + button)


def reachable(buttons, presses=3):
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        nxt = set()
        for v in frontier:
            for b in buttons:
                nxt.add(press(v, b))
        frontier = nxt - seen
        seen |= nxt
    return seen


def part1(text):
    return sum(reachable(parse(text)))


def reachable_capped(buttons, limit=9999):
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for b in buttons:
            n = press(v, b)
            if n > limit:
                n = v  # button does nothing
            if n not in seen:
                seen.add(n)
                stack.append(n)
    return seen


def part2(text):
    return sum(reachable_capped(parse(text)))


if __name__ == "__main__":
    ex = reachable(parse(EXAMPLE))
    expected = [0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121,
                143, 729, 819, 891, 999]
    assert sorted(ex) == expected, sorted(ex)
    assert part1(EXAMPLE) == 4268
    text = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else INPUT.read_text()
    assert part2(EXAMPLE) == 35332647, part2(EXAMPLE)
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
