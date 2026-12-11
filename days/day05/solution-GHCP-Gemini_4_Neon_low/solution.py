from pathlib import Path
import re


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", text)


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
    # [A] append
    if val == 0:
        return int(btn)
    return int(f"{val}{btn}")


def reachable_in_presses(buttons: list[str], max_presses: int) -> set[int]:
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
    return reachable


def reachable_all(buttons: list[str], max_val: int = 9999) -> set[int]:
    reachable = {0}
    frontier = {0}
    while frontier:
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn)
                if nxt <= max_val and nxt not in reachable:
                    reachable.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return reachable


def part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_in_presses(buttons, 3))


def part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_all(buttons, 9999))


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert part1(example) == 4268, f"Expected 4268, got {part1(example)}"
    assert part2(example) == 35332647, f"Expected 35332647, got {part2(example)}"

    input_path = Path("inputs/day05/puzzle_input.txt")
    text = input_path.read_text().strip()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")


if __name__ == "__main__":
    main()
