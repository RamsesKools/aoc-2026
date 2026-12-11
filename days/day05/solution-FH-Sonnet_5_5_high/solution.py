import re
import sys
from pathlib import Path


def parse(text):
    return re.findall(r"\[([^\]]+)\]", text)


def press(v, b):
    if b == "oct":
        return int(format(v, "o"))
    if b == "bksp":
        return v // 10
    if b.startswith("*"):
        return v * int(b[1:])
    if b.startswith("/"):
        return v // int(b[1:])
    if "->" in b:
        a, c = b.split("->")
        return int(str(v).replace(a, c))
    return int(str(v) + b) if v != 0 else int(b)


def reachable(buttons, presses=3):
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons}
        seen |= frontier
    return seen


def part1(text):
    return sum(reachable(parse(text)))


def part2(text, limit=9999):
    buttons = parse(text)
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for b in buttons:
            n = press(v, b)
            if n > limit:
                continue  # would exceed four digits: button does nothing
            if n not in seen:
                seen.add(n)
                stack.append(n)
    return sum(seen)


if __name__ == "__main__":
    assert part1("[9] [*9] [/2] [1->9] [oct] [bksp]") == 4268
    path = Path(__file__).resolve().parents[3] / "inputs/day05/puzzle_input.txt"
    assert part2("[9] [*9] [/2] [1->9] [oct] [bksp]") == 35332647
    print("Part 1:", part1(path.read_text()))
    print("Part 2:", part2(path.read_text()))
