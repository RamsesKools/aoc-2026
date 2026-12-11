from pathlib import Path
import re


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", text)


def apply_button(val: int, btn: str, max_val: int | None = None) -> int:
    if btn == "oct":
        nxt = int(oct(val)[2:])
    elif btn == "bksp":
        nxt = val // 10
    elif btn.startswith("*"):
        nxt = val * int(btn[1:])
    elif btn.startswith("/"):
        nxt = val // int(btn[1:])
    elif "->" in btn:
        a, b = btn.split("->", 1)
        nxt = int(str(val).replace(a, b))
    else:
        nxt = int(str(val) + btn) if val != 0 else int(btn)

    if max_val is not None and nxt > max_val:
        return val
    return nxt


def solve_part1(text: str, max_presses: int = 3) -> int:
    buttons = parse_buttons(text)
    reachable = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn)
                if nxt not in reachable:
                    reachable.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return sum(reachable)


def solve_part2(text: str, max_val: int = 9999) -> int:
    buttons = parse_buttons(text)
    reachable = {0}
    frontier = [0]
    while frontier:
        val = frontier.pop()
        for btn in buttons:
            nxt = apply_button(val, btn, max_val=max_val)
            if nxt not in reachable:
                reachable.add(nxt)
                frontier.append(nxt)
    return sum(reachable)


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    ex1 = solve_part1(example)
    assert ex1 == 4268, f"Expected 4268, got {ex1}"
    print(f"Example Part 1: {ex1}")

    ex2 = solve_part2(example)
    assert ex2 == 35332647, f"Expected 35332647, got {ex2}"
    print(f"Example Part 2: {ex2}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    text = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
