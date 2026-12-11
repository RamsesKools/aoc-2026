from pathlib import Path
import re

LINE = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?"
)


def parse(program: str):
    instructions = []
    for line in program.splitlines():
        line = line.strip()
        if not line:
            continue
        match = LINE.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction: {line}")
        add, subtract_from, operator, threshold = match.groups()
        if add is not None:
            operation = (1, int(add))  # acc becomes acc + add
        else:
            operation = (-1, int(subtract_from))  # acc becomes value - acc
        instructions.append((operation, operator, int(threshold) if threshold else None))
    return instructions


def run(program: str, initial: int = 2026) -> int:
    acc = initial
    for (sign, offset), operator, threshold in parse(program):
        if operator and not (acc < threshold if operator == "<" else acc > threshold):
            continue
        acc = sign * acc + offset
    return acc


def _intersect(interval, lower=None, upper=None):
    lo, hi = interval
    if lower is not None and (lo is None or lower > lo):
        lo = lower
    if upper is not None and (hi is None or upper < hi):
        hi = upper
    if lo is not None and hi is not None and lo > hi:
        return None
    return lo, hi


def _merge(intervals):
    intervals.sort(key=lambda item: (item[0] is not None, item[0] or 0))
    merged = []
    for lo, hi in intervals:
        if merged:
            prev_lo, prev_hi = merged[-1]
            if prev_hi is None or lo is None or lo <= prev_hi + 1:
                merged[-1] = (prev_lo, None if prev_hi is None or hi is None else max(prev_hi, hi))
                continue
        merged.append((lo, hi))
    return merged


def inverse_intervals(program: str, target: int = 2026):
    """Return all accumulator values that eventually produce target."""
    intervals = [(target, target)]
    for (sign, offset), operator, threshold in reversed(parse(program)):
        previous = []
        for lo, hi in intervals:
            if operator is None:
                if sign == 1:
                    previous.append((None if lo is None else lo - offset,
                                     None if hi is None else hi - offset))
                else:
                    previous.append((None if hi is None else offset - hi,
                                     None if lo is None else offset - lo))
                continue

            # Inputs on which the operation ran, obtained by inverting its output.
            if sign == 1:
                fired = (None if lo is None else lo - offset,
                         None if hi is None else hi - offset)
            else:
                fired = (None if hi is None else offset - hi,
                         None if lo is None else offset - lo)
            if operator == "<":
                fired = _intersect(fired, upper=threshold - 1)
                bypass = _intersect((lo, hi), lower=threshold)
            else:
                fired = _intersect(fired, lower=threshold + 1)
                bypass = _intersect((lo, hi), upper=threshold)
            if fired is not None:
                previous.append(fired)
            if bypass is not None:
                previous.append(bypass)
        intervals = _merge(previous)
    return intervals


def count_inputs(program: str, target: int = 2026) -> int:
    intervals = inverse_intervals(program, target)
    if any(lo is None or hi is None for lo, hi in intervals):
        raise ValueError("The target has infinitely many preimages")
    return sum(hi - lo + 1 for lo, hi in intervals)


EXAMPLE = """\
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
acc = acc + -359"""

EXAMPLE_ANSWERS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442,
    447, 448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471,
    472, 477, 478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]

if __name__ == "__main__":
    assert run(EXAMPLE) == 3545
    assert inverse_intervals(EXAMPLE) == [(412, 412), (415, 416), (421, 424), (429, 430), (433, 433), (438, 438), (441, 442), (447, 450), (455, 456), (459, 460), (463, 464), (469, 472), (477, 478), (481, 481), (486, 486), (489, 490), (495, 498), (503, 504), (507, 507)]
    assert count_inputs(EXAMPLE) == 40
    puzzle = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
    program = puzzle.read_text()
    print(count_inputs(program))
