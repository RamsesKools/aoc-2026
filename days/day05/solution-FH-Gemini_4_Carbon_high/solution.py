from collections import deque
from pathlib import Path
import re
from typing import Callable


def parse_buttons(text: str) -> list[tuple[str, Callable[[int], int]]]:
    tokens = re.findall(r"\[([^\]]+)\]", text)
    buttons: list[tuple[str, Callable[[int], int]]] = []

    for tok in tokens:
        label = f"[{tok}]"
        if tok == "oct":
            buttons.append((label, lambda v: int(f"{v:o}")))
        elif tok == "bksp":
            buttons.append((label, lambda v: v // 10))
        elif "->" in tok:
            a, b = tok.split("->", 1)
            buttons.append((label, lambda v, a=a, b=b: int(str(v).replace(a, b))))
        elif tok.startswith("*"):
            factor = int(tok[1:])
            buttons.append((label, lambda v, factor=factor: v * factor))
        elif tok.startswith("/"):
            divisor = int(tok[1:])
            buttons.append((label, lambda v, divisor=divisor: v // divisor))
        elif tok.isdigit():
            digits = tok
            buttons.append(
                (label, lambda v, digits=digits: int(digits) if v == 0 else int(f"{v}{digits}"))
            )
        else:
            raise ValueError(f"Unknown button token: {label}")

    return buttons


def reachable_within(buttons: list[tuple[str, Callable[[int], int]]], max_presses: int) -> set[int]:
    seen: set[int] = {0}
    frontier: set[int] = {0}
    for _ in range(max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for _, fn in buttons:
                nxt = fn(val)
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        if not frontier:
            break
    return seen


def reachable_all_four_digits(buttons: list[tuple[str, Callable[[int], int]]]) -> set[int]:
    seen: set[int] = {0}
    queue: deque[int] = deque([0])
    while queue:
        val = queue.popleft()
        for _, fn in buttons:
            nxt = fn(val)
            if nxt <= 9999 and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_within(buttons, 3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_all_four_digits(buttons))


def verify_examples() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    buttons = parse_buttons(example)
    reached = sorted(reachable_within(buttons, 3))
    expected = [
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49,
        81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
    ]
    assert reached == expected, f"Mismatch: {reached} != {expected}"
    assert sum(reached) == 4268, f"Expected 4268, got {sum(reached)}"
    p2_example = solve_part2(example)
    assert p2_example == 35332647, f"Expected 35332647, got {p2_example}"


if __name__ == "__main__":
    verify_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    puzzle_text = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")
