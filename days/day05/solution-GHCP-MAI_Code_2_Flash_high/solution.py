import re
from pathlib import Path


def parse_buttons(text: str) -> list[str]:
    return [match.group(1) for match in re.finditer(r"\[([^]]+)\]", text)]


def apply_button(value: int, button: str) -> int:
    if button == "oct":
        return int(format(value, "o"), 10)
    if button == "bksp":
        text = str(value)
        return int(text[:-1]) if len(text) > 1 else 0
    if "->" in button:
        source, target = button.split("->", 1)
        return int(str(value).replace(source, target))
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if button.isdigit():
        if value == 0:
            return int(button)
        return int(str(value) + button)
    raise ValueError(f"Unknown button: {button}")


def apply_limited_button(value: int, button: str) -> int:
    next_value = apply_button(value, button)
    return next_value if 0 <= next_value <= 9999 else value


def reachable_sum(buttons: list[str], max_presses: int = 3) -> int:
    reachable = {0}
    frontier = {0}

    for _ in range(max_presses):
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                next_value = apply_button(value, button)
                reachable.add(next_value)
                next_frontier.add(next_value)
        frontier = next_frontier

    return sum(reachable)


def reachable_sum_limited(buttons: list[str]) -> int:
    reachable = {0}
    frontier = {0}

    while frontier:
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                next_value = apply_limited_button(value, button)
                if next_value not in reachable:
                    reachable.add(next_value)
                    next_frontier.add(next_value)
        frontier = next_frontier

    return sum(reachable)


def solve(path: Path) -> int:
    return reachable_sum(parse_buttons(path.read_text()))


def solve_part2(path: Path) -> int:
    return reachable_sum_limited(parse_buttons(path.read_text()))


def main() -> None:
    example_buttons = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
    assert reachable_sum(example_buttons) == 4268
    assert reachable_sum_limited(example_buttons) == 35332647

    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = repo_root / "inputs" / "day05" / "puzzle_input.txt"
    print("Part 1:", solve(puzzle_input))
    print("Part 2:", solve_part2(puzzle_input))


if __name__ == "__main__":
    main()
