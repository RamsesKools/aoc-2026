from collections import deque
from pathlib import Path
import re


def parse_buttons(text: str) -> list[tuple]:
    tokens = re.findall(r"\[([^\]]+)\]", text)
    ops = []
    for tok in tokens:
        if tok == "oct":
            ops.append(("oct",))
        elif tok == "bksp":
            ops.append(("bksp",))
        elif "->" in tok:
            a, b = tok.split("->", 1)
            ops.append(("replace", a, b))
        elif tok.startswith("*"):
            ops.append(("mul", int(tok[1:])))
        elif tok.startswith("/"):
            ops.append(("div", int(tok[1:])))
        elif tok.isdigit():
            ops.append(("append", tok))
        else:
            raise ValueError(f"Unknown button: [{tok}]")
    return ops


def apply_op(val: int, op: tuple) -> int:
    kind = op[0]
    if kind == "append":
        a = op[1]
        return int(a) if val == 0 else int(f"{val}{a}")
    if kind == "mul":
        return val * op[1]
    if kind == "div":
        return val // op[1]
    if kind == "replace":
        _, a, b = op
        return int(str(val).replace(a, b))
    if kind == "oct":
        return int(oct(val)[2:])
    if kind == "bksp":
        return val // 10
    raise ValueError(f"Unknown op: {op}")


def reachable_bfs(ops: list[tuple], max_presses: int = 3, start: int = 0) -> set[int]:
    seen = {start}
    frontier = {start}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for op in ops:
                nxt = apply_op(val, op)
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
    return seen


def reachable_unbounded(ops: list[tuple], max_val: int = 9999, start: int = 0) -> set[int]:
    seen = {start}
    queue = deque([start])
    while queue:
        val = queue.popleft()
        for op in ops:
            nxt = apply_op(val, op)
            if nxt > max_val:
                nxt = val
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def solve_part1(text: str) -> int:
    ops = parse_buttons(text)
    return sum(reachable_bfs(ops, max_presses=3, start=0))


def solve_part2(text: str) -> int:
    ops = parse_buttons(text)
    return sum(reachable_unbounded(ops, max_val=9999, start=0))


def test_examples():
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    expected_nums = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49,
        81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
    }
    ops = parse_buttons(example)
    got1 = reachable_bfs(ops, max_presses=3, start=0)
    assert got1 == expected_nums, f"Part 1 mismatch: {got1 ^ expected_nums}"
    assert sum(got1) == 4268, f"Expected 4268, got {sum(got1)}"

    ans2 = solve_part2(example)
    assert ans2 == 35332647, f"Expected 35332647, got {ans2}"


if __name__ == "__main__":
    test_examples()
    puzzle_input = Path("inputs/day05/puzzle_input.txt").read_text().strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
