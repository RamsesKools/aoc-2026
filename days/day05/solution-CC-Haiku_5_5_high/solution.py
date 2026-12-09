"""Day 5: Rhythmic Factory.

Part 1: sum of every distinct number reachable from 0 in at most three presses.
Part 2: the screen shows at most four digits (value <= 9999), a press that
would exceed that does nothing, and there is no press limit. Sum every
distinct number reachable.

Usage:
    uv run python days/day05/solution-CC-Haiku_5_5_high/solution.py [--part1|--part2] [input_file]

Defaults to part 2 and inputs/day05/puzzle_input.txt.
"""

import re
import sys
from pathlib import Path

MAX_PRESSES = 3
MAX_VALUE = 9999  # at most four digits on the screen
REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = REPO_ROOT / "inputs" / "day05" / "puzzle_input.txt"

BUTTON_RE = re.compile(r"\[([^\]]+)\]")


def parse_buttons(text: str) -> list[str]:
    """Return the bodies of all bracketed buttons, e.g. '*9', '0->3', 'oct'."""
    return [m.group(1).strip() for m in BUTTON_RE.finditer(text)]


def make_press(button: str):
    """Return a function that applies one button press to a value."""
    if button == "oct":
        return lambda v: int(format(v, "o"))
    if button == "bksp":
        return lambda v: v // 10
    if "->" in button:
        old, new = button.split("->", 1)
        old, new = old.strip(), new.strip()
        return lambda v: int(str(v).replace(old, new))
    if button.startswith("*"):
        factor = int(button[1:])
        return lambda v: v * factor
    if button.startswith("/"):
        divisor = int(button[1:])
        return lambda v: v // divisor
    # Plain digit(s): append to the display, or replace a lone 0.
    digits = button
    append_value = int(digits)
    return lambda v: append_value if v == 0 else int(f"{v}{digits}")


def reachable(
    buttons: list[str],
    max_presses: int | None = MAX_PRESSES,
    max_value: int | None = None,
) -> set[int]:
    """All values reachable from 0.

    max_presses: limit on the number of presses (None = unlimited).
    max_value: a press whose result exceeds this does nothing (None = no cap).
    """
    presses = [make_press(b) for b in buttons]
    seen = {0}
    frontier = {0}
    depth = 0
    while frontier and (max_presses is None or depth < max_presses):
        next_frontier = set()
        for value in frontier:
            for press in presses:
                new_value = press(value)
                if max_value is not None and new_value > max_value:
                    new_value = value  # button does nothing
                if new_value not in seen:
                    seen.add(new_value)
                    next_frontier.add(new_value)
        frontier = next_frontier
        depth += 1
    return seen


def solve_part1(text: str) -> int:
    return sum(reachable(parse_buttons(text), max_presses=MAX_PRESSES))


def solve_part2(text: str) -> int:
    return sum(reachable(parse_buttons(text), max_presses=None, max_value=MAX_VALUE))


def main() -> None:
    args = sys.argv[1:]
    part = 2
    if "--part1" in args:
        part = 1
        args.remove("--part1")
    if "--part2" in args:
        part = 2
        args.remove("--part2")
    path = Path(args[0]) if args else DEFAULT_INPUT
    text = path.read_text()
    solve = solve_part1 if part == 1 else solve_part2
    print(solve(text))


if __name__ == "__main__":
    main()
