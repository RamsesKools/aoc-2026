from collections import deque
from pathlib import Path
from typing import Callable


ButtonFn = Callable[[int], int]
MAX_DISPLAY_VALUE = 9999


def parse_buttons(text: str) -> list[ButtonFn]:
    buttons: list[ButtonFn] = []
    for token in text.split():
        if not (token.startswith("[") and token.endswith("]")):
            raise ValueError(f"Invalid token: {token}")
        inner = token[1:-1]
        if inner == "oct":
            buttons.append(lambda v: int(format(v, "o")))
        elif inner == "bksp":
            buttons.append(lambda v: v // 10)
        elif inner.startswith("*"):
            a = int(inner[1:])
            buttons.append(lambda v, a=a: v * a)
        elif inner.startswith("/"):
            a = int(inner[1:])
            buttons.append(lambda v, a=a: v // a)
        elif "->" in inner:
            a, b = inner.split("->", 1)
            buttons.append(lambda v, a=a, b=b: int(str(v).replace(a, b)))
        elif inner.isdigit():
            a = int(inner)
            buttons.append(lambda v, s=inner, a=a: a if v == 0 else int(f"{v}{s}"))
        else:
            raise ValueError(f"Unknown button: {token}")
    return buttons


def reachable_numbers(buttons: list[ButtonFn], max_presses: int) -> set[int]:
    seen: set[int] = {0}
    frontier: set[int] = {0}
    for _ in range(max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for btn in buttons:
                nxt = btn(val)
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return seen


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, 3))


def reachable_all(buttons: list[ButtonFn], max_val: int = MAX_DISPLAY_VALUE) -> set[int]:
    seen: set[int] = {0}
    queue: deque[int] = deque([0])
    while queue:
        val = queue.popleft()
        for btn in buttons:
            nxt = btn(val)
            if nxt <= max_val and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_all(buttons))


def _self_test() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    expected_nums = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49,
        81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
    }
    got_nums = reachable_numbers(parse_buttons(example), 3)
    assert got_nums == expected_nums, f"Mismatch: {got_nums ^ expected_nums}"
    assert solve_part1(example) == 4268
    assert solve_part2(example) == 35332647


if __name__ == "__main__":
    _self_test()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    puzzle_text = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")
