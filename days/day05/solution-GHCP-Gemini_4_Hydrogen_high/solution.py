from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

ButtonOp = Callable[[int], int]


def parse_buttons(text: str) -> list[ButtonOp]:
    ops: list[ButtonOp] = []
    for token in text.strip().split():
        if not (token.startswith("[") and token.endswith("]")):
            raise ValueError(f"Invalid button token: {token!r}")
        label = token[1:-1]

        if label == "oct":
            ops.append(lambda v: int(oct(v)[2:]))
        elif label == "bksp":
            ops.append(lambda v: v // 10)
        elif "->" in label:
            src, dst = label.split("->", 1)
            ops.append(lambda v, s=src, d=dst: int(str(v).replace(s, d)))
        elif label.startswith("*"):
            factor = int(label[1:])
            ops.append(lambda v, f=factor: v * f)
        elif label.startswith("/"):
            divisor = int(label[1:])
            ops.append(lambda v, d=divisor: v // d)
        else:
            # Verify it's a numeric literal
            int(label)
            ops.append(lambda v, a=label: int(a) if v == 0 else int(f"{v}{a}"))
    return ops


def reachable_values(
    ops: list[ButtonOp],
    max_presses: int | None = None,
    max_value: int | None = None,
) -> set[int]:
    visited: set[int] = {0}
    frontier: set[int] = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for op in ops:
                nxt = op(val)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in visited:
                    visited.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        presses += 1
    return visited


def solve_part1(text: str) -> int:
    ops = parse_buttons(text)
    return sum(reachable_values(ops, max_presses=3))


def solve_part2(text: str) -> int:
    ops = parse_buttons(text)
    return sum(reachable_values(ops, max_presses=None, max_value=9999))


def run_tests() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    expected_values = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40,
        49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
    }
    actual_values = reachable_values(parse_buttons(example), max_presses=3)
    assert actual_values == expected_values, (
        f"Mismatch: extra={actual_values - expected_values}, "
        f"missing={expected_values - actual_values}"
    )
    assert solve_part1(example) == 4268
    assert solve_part2(example) == 35332647


def main() -> None:
    run_tests()
    input_path = (
        Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    )
    puzzle_input = input_path.read_text(encoding="utf-8")
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")


if __name__ == "__main__":
    main()
