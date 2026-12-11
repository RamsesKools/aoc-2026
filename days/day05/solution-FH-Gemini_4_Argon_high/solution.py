from collections import deque
from pathlib import Path


def parse_buttons(text: str):
    tokens = text.strip().split()
    buttons = []
    for tok in tokens:
        inner = tok[1:-1]
        if inner == "oct":
            buttons.append(("oct",))
        elif inner == "bksp":
            buttons.append(("bksp",))
        elif inner.startswith("*"):
            buttons.append(("mul", int(inner[1:])))
        elif inner.startswith("/"):
            buttons.append(("div", int(inner[1:])))
        elif "->" in inner:
            a, b = inner.split("->")
            buttons.append(("rep", a, b))
        else:
            buttons.append(("app", inner))
    return buttons


def press(val: int, btn: tuple) -> int:
    op = btn[0]
    if op == "app":
        return int(btn[1]) if val == 0 else int(str(val) + btn[1])
    elif op == "mul":
        return val * btn[1]
    elif op == "div":
        return val // btn[1]
    elif op == "rep":
        return int(str(val).replace(btn[1], btn[2]))
    elif op == "oct":
        return int(oct(val)[2:])
    elif op == "bksp":
        return val // 10
    else:
        raise ValueError(f"Unknown button: {btn}")


def solve_part1(text: str, max_presses: int = 3) -> int:
    buttons = parse_buttons(text)
    seen = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = press(val, btn)
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return sum(seen)


def solve_part2(text: str, max_val: int = 9999) -> int:
    buttons = parse_buttons(text)
    seen = {0}
    queue = deque([0])
    while queue:
        val = queue.popleft()
        for btn in buttons:
            nxt = press(val, btn)
            if nxt <= max_val and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return sum(seen)


if __name__ == "__main__":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    ex_ans1 = solve_part1(example)
    assert ex_ans1 == 4268, f"Expected 4268, got {ex_ans1}"
    ex_ans2 = solve_part2(example)
    assert ex_ans2 == 35332647, f"Expected 35332647, got {ex_ans2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
