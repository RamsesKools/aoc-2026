from pathlib import Path
import re


def apply(button: str, value: int) -> int:
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        old, new = button.split("->")
        return int(str(value).replace(old, new))
    return int(str(value) + button)


def solve(text: str) -> int:
    buttons = re.findall(r"\[([^\]]+)\]", text)
    reachable = {0}
    frontier = {0}
    for _ in range(3):
        frontier = {
            apply(button, value) for value in frontier for button in buttons
        } - reachable
        reachable.update(frontier)
    return sum(reachable)


def solve_part2(text: str) -> int:
    buttons = re.findall(r"\[([^\]]+)\]", text)
    reachable = {0}
    frontier = {0}
    while frontier:
        next_values = {
            apply(button, value) for value in frontier for button in buttons
        }
        frontier = {value for value in next_values if value <= 9999} - reachable
        reachable.update(frontier)
    return sum(reachable)


if __name__ == "__main__":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve(example) == 4268
    assert solve_part2(example) == 35332647
    puzzle = Path("inputs/day05/puzzle_input.txt").read_text()
    print("Part 1:", solve(puzzle))
    print("Part 2:", solve_part2(puzzle))
