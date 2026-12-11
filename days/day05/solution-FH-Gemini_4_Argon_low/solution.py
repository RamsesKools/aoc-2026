from pathlib import Path
import re


def parse_buttons(text: str):
    tokens = re.findall(r"\[([^\]]+)\]", text)
    buttons = []
    for tok in tokens:
        if tok == "oct":
            buttons.append(("oct",))
        elif tok == "bksp":
            buttons.append(("bksp",))
        elif "->" in tok:
            a, b = tok.split("->", 1)
            buttons.append(("replace", a, b))
        elif tok.startswith("*"):
            buttons.append(("mul", int(tok[1:])))
        elif tok.startswith("/"):
            buttons.append(("div", int(tok[1:])))
        elif tok.isdigit():
            buttons.append(("append", tok))
        else:
            raise ValueError(f"Unknown button: [{tok}]")
    return buttons


def press_button(val: int, btn: tuple) -> int:
    op = btn[0]
    if op == "append":
        a_str = btn[1]
        if val == 0:
            return int(a_str)
        return int(f"{val}{a_str}")
    elif op == "mul":
        return val * btn[1]
    elif op == "div":
        return val // btn[1]
    elif op == "replace":
        a_str, b_str = btn[1], btn[2]
        return int(str(val).replace(a_str, b_str))
    elif op == "oct":
        return int(oct(val)[2:])
    elif op == "bksp":
        return val // 10
    else:
        raise ValueError(f"Unknown op: {op}")


def reachable_within(buttons, max_presses: int = 3) -> set[int]:
    reached = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nv = press_button(val, btn)
                if nv not in reached:
                    reached.add(nv)
                    next_frontier.add(nv)
        frontier = next_frontier
    return reached


def reachable_all_four_digits(buttons, max_val: int = 9999) -> set[int]:
    reached = {0}
    frontier = [0]
    while frontier:
        val = frontier.pop()
        for btn in buttons:
            nv = press_button(val, btn)
            if nv <= max_val and nv not in reached:
                reached.add(nv)
                frontier.append(nv)
    return reached


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_within(buttons, 3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_all_four_digits(buttons, 9999))


def main():
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    ex_ans1 = solve_part1(example)
    assert ex_ans1 == 4268, f"Expected 4268, got {ex_ans1}"
    ex_ans2 = solve_part2(example)
    assert ex_ans2 == 35332647, f"Expected 35332647, got {ex_ans2}"

    input_path = Path("inputs/day05/puzzle_input.txt")
    text = input_path.read_text().strip()
    ans1 = solve_part1(text)
    ans2 = solve_part2(text)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
