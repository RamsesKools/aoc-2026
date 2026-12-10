"""Advent of Code 2026 day 5: Rhythmic Factory (Part One).

From a screen showing 0, press at most three buttons and collect every
distinct number reachable; sum them.
"""

from pathlib import Path
import re

MAX_PRESSES = 3
MAX_DISPLAY = 9999  # the screen shows at most four digits


def parse_buttons(line):
    """Turn a button line like '[*9] [0->3] [/3]' into a list of operations."""
    buttons = []
    for token in re.findall(r"\[[^\]]+\]", line):
        inner = token[1:-1]
        if inner == "oct":
            buttons.append(("oct",))
        elif inner == "bksp":
            buttons.append(("bksp",))
        elif inner.startswith("*"):
            buttons.append(("mul", int(inner[1:])))
        elif inner.startswith("/"):
            buttons.append(("div", int(inner[1:])))
        elif "->" in inner:
            a, b = inner.split("->")
            buttons.append(("replace", int(a), int(b)))
        else:
            buttons.append(("append", int(inner)))
    return buttons


def press(value, button):
    """Apply one button press to the displayed value."""
    kind = button[0]
    if kind == "append":
        digit = button[1]
        # Appending to 0 replaces it; otherwise append the digit.
        return digit if value == 0 else int(f"{value}{digit}")
    if kind == "mul":
        return value * button[1]
    if kind == "div":
        return value // button[1]
    if kind == "replace":
        a, b = button[1], button[2]
        return int(str(value).replace(str(a), str(b)))
    if kind == "oct":
        # Replace with the digits of the octal representation (as decimal).
        return int(oct(value)[2:])
    if kind == "bksp":
        # Drop the rightmost digit; a single digit becomes 0.
        return value // 10
    raise ValueError(f"unknown button {button}")


def reachable_sum(buttons, max_presses=MAX_PRESSES):
    """Sum of every distinct value reachable in at most max_presses presses."""
    reachable = {0}
    frontier = {0}
    for _ in range(max_presses):
        nxt = set()
        for value in frontier:
            for button in buttons:
                nxt.add(press(value, button))
        reachable |= nxt
        frontier = nxt
    return sum(reachable)


def reachable_all(buttons, limit=MAX_DISPLAY):
    """Sum of every distinct value reachable with any number of presses.

    A press whose result would exceed the screen's digits does nothing.
    """
    reachable = {0}
    changed = True
    while changed:
        changed = False
        for value in list(reachable):
            for button in buttons:
                result = press(value, button)
                if result > limit:
                    continue  # would not fit on the screen: does nothing
                if result not in reachable:
                    reachable.add(result)
                    changed = True
    return sum(reachable)


def example_check():
    buttons = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
    total = reachable_sum(buttons)
    assert total == 4268, f"example failed: got {total}, expected 4268"
    print(f"example OK (part 1): {total}")
    total = reachable_all(buttons)
    assert total == 35332647, f"example failed: got {total}, expected 35332647"
    print(f"example OK (part 2): {total}")


def main():
    example_check()
    repo_root = Path(__file__).resolve().parents[3]
    line = (repo_root / "inputs" / "day05" / "puzzle_input.txt").read_text().strip()
    buttons = parse_buttons(line)
    print(f"buttons: {line}")
    print(f"part 1 answer: {reachable_sum(buttons)}")
    print(f"part 2 answer: {reachable_all(buttons)}")


if __name__ == "__main__":
    main()