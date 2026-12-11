"""Enumerate values reachable on the Day 5 fancy microwave."""
from pathlib import Path
import re


def parse_buttons(text: str):
    buttons = []
    for token in re.findall(r"\[([^]]+)\]", text):
        if token.startswith("*"):
            buttons.append(("multiply", int(token[1:])))
        elif token.startswith("/"):
            buttons.append(("divide", int(token[1:])))
        elif token == "oct":
            buttons.append(("octal", None))
        elif token == "bksp":
            buttons.append(("backspace", None))
        elif "->" in token:
            left, right = token.split("->")
            buttons.append(("replace", (left, right)))
        else:
            buttons.append(("append", token))
    return buttons


def press(value: int, button) -> int:
    operation, argument = button
    if operation == "append":
        current = "" if value == 0 else str(value)
        return int(current + argument)
    if operation == "multiply":
        return value * argument
    if operation == "divide":
        return value // argument
    if operation == "octal":
        return int(format(value, "o"))
    if operation == "backspace":
        digits = str(value)
        return int(digits[:-1]) if len(digits) > 1 else 0
    if operation == "replace":
        old, new = argument
        return int(str(value).replace(old, new))
    raise ValueError(f"Unknown operation: {operation}")


def reachable_sum(buttons, max_presses=3) -> tuple[int, set[int]]:
    reachable = {0}
    frontier = {0}
    for _ in range(max_presses):
        frontier = {press(value, button) for value in frontier for button in buttons}
        reachable.update(frontier)
    return sum(reachable), reachable


def reachable_sum_unbounded(buttons, max_value=9999) -> tuple[int, set[int]]:
    """Find every reachable display value with the four-digit limit."""
    reachable = {0}
    frontier = [0]
    while frontier:
        value = frontier.pop()
        for button in buttons:
            result = press(value, button)
            if result > max_value:
                result = value  # The microwave ignores over-limit presses.
            if result not in reachable:
                reachable.add(result)
                frontier.append(result)
    return sum(reachable), reachable


def main():
    input_path = Path(__file__).resolve().parents[3] / "inputs/day05/puzzle_input.txt"
    buttons = parse_buttons(input_path.read_text())
    total, values = reachable_sum_unbounded(buttons)
    print(f"Reachable values: {len(values)}")
    print(f"Sum: {total}")


if __name__ == "__main__":
    main()
