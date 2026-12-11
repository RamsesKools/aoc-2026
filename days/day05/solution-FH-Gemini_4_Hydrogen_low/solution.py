from pathlib import Path


def parse_buttons(text: str) -> list[str]:
    return [tok[1:-1] for tok in text.strip().split()]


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
        a, b = btn.split("->")
        return int(str(val).replace(a, b))
    # [A]
    if val == 0:
        return int(btn)
    return int(str(val) + btn)


def solve_part1(text: str, max_presses: int = 3) -> int:
    buttons = parse_buttons(text)
    seen = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn)
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return sum(seen)


def solve_part2(text: str, max_val: int = 9999) -> int:
    buttons = parse_buttons(text)
    seen = {0}
    frontier = [0]
    while frontier:
        next_frontier = []
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn)
                if nxt <= max_val and nxt not in seen:
                    seen.add(nxt)
                    next_frontier.append(nxt)
        frontier = next_frontier
    return sum(seen)


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve_part1(example) == 4268, f"Expected 4268, got {solve_part1(example)}"
    assert solve_part2(example) == 35332647, f"Expected 35332647, got {solve_part2(example)}"

    puzzle_input = Path("inputs/day05/puzzle_input.txt").read_text()
    print("Part 1:", solve_part1(puzzle_input))
    print("Part 2:", solve_part2(puzzle_input))


if __name__ == "__main__":
    main()
