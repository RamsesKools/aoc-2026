import re
from pathlib import Path


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[([^]]+)\]", text)


def apply_button(value: int, button: str) -> int:
    if button == "oct":
        return int(oct(value)[2:], 10)
    if button == "bksp":
        return value // 10

    if button.startswith("*"):
        amount = int(button[1:])
        return value * amount
    if button.startswith("/"):
        amount = int(button[1:])
        return value // amount
    if "->" in button:
        source, replacement = button.split("->", 1)
        return int(str(value).replace(source, replacement))

    # Plain digit/value button. Zero is replaced rather than appended.
    digit = int(button)
    if value == 0:
        return digit
    return int(str(value) + str(digit))


def apply_safe(value: int, button: str) -> int:
    result = apply_button(value, button)
    if result > 9999:
        return value
    return result


def reachable_sum(button_text: str, max_presses: int = 3) -> int:
    buttons = parse_buttons(button_text)
    reached = {0}
    frontier = {0}

    for _ in range(max_presses):
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                next_frontier.add(apply_button(value, button))
        reached.update(next_frontier)
        frontier = next_frontier

    return sum(reached)


def reachable_all_sum(button_text: str) -> int:
    buttons = parse_buttons(button_text)
    reached = {0}
    frontier = {0}

    while frontier:
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                next_frontier.add(apply_safe(value, button))
        next_frontier -= reached
        if not next_frontier:
            break
        reached.update(next_frontier)
        frontier = next_frontier

    return sum(reached)


def solve(input_path: Path) -> int:
    text = input_path.read_text().strip()
    return reachable_all_sum(text)


if __name__ == "__main":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert reachable_sum(example) == 4268
    assert reachable_all_sum(example) == 35332647

    puzzle_input = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    print(solve(puzzle_input))
