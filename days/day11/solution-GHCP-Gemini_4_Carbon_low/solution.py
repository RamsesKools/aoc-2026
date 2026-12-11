from collections import defaultdict
from pathlib import Path


EXAMPLE_PROGRAM = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


def parse_program(text: str):
    instructions = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if " if " in line:
            instr_part, cond_part = line.split(" if ")
            cond_tokens = cond_part.split()
            assert len(cond_tokens) == 3 and cond_tokens[0] == "acc"
            cond_op = cond_tokens[1]
            assert cond_op in ("<", ">")
            cond_val = int(cond_tokens[2])
            cond = (cond_op, cond_val)
        else:
            instr_part = line
            cond = None

        tokens = instr_part.split()
        assert len(tokens) == 5 and tokens[0] == "acc" and tokens[1] == "="
        if tokens[2] == "acc" and tokens[3] == "+":
            op = "add"
            val = int(tokens[4])
        elif tokens[3] == "-" and tokens[4] == "acc":
            op = "sub_from"
            val = int(tokens[2])
        else:
            raise ValueError(f"Unexpected instruction: {line}")

        instructions.append((op, val, cond))
    return instructions


def run_program(instructions, initial_acc: int) -> int:
    acc = initial_acc
    for op, val, cond in instructions:
        if cond is not None:
            cond_op, cond_val = cond
            if cond_op == "<" and not (acc < cond_val):
                continue
            if cond_op == ">" and not (acc > cond_val):
                continue
        if op == "add":
            acc = acc + val
        elif op == "sub_from":
            acc = val - acc
    return acc


def _canonicalize(intervals: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
    events: dict[int, int] = defaultdict(int)
    for left, right, mult in intervals:
        events[left] += mult
        events[right + 1] -= mult

    coords = sorted(pos for pos, delta in events.items() if delta != 0)
    result = []
    cur = 0
    for i in range(len(coords) - 1):
        cur += events[coords[i]]
        if cur > 0:
            result.append((coords[i], coords[i + 1] - 1, cur))
    return result


def count_preimages(instructions, target: int = 2026) -> int:
    # By the reverse triangle inequality, |acc'| >= |acc| - |val| per instruction,
    # so no initial acc outside [-bound, bound] can end up at target.
    bound = abs(target) + sum(abs(val) for _, val, _ in instructions) + 100
    intervals = [(-bound, bound, 1)]

    for op, val, cond in instructions:
        raw_next = []
        for left, right, mult in intervals:
            if cond is None:
                stay = None
                move = (left, right, mult)
            else:
                cond_op, threshold = cond
                if cond_op == "<":
                    if right < threshold:
                        stay, move = None, (left, right, mult)
                    elif left >= threshold:
                        stay, move = (left, right, mult), None
                    else:
                        move = (left, threshold - 1, mult)
                        stay = (threshold, right, mult)
                else:
                    if left > threshold:
                        stay, move = None, (left, right, mult)
                    elif right <= threshold:
                        stay, move = (left, right, mult), None
                    else:
                        stay = (left, threshold, mult)
                        move = (threshold + 1, right, mult)

            if stay is not None:
                raw_next.append(stay)
            if move is not None:
                m_left, m_right, m_mult = move
                if op == "add":
                    raw_next.append((m_left + val, m_right + val, m_mult))
                else:
                    raw_next.append((val - m_right, val - m_left, m_mult))

        intervals = _canonicalize(raw_next)

    for left, right, mult in intervals:
        if left <= target <= right:
            return mult
    return 0


def solve_part1(text: str) -> int:
    instructions = parse_program(text)
    return run_program(instructions, 2026)


def solve_part2(text: str) -> int:
    instructions = parse_program(text)
    return count_preimages(instructions, 2026)


def main():
    assert solve_part1(EXAMPLE_PROGRAM) == 3545
    assert solve_part2(EXAMPLE_PROGRAM) == 40

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
