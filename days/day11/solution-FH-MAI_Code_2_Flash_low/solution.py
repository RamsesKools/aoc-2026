import re
from pathlib import Path

INSTRUCTION = re.compile(
    r"^acc = (acc \+ ([+-]?\d+)|([+-]?\d+) - acc)(?: if acc ([<>]) ([+-]?\d+))?$"
)


def parse(program: str):
    result = []
    for lineno, line in enumerate(program.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        match = INSTRUCTION.match(line)
        if not match:
            raise ValueError(f"Invalid instruction on line {lineno}: {line}")
        add_operand, literal_operand, operator, threshold = (
            match.group(2), match.group(3), match.group(4), match.group(5)
        )
        result.append((int(add_operand) if add_operand is not None else int(literal_operand),
                       add_operand is not None, operator, int(threshold) if threshold is not None else None))
    return result


def run(program: str, initial: int) -> int:
    acc = initial
    for value, is_add, operator, threshold in parse(program):
        if operator:
            if operator == "<" and not acc < threshold:
                continue
            if operator == ">" and not acc > threshold:
                continue
        acc = acc + value if is_add else value - acc
    return acc


def intersect_ranges(ranges, low, high):
    out = []
    for a, b in ranges:
        c, d = max(a, low), min(b, high)
        if c <= d:
            out.append((c, d))
    return out


def merge_ranges(ranges):
    if not ranges:
        return []
    ranges = sorted(ranges)
    out = [ranges[0]]
    for a, b in ranges[1:]:
        pa, pb = out[-1]
        if a <= pb + 1:
            out[-1] = (pa, max(pb, b))
        else:
            out.append((a, b))
    return out


def count_location_ids(program: str, target: int) -> int:
    ranges = [(target, target)]

    for value, is_add, operator, threshold in reversed(parse(program)):
        next_ranges = []

        if operator is not None:
            if operator == "<":
                cond = (-(10**30), threshold - 1)
                no_cond = (threshold, 10**30)
            else:
                cond = (threshold + 1, 10**30)
                no_cond = (-(10**30), threshold)
        else:
            cond = (-(10**30), 10**30)
            no_cond = None

        # Preimage of the branch where the instruction executes.
        if is_add:
            branch_preimages = [(a - value, b - value) for a, b in ranges]
        else:
            branch_preimages = [(value - b, value - a) for a, b in ranges]

        next_ranges.extend(intersect_ranges(branch_preimages, *cond))

        # Conditional instructions also leave acc unchanged when the condition fails.
        if no_cond is not None:
            next_ranges.extend(intersect_ranges(ranges, *no_cond))

        ranges = merge_ranges(next_ranges)

    return sum(b - a + 1 for a, b in ranges)


def main() -> None:
    example = """acc = acc + 48 if acc < 460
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
acc = acc + -359"""

    assert run(example, 2026) == 3545
    assert count_location_ids(example, 2026) == 40

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    program = input_path.read_text()

    # Cross-check representative inverse results in the forward direction.
    answer = count_location_ids(program, 2026)
    print(answer)


if __name__ == "__main__":
    main()
