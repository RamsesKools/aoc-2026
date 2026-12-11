from pathlib import Path


def press(value: int, button: str) -> int:
    op = button.strip("[]")
    if op == "oct":
        return int(format(value, "o"))
    if op == "bksp":
        return value // 10
    if "->" in op:
        old, new = op.split("->")
        return int(str(value).replace(old, new) or "0")
    if op.startswith("*"):
        return value * int(op[1:])
    if op.startswith("/"):
        return value // int(op[1:])
    return int(str(value) + op)


def reachable(buttons: list[str], presses: int) -> set[int]:
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons} - seen
        seen |= frontier
    return seen


def reachable_on_screen(buttons: list[str], limit: int = 9999) -> set[int]:
    seen = {0}
    todo = [0]
    while todo:
        value = todo.pop()
        for button in buttons:
            result = press(value, button)
            # A press that would overflow the screen does nothing.
            if result <= limit and result not in seen:
                seen.add(result)
                todo.append(result)
    return seen


def part2(text: str) -> int:
    return sum(reachable_on_screen(text.split()))


def part1(text: str) -> int:
    return sum(reachable(text.split(), 3))


if __name__ == "__main__":
    example = reachable("[9] [*9] [/2] [1->9] [oct] [bksp]".split(), 3)
    expected = {0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999}
    assert example == expected, example ^ expected
    assert sum(example) == 4268
    assert sum(reachable_on_screen("[9] [*9] [/2] [1->9] [oct] [bksp]".split())) == 35332647
    root = Path(__file__).resolve().parents[3]
    puzzle = (root / "inputs/day05/puzzle_input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
