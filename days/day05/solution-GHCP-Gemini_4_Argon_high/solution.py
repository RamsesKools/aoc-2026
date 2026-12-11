from pathlib import Path


def parse_buttons(text: str) -> list[str]:
    return [token.strip("[]") for token in text.split() if token.strip()]


def press_button(val: int, btn: str) -> int:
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
    if val == 0:
        return int(btn)
    return int(f"{val}{btn}")


def reachable_numbers(
    buttons: list[str],
    max_presses: int | None = 3,
    max_value: int | None = None,
) -> set[int]:
    reached = {0}
    frontier = {0}
    steps = 0
    while frontier and (max_presses is None or steps < max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = press_button(val, btn)
                if max_value is not None and nxt > max_value:
                    continue
                if nxt not in reached:
                    reached.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        steps += 1
    return reached


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=None, max_value=9999))


if __name__ == "__main__":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    example_p1 = solve_part1(example)
    assert example_p1 == 4268, f"Expected 4268, got {example_p1}"
    example_p2 = solve_part2(example)
    assert example_p2 == 35332647, f"Expected 35332647, got {example_p2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    puzzle_text = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")
