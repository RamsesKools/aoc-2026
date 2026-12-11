from pathlib import Path


def parse_buttons(line: str) -> list[str]:
    return [token.strip()[1:-1] for token in line.strip().split() if token.strip()]


def press_button(val: int, btn: str) -> int:
    if btn == "oct":
        return int(oct(val)[2:])
    elif btn == "bksp":
        return val // 10
    elif btn.startswith("*"):
        a = int(btn[1:])
        return val * a
    elif btn.startswith("/"):
        a = int(btn[1:])
        return val // a
    elif "->" in btn:
        a, b = btn.split("->")
        s = str(val).replace(a, b)
        return int(s)
    else:
        # [A]: appends A to the displayed value (if 0, replaced with A; which is int(str(val) + btn) since int("0" + btn) == int(btn))
        return int(str(val) + btn)


def solve_part1(line: str, max_presses: int = 3) -> int:
    buttons = parse_buttons(line)
    reachable = {0}
    current = {0}
    for _ in range(max_presses):
        next_vals = set()
        for val in current:
            for btn in buttons:
                res = press_button(val, btn)
                next_vals.add(res)
        reachable.update(next_vals)
        current = next_vals
    return sum(reachable)


def solve_part2(line: str, max_val: int = 9999) -> int:
    buttons = parse_buttons(line)
    reachable = {0}
    queue = [0]
    while queue:
        val = queue.pop()
        for btn in buttons:
            res = press_button(val, btn)
            if res <= max_val and res not in reachable:
                reachable.add(res)
                queue.append(res)
    return sum(reachable)


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    ex_ans1 = solve_part1(example, 3)
    assert ex_ans1 == 4268, f"Expected 4268, got {ex_ans1}"
    ex_ans2 = solve_part2(example)
    assert ex_ans2 == 35332647, f"Expected 35332647, got {ex_ans2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    puzzle_input = input_path.read_text().strip()
    part1_ans = solve_part1(puzzle_input, 3)
    part2_ans = solve_part2(puzzle_input)
    print(f"Part 1: {part1_ans}")
    print(f"Part 2: {part2_ans}")


if __name__ == "__main__":
    main()
