import re
from pathlib import Path

INSTRUCTION = re.compile(
    r"^acc = (?:acc \+ ([+-]?\d+)|([+-]?\d+) - acc)"
    r"(?: if acc ([<>]) ([+-]?\d+))?$"
)

Interval = tuple[int | None, int | None]
EMPTY = (1, 0)


def execute(program: str, initial_acc: int) -> int:
    acc = initial_acc
    for line_number, raw_line in enumerate(program.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        match = INSTRUCTION.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid instruction on line {line_number}: {line}")
        add_value, subtract_value, operator, threshold = match.groups()
        if operator is not None:
            threshold = int(threshold)
            if operator == "<" and not acc < threshold:
                continue
            if operator == ">" and not acc > threshold:
                continue
        if add_value is not None:
            acc += int(add_value)
        else:
            acc = int(subtract_value) - acc
    return acc


def intersect(a: Interval, b: Interval) -> Interval:
    lo = max(x for x in (a[0], b[0]) if x is not None) if any(x is not None for x in (a[0], b[0])) else None
    hi = min(x for x in (a[1], b[1]) if x is not None) if any(x is not None for x in (a[1], b[1])) else None
    if lo is not None and hi is not None and lo > hi:
        return EMPTY
    return (lo, hi)


def is_empty(interval: Interval) -> bool:
    return interval == EMPTY


def condition_interval(operator: str, threshold: int) -> Interval:
    return (None, threshold - 1) if operator == "<" else (threshold + 1, None)


def union_intervals(intervals: list[Interval]) -> list[Interval]:
    intervals = [i for i in intervals if not is_empty(i)]
    intervals.sort(key=lambda i: (-1 if i[0] is None else i[0]))

    merged: list[Interval] = []
    for lo, hi in intervals:
        if not merged:
            merged.append((lo, hi))
            continue
        plo, phi = merged[-1]
        if plo is None:
            if phi is not None:
                if lo is not None and lo > phi + 1:
                    merged.append((lo, hi))
                else:
                    merged[-1] = (plo, max(phi, hi) if hi is not None else None)
            else:
                merged[-1] = (plo, None)
            continue
        if lo is not None and phi is not None and lo > phi + 1:
            merged.append((lo, hi))
        else:
            new_lo = plo
            new_hi = None if phi is None or hi is None else max(phi, hi)
            merged[-1] = (new_lo, new_hi)
    return merged


def inverse_execute(program: str, target: int) -> list[Interval]:
    locations: list[Interval] = [(target, target)]

    for line in reversed([line.strip() for line in program.splitlines() if line.strip()]):
        match = INSTRUCTION.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid instruction: {line}")
        add_value, subtract_value, operator, threshold = match.groups()

        preimages: list[Interval] = []
        for lo, hi in locations:
            if lo is None or hi is None:
                raise RuntimeError("Unexpected unbounded target set")

            if operator is None:
                if add_value is not None:
                    add = int(add_value)
                    preimages.append((lo - add, hi - add))
                else:
                    constant = int(subtract_value)
                    preimages.append((constant - hi, constant - lo))
                continue

            threshold = int(threshold)
            condition = condition_interval(operator, threshold)

            # Branch taken: map the target set back through the instruction,
            # then require the pre-instruction accumulator to satisfy the condition.
            if add_value is not None:
                add = int(add_value)
                branch = [(lo - add, hi - add)]
            else:
                constant = int(subtract_value)
                branch = [(constant - hi, constant - lo)]
            for branch_interval in branch:
                part = intersect(branch_interval, condition)
                if not is_empty(part):
                    preimages.append(part)

            # Branch not taken: the condition is false and the value is unchanged.
            no_condition = (
                (threshold, None) if operator == "<" else (None, threshold)
            )
            part = intersect((lo, hi), no_condition)
            if not is_empty(part):
                preimages.append(part)

        locations = union_intervals(preimages)

    return locations


def interval_cardinality(interval: Interval) -> int:
    lo, hi = interval
    if lo is None or hi is None:
        raise RuntimeError("The location-ID preimage is unbounded")
    return hi - lo + 1


def main() -> None:
    example = """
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

    assert execute(example, 2026) == 3545
    example_locations = inverse_execute(example, 2026)
    example_count = sum(interval_cardinality(i) for i in example_locations)
    assert example_count == 40, (example_count, example_locations)

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    locations = inverse_execute(input_path.read_text(), 2026)
    answer = sum(interval_cardinality(i) for i in locations)
    print(answer)


if __name__ == "__main__":
    main()
