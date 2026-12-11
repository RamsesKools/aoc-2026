from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"


def parse(text):
    program = []
    for line in text.splitlines():
        if not line.strip():
            continue
        assignment, _, condition = line.partition(" if ")
        left, op, right = assignment.removeprefix("acc = ").split()
        if (left, op) == ("acc", "+"):
            sign, offset = 1, int(right)
        elif (op, right) == ("-", "acc"):
            sign, offset = -1, int(left)
        else:
            raise ValueError(line)
        comparison, threshold = None, None
        if condition:
            register, comparison, value = condition.split()
            if register != "acc" or comparison not in ("<", ">"):
                raise ValueError(line)
            threshold = int(value)
        program.append((sign, offset, comparison, threshold))
    return program


def run(program, acc):
    for sign, offset, comparison, threshold in program:
        if comparison == "<" and acc >= threshold:
            continue
        if comparison == ">" and acc <= threshold:
            continue
        acc = sign * acc + offset
    return acc


def preimages(program, target):
    """Return disjoint inclusive integer intervals mapping to target."""
    intervals = [(target, target)]
    for sign, offset, comparison, threshold in reversed(program):
        candidates = []
        for lo, hi in intervals:
            # Invert the assignment, then retain only values that execute it.
            if sign == 1:
                a, b = lo - offset, hi - offset
            else:
                a, b = offset - hi, offset - lo
            if comparison == "<":
                b = min(b, threshold - 1)
                candidates.append((max(lo, threshold), hi))
            elif comparison == ">":
                a = max(a, threshold + 1)
                candidates.append((lo, min(hi, threshold)))
            if a <= b:
                candidates.append((a, b))

        intervals = []
        for lo, hi in sorted(candidates):
            if lo > hi:
                continue
            if intervals and lo <= intervals[-1][1] + 1:
                start, end = intervals[-1]
                intervals[-1] = (start, max(end, hi))
            else:
                intervals.append((lo, hi))
    return intervals


if __name__ == "__main__":
    program = parse(INPUT.read_text())
    print(run(program, 2026))
    print(sum(hi - lo + 1 for lo, hi in preimages(program, 2026)))
