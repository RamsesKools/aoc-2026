from collections import deque
from pathlib import Path


def parse_buttons(text: str) -> list[str]:
    return [tok[1:-1] for tok in text.strip().split() if tok.startswith("[") and tok.endswith("]")]


def apply_button(val: int, btn: str) -> int:
    if btn == "oct":
        return int(oct(val)[2:])
    if btn == "bksp":
        return val // 10
    if btn.startswith("*"):
        return val * int(btn[1:])
    if btn.startswith("/"):
        return val // int(btn[1:])
    if "->" in btn:
        a, b = btn.split("->", 1)
        return int(str(val).replace(a, b))
    # [A]
    return int(str(val) + btn)


def reachable_in_k(buttons: list[str], max_presses: int) -> set[int]:
    visited = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn)
                if nxt not in visited:
                    visited.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return visited


def reachable_max_digits(buttons: list[str], max_val: int = 9999) -> set[int]:
    visited = {0}
    queue = deque([0])
    while queue:
        val = queue.popleft()
        for btn in buttons:
            nxt = apply_button(val, btn)
            if nxt <= max_val and nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return visited


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_in_k(buttons, 3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_max_digits(buttons, 9999))


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    ex_reachable = reachable_in_k(parse_buttons(example), 3)
    expected_set = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
        119, 121, 143, 729, 819, 891, 999
    }
    assert ex_reachable == expected_set, f"Mismatch: {ex_reachable ^ expected_set}"
    assert sum(ex_reachable) == 4268

    assert solve_part2(example) == 35332647

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    print("Part 1:", solve_part1(puzzle_text))
    print("Part 2:", solve_part2(puzzle_text))


if __name__ == "__main__":
    main()
