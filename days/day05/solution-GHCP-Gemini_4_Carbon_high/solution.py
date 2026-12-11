from pathlib import Path
import re
from typing import Callable


def parse_buttons(text: str) -> list[Callable[[int], int]]:
    labels = re.findall(r"\[([^\]]+)\]", text)
    buttons: list[Callable[[int], int]] = []
    for label in labels:
        if label == "oct":
            buttons.append(lambda v: int(f"{v:o}"))
        elif label == "bksp":
            buttons.append(lambda v: v // 10)
        elif label.startswith("*"):
            factor = int(label[1:])
            buttons.append(lambda v, f=factor: v * f)
        elif label.startswith("/"):
            divisor = int(label[1:])
            buttons.append(lambda v, d=divisor: v // d)
        elif "->" in label:
            src, dst = label.split("->", 1)
            buttons.append(lambda v, s=src, d=dst: int(str(v).replace(s, d)))
        elif label.isdigit():
            digits = label
            buttons.append(lambda v, d=digits: int(d) if v == 0 else int(f"{v}{d}"))
        else:
            raise ValueError(f"Unrecognized button label: [{label}]")
    return buttons


def reachable_numbers(
    buttons: list[Callable[[int], int]],
    max_presses: int | None = 3,
    max_value: int | None = None,
) -> set[int]:
    seen: set[int] = {0}
    frontier: set[int] = {0}
    steps = 0
    while frontier and (max_presses is None or steps < max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for btn in buttons:
                nxt = btn(val)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        steps += 1
    return seen


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=None, max_value=9999))


def run_tests() -> None:
    # Individual button specifications from part1.md
    b_append = parse_buttons("[3]")[0]
    assert b_append(0) == 3
    assert b_append(3) == 33

    b_mul = parse_buttons("[*11]")[0]
    assert b_mul(0) == 0
    assert b_mul(123) == 1353

    b_div = parse_buttons("[/7]")[0]
    assert b_div(118) == 16
    assert b_div(16) == 2

    b_rep1 = parse_buttons("[1->8]")[0]
    assert b_rep1(101) == 808
    b_rep0 = parse_buttons("[0->8]")[0]
    assert b_rep0(0) == 8

    b_oct = parse_buttons("[oct]")[0]
    assert b_oct(123) == 173
    assert b_oct(173) == 255

    b_bksp = parse_buttons("[bksp]")[0]
    assert b_bksp(26) == 2
    assert b_bksp(2) == 0
    assert b_bksp(0) == 0

    # Full example from part1.md
    example_input = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    expected_set = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49,
        81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
    }
    actual_set = reachable_numbers(parse_buttons(example_input), max_presses=3)
    assert actual_set == expected_set, f"Mismatch: {actual_set ^ expected_set}"
    assert solve_part1(example_input) == 4268
    assert solve_part2(example_input) == 35332647


def main() -> None:
    run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = (repo_root / "inputs" / "day05" / "puzzle_input.txt").read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")


if __name__ == "__main__":
    main()
