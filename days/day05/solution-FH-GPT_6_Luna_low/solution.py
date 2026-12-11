import re
from pathlib import Path

BUTTON_RE = re.compile(r"\[([^]]+)\]")


def parse_buttons(text):
    buttons = []
    for token in BUTTON_RE.findall(text):
        if token.startswith("*"):
            buttons.append(("multiply", int(token[1:])))
        elif token.startswith("/"):
            buttons.append(("divide", int(token[1:])))
        elif "->" in token:
            a, b = map(int, token.split("->"))
            buttons.append(("replace", (a, b)))
        elif token == "oct":
            buttons.append(("oct", None))
        elif token == "bksp":
            buttons.append(("backspace", None))
        else:
            buttons.append(("append", int(token)))
    return buttons


def press(value, button):
    kind, arg = button
    if kind == "multiply":
        return value * arg
    if kind == "divide":
        return value // arg
    if kind == "replace":
        a, b = arg
        return int(str(value).replace(str(a), str(b)))
    if kind == "oct":
        return int(oct(value)[2:])
    if kind == "backspace":
        return value // 10
    return int(str(arg) if value == 0 else str(value) + str(arg))


def reachable_sum(text, presses=3):
    buttons = parse_buttons(text)
    reached = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(value, button) for value in frontier for button in buttons}
        reached.update(frontier)
    return sum(reached)


if __name__ == "__main__":
    puzzle_input = Path("inputs/day05/puzzle_input.txt").read_text()
    print(reachable_sum(puzzle_input))


def reachable_sum_any_presses(text, max_value=9999):
    """Sum values reachable from zero with any number of valid presses."""
    buttons = parse_buttons(text)
    reached = {0}
    frontier = [0]
    while frontier:
        value = frontier.pop()
        for button in buttons:
            result = press(value, button)
            if result <= max_value and result not in reached:
                reached.add(result)
                frontier.append(result)
    return sum(reached)
