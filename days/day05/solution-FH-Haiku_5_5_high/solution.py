import re
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
MAX_VALUE = 9999  # Part Two: at most four digits on screen


def parse_button(token: str):
    if token == "oct":
        return lambda v: int(format(v, "o"))
    if token == "bksp":
        return lambda v: v // 10
    if token.startswith("*"):
        a = int(token[1:])
        return lambda v: v * a
    if token.startswith("/"):
        a = int(token[1:])
        return lambda v: v // a
    if "->" in token:
        src, dst = token.split("->")
        return lambda v: int(str(v).replace(src, dst))
    digit = token

    def append(v):
        return int(digit) if v == 0 else int(str(v) + digit)

    return append


def parse_buttons(text: str):
    return [parse_button(t.strip()) for t in re.findall(r"\[(.*?)\]", text)]


def reachable(buttons, max_presses: int | None, limit: int | None) -> set[int]:
    """BFS from 0. Presses producing a value above `limit` do nothing."""
    seen = {0}
    frontier = {0}
    steps = 0
    while frontier and (max_presses is None or steps < max_presses):
        nxt = set()
        for v in frontier:
            for f in buttons:
                w = f(v)
                if limit is not None and w > limit:
                    w = v  # button does nothing
                nxt.add(w)
        frontier = nxt - seen
        seen |= nxt
        steps += 1
    return seen


def solve_part1(text: str) -> int:
    return sum(reachable(parse_buttons(text), 3, None))


def solve_part2(text: str) -> int:
    return sum(reachable(parse_buttons(text), None, MAX_VALUE))


if __name__ == "__main__":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve_part1(example) == 4268, solve_part1(example)
    assert solve_part2(example) == 35332647, solve_part2(example)
    print("examples ok")
    text = INPUT.read_text()
    print("part 1:", solve_part1(text))
    print("part 2:", solve_part2(text))
