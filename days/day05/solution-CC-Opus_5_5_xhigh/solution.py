"""Advent of Code 2026 day 5: Rhythmic Factory."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day05" / "puzzle_input.txt"

EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def parse(text: str) -> list[str]:
    return re.findall(r"\[([^\]]*)\]", text)


def press(value: int, button: str) -> int:
    s = str(value)
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        return int(s[:-1]) if len(s) > 1 else 0
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        a, b = button.split("->")
        return int(s.replace(a, b))
    if button.isdigit():
        return int(button) if value == 0 else int(s + button)
    raise ValueError(f"unknown button {button!r}")


def reachable(buttons: list[str], presses: int) -> set[int]:
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons}
        seen |= frontier
    return seen


def part1(text: str) -> int:
    return sum(reachable(parse(text), 3))


MAX_VALUE = 9999  # the screen shows at most four digits


def reachable_all(buttons: list[str]) -> set[int]:
    """Every value reachable with any number of presses; a press that would
    show more than four digits does nothing."""
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for b in buttons:
            n = press(v, b)
            if n > MAX_VALUE or n in seen:
                continue
            seen.add(n)
            stack.append(n)
    return seen


def part2(text: str) -> int:
    return sum(reachable_all(parse(text)))


def main() -> None:
    ex = part1(EXAMPLE)
    assert sorted(reachable(parse(EXAMPLE), 3)) == [
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143,
        729, 819, 891, 999,
    ], sorted(reachable(parse(EXAMPLE), 3))
    assert ex == 4268, ex
    ex2 = part2(EXAMPLE)
    assert ex2 == 35332647, ex2
    text = INPUT.read_text() if len(sys.argv) < 2 else Path(sys.argv[1]).read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
