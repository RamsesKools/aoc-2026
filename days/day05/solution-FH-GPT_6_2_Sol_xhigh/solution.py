from collections.abc import Callable
from pathlib import Path

Button = Callable[[int], int]
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs/day05/puzzle_input.txt"


def make_button(label: str) -> Button:
    if label == "oct":
        return lambda value: int(format(value, "o"))
    if label == "bksp":
        return lambda value: value // 10
    if label.startswith("*"):
        factor = int(label[1:])
        return lambda value: value * factor
    if label.startswith("/"):
        divisor = int(label[1:])
        return lambda value: value // divisor
    if "->" in label:
        old, new = label.split("->")
        return lambda value: int(str(value).replace(old, new))

    suffix = int(label)
    place = 10 ** len(label)
    return lambda value: value * place + suffix


def parse_buttons(text: str) -> tuple[Button, ...]:
    return tuple(make_button(token[1:-1]) for token in text.split())


def reachable_values(
    buttons: tuple[Button, ...],
    max_presses: int | None = None,
    *,
    max_value: int | None = None,
) -> set[int]:
    seen = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        candidates = {button(value) for value in frontier for button in buttons}
        if max_value is not None:
            # Overflow leaves the current, already-seen display unchanged.
            candidates = {value for value in candidates if value <= max_value}
        # Only expand each display at its minimum press count.
        frontier = candidates - seen
        seen.update(frontier)
        presses += 1
    return seen


def part1(text: str) -> int:
    return sum(reachable_values(parse_buttons(text), 3))


def part2(text: str) -> int:
    return sum(reachable_values(parse_buttons(text), max_value=9999))


if __name__ == "__main__":
    text = INPUT_PATH.read_text()
    print(part1(text))
    print(part2(text))
