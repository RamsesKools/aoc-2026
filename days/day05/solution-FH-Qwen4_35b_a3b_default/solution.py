"""Advent of Code 2026, day 5: Rhythmic Factory.

Part One: sum every distinct number reachable from the screen value 0 with at
most three button presses.

Part Two: sum every number reachable with any number of button presses, where
the screen shows at most four digits and a button that would push the display
past four digits does nothing instead.
"""

from __future__ import annotations

import re
import sys
from collections import deque
from pathlib import Path

BUTTON_RE = re.compile(r"\[(?P<spec>[^\]]*)\]")

# Part Two: the screen can display at most four digits.
MAX_DIGITS = 4
MAX_VALUE = 10 ** MAX_DIGITS - 1


def parse_button(text: str):
    """Turn a button label like ``[*9]`` into a function on screen values.

    The returned function follows Part Two's rules: it returns the value that
    would be displayed, or ``None`` when the button would need more than four
    digits and so does nothing.
    """
    spec = text.strip()
    if spec.startswith("[") and spec.endswith("]"):
        spec = spec[1:-1]

    def too_many_digits(value: int) -> bool:
        return len(str(value)) > MAX_DIGITS

    def append(a: str):
        def press(value: int) -> int | None:
            # Appending to 0 replaces the 0 instead of making "0A".
            result = int(a if value == 0 else f"{value}{a}")
            return None if too_many_digits(result) else result

        return press

    def multiply(a: str):
        factor = int(a)

        def press(value: int) -> int | None:
            result = value * factor
            return None if too_many_digits(result) else result

        return press

    def divide(a: str):
        divisor = int(a)

        def press(value: int) -> int | None:
            return value // divisor

        return press

    def replace(a: str, b: str):
        def press(value: int) -> int | None:
            result = int(str(value).replace(a, b))
            return None if too_many_digits(result) else result

        return press

    def octal(value: int) -> int | None:
        result = int(oct(value)[2:])
        return None if too_many_digits(result) else result

    def backspace(value: int) -> int | None:
        digits = str(value)
        return int(digits[:-1]) if len(digits) > 1 else 0

    if spec == "oct":
        return octal
    if spec == "bksp":
        return backspace
    match = re.fullmatch(r"([0-9])->([0-9])", spec)
    if match:
        return replace(*match.groups())
    if spec.startswith("*"):
        return multiply(spec[1:])
    if spec.startswith("/"):
        return divide(spec[1:])
    if re.fullmatch(r"[0-9]", spec):
        return append(spec)
    raise ValueError(f"Unknown button: {text!r}")


def parse_buttons(line: str) -> list:
    return [parse_button(label) for label in BUTTON_RE.findall(line)]


def reachable(buttons: list, presses: int = 3) -> set[int]:
    """Part One: every number reachable from 0 with at most ``presses`` presses.

    Here no button is limited by the screen size, so plain breadth-first search
    over the tree of button presses is enough.
    """
    seen = {0}
    frontier = [0]
    for _ in range(presses):
        nxt = []
        for value in frontier:
            for press in buttons:
                result = press(value)
                if result is not None and result not in seen:
                    seen.add(result)
                    nxt.append(result)
        frontier = nxt
    return seen


def reachable_any(buttons: list) -> set[int]:
    """Part Two: every number reachable with any number of button presses."""
    seen = {0}
    queue = deque([0])
    while queue:
        value = queue.popleft()
        for press in buttons:
            result = press(value)
            if result is not None and result not in seen:
                seen.add(result)
                queue.append(result)
    return seen


EXAMPLE_BUTTONS = "[9] [*9] [/2] [1->9] [oct] [bksp]"
EXAMPLE_VALUES = {
    0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
    119, 121, 143, 729, 819, 891, 999,
}
EXAMPLE_SUM_PART2 = 35332647


def self_test() -> None:
    buttons = parse_buttons(EXAMPLE_BUTTONS)
    values = reachable(buttons)
    assert values == EXAMPLE_VALUES, (
        f"part one example mismatch, extra: {sorted(values - EXAMPLE_VALUES)}, "
        f"missing: {sorted(EXAMPLE_VALUES - values)}"
    )
    assert sum(values) == 4268, sum(values)

    all_values = reachable_any(buttons)
    assert EXAMPLE_VALUES <= all_values, "part two should reach part one's numbers"
    assert sum(all_values) == EXAMPLE_SUM_PART2, (
        f"part two example sum {sum(all_values)}, expected {EXAMPLE_SUM_PART2}"
    )
    print(
        "self-test ok: example part one 4268, part two "
        f"{sum(all_values)} over {len(all_values)} numbers"
    )


def main() -> None:
    self_test()
    if len(sys.argv) > 1:
        line = Path(sys.argv[1]).read_text().strip()
    else:
        line = (
            Path(__file__).resolve().parents[3]
            / "inputs/day05/puzzle_input.txt"
        ).read_text().strip()
    buttons = parse_buttons(line)
    part_one = reachable(buttons)
    part_two = reachable_any(buttons)
    print(f"buttons: {line}")
    print(f"part one: {len(part_one)} numbers, sum {sum(part_one)}")
    print(f"part two: {len(part_two)} numbers, sum {sum(part_two)}")


if __name__ == "__main__":
    main()
