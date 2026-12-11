import re
from pathlib import Path


def apply_button(value: int, button: str) -> int:
    if button == "oct":
        return int(format(value, "o"))
    if button == "bksp":
        text = str(value)
        return int(text[:-1]) if len(text) > 1 else 0

    match = re.fullmatch(r"\*(\d+)", button)
    if match:
        return value * int(match.group(1))

    match = re.fullmatch(r"/(\d+)", button)
    if match:
        return value // int(match.group(1))

    match = re.fullmatch(r"(\d+)->(\d+)", button)
    if match:
        return int(str(value).replace(match.group(1), match.group(2)))

    match = re.fullmatch(r"(\d+)", button)
    if match:
        digit = match.group(1)
        return int(digit) if value == 0 else int(str(value) + digit)

    raise ValueError(f"Unknown button: {button}")


def parse_buttons(line: str) -> list[str]:
    return re.findall(r"\[([^]]+)\]", line)


def reachable_sum(buttons: list[str], max_presses: int = 3) -> int:
    reachable = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                next_frontier.add(apply_button(value, button))
        frontier = next_frontier
        reachable.update(frontier)
    return sum(reachable)


def reachable_sum_any_presses(buttons: list[str]) -> int:
    reachable = {0}
    frontier = {0}
    while frontier:
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                result = apply_button(value, button)
                if len(str(result)) <= 4 and result not in reachable:
                    next_frontier.add(result)
        reachable.update(next_frontier)
        frontier = next_frontier
    return sum(reachable)


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    input_path = root / "inputs" / "day05" / "puzzle_input.txt"
    buttons = parse_buttons(input_path.read_text().strip())

    example = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
    assert reachable_sum(example) == 4268
    assert reachable_sum_any_presses(example) == 35332647

    print(reachable_sum(buttons))
    print(reachable_sum_any_presses(buttons))


if __name__ == "__main__":
    main()
