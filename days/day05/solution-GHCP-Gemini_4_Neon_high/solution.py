from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"

ButtonFn = Callable[[int], int]


def parse_button(spec: str) -> ButtonFn:
    if spec == "oct":
        return lambda val: int(format(val, "o"))
    if spec == "bksp":
        return lambda val: val // 10
    if spec.startswith("*"):
        factor = int(spec[1:])
        return lambda val, f=factor: val * f
    if spec.startswith("/"):
        divisor = int(spec[1:])
        return lambda val, d=divisor: val // d
    if "->" in spec:
        src, dst = spec.split("->", 1)
        return lambda val, s=src, d=dst: int(str(val).replace(s, d))
    if spec.isdigit():
        return lambda val, digits=spec: int(digits) if val == 0 else int(f"{val}{digits}")
    raise ValueError(f"Unknown button specification: [{spec}]")


def parse_buttons(text: str) -> list[tuple[str, ButtonFn]]:
    specs = re.findall(r"\[([^\]]+)\]", text)
    if not specs:
        raise ValueError("No buttons found in input")
    return [(spec, parse_button(spec)) for spec in specs]


def reachable_numbers(
    buttons: list[tuple[str, ButtonFn]],
    max_presses: int | None = None,
    max_value: int | None = None,
) -> set[int]:
    reachable = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for _, fn in buttons:
                nxt = fn(val)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in reachable:
                    reachable.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        presses += 1
    return reachable


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=None, max_value=9999))


def run_tests() -> None:
    # Individual button examples from the puzzle description
    append_3 = parse_button("3")
    assert append_3(0) == 3
    assert append_3(3) == 33

    mul_11 = parse_button("*11")
    assert mul_11(0) == 0
    assert mul_11(123) == 1353

    div_7 = parse_button("/7")
    assert div_7(118) == 16
    assert div_7(16) == 2

    rep_1_8 = parse_button("1->8")
    assert rep_1_8(101) == 808
    rep_0_8 = parse_button("0->8")
    assert rep_0_8(0) == 8

    oct_btn = parse_button("oct")
    assert oct_btn(123) == 173
    assert oct_btn(173) == 255

    bksp = parse_button("bksp")
    assert bksp(26) == 2
    assert bksp(2) == 0
    assert bksp(0) == 0

    # Full Part 1 example
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    expected_numbers = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999
    }
    got_numbers = reachable_numbers(parse_buttons(example), max_presses=3)
    assert got_numbers == expected_numbers, f"Mismatch: {got_numbers ^ expected_numbers}"
    assert solve_part1(example) == 4268

    # Part 2 example
    assert solve_part2(example) == 35332647


def main() -> None:
    run_tests()
    text = INPUT_PATH.read_text(encoding="utf-8")
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
