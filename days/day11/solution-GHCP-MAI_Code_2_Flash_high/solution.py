import re
from pathlib import Path


ADD = re.compile(r"^acc = acc ([+-]) (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUBTRACT = re.compile(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$" )


def execute(program: str, accumulator: int) -> int:
    for line in program.splitlines():
        line = line.strip()
        if not line:
            continue

        match = ADD.fullmatch(line)
        if match:
            sign, value, comparison, threshold = match.groups()
            threshold = int(threshold) if threshold is not None else None
            if comparison == "<" and not accumulator < threshold:
                continue
            if comparison == ">" and not accumulator > threshold:
                continue
            accumulator += int(value) if sign == "+" else -int(value)
            continue

        match = SUBTRACT.fullmatch(line)
        if match:
            value, comparison, threshold = match.groups()
            threshold = int(threshold) if threshold is not None else None
            if comparison == "<" and not accumulator < threshold:
                continue
            if comparison == ">" and not accumulator > threshold:
                continue
            accumulator = int(value) - accumulator
            continue

        raise ValueError(f"Invalid instruction: {line}")

    return accumulator


def intersect(lo: int | None, hi: int | None,
             other_lo: int | None, other_hi: int | None) -> tuple[int | None, int | None]:
    result_lo = lo if other_lo is None else other_lo if lo is None else max(lo, other_lo)
    result_hi = hi if other_hi is None else other_hi if hi is None else min(hi, other_hi)
    if result_lo is not None and result_hi is not None and result_lo > result_hi:
        return (0, -1)
    return (result_lo, result_hi)


def split_interval(lo: int | None, hi: int | None,
                  slope: int, intercept: int,
                  comparison: str, threshold: int
                  ) -> tuple[tuple[int | None, int | None],
                             tuple[int | None, int | None]]:
    if slope == 1:
        if comparison == "<":
            true_hi = threshold - intercept - 1
            false_lo = threshold - intercept
            true_interval = intersect(lo, hi, None, true_hi)
            false_interval = intersect(lo, hi, false_lo, None)
        else:
            true_lo = threshold - intercept + 1
            false_hi = threshold - intercept
            true_interval = intersect(lo, hi, true_lo, None)
            false_interval = intersect(lo, hi, None, false_hi)
    else:
        if comparison == "<":
            true_lo = intercept - threshold + 1
            false_hi = intercept - threshold
            true_interval = intersect(lo, hi, true_lo, None)
            false_interval = intersect(lo, hi, None, false_hi)
        else:
            true_hi = intercept - threshold - 1
            false_lo = intercept - threshold
            true_interval = intersect(lo, hi, None, true_hi)
            false_interval = intersect(lo, hi, false_lo, None)

    return true_interval, false_interval


def merge_pieces(pieces):
    merged = []
    for piece in sorted(pieces, key=lambda p: (-(p[2] is None), p[2] if p[2] is not None else 0,
                                                -(p[3] is None), p[3] if p[3] is not None else 0)):
        slope, intercept, lo, hi = piece
        if lo is not None and hi is not None and lo > hi:
            continue

        if merged:
            prev_slope, prev_intercept, prev_lo, prev_hi = merged[-1]
            if slope == prev_slope and intercept == prev_intercept:
                overlaps = ((prev_lo is None or lo is None) or
                            (prev_hi is None or lo is None) or
                            (prev_lo is None or prev_hi is None) or
                            lo <= prev_hi + 1)
                if overlaps:
                    new_lo = None if prev_lo is None or lo is None else min(prev_lo, lo)
                    new_hi = None if prev_hi is None or hi is None else max(prev_hi, hi)
                    merged[-1] = (slope, intercept, new_lo, new_hi)
                    continue
        merged.append(piece)
    return merged


def preimage_locations(program: str) -> list[int]:
    # Each piece is (slope, intercept, lower x bound, upper x bound).
    pieces = [(1, 0, None, None)]

    for line in program.splitlines():
        line = line.strip()
        if not line:
            continue

        match = ADD.fullmatch(line)
        if match:
            sign, value, comparison, threshold = match.groups()
            value = int(value)
            threshold = int(threshold) if threshold is not None else None
            delta = value if sign == "+" else -value

            next_pieces = []
            for slope, intercept, lo, hi in pieces:
                if comparison is not None:
                    true_piece, false_piece = split_interval(
                        lo, hi, slope, intercept, comparison, threshold
                    )
                    if true_piece[0] is not None or true_piece[1] is not None:
                        if not (true_piece[0] is not None and true_piece[1] is not None
                                and true_piece[0] > true_piece[1]):
                            next_pieces.append((slope, intercept + delta,
                                                true_piece[0], true_piece[1]))
                    if false_piece[0] is not None or false_piece[1] is not None:
                        if not (false_piece[0] is not None and false_piece[1] is not None
                                and false_piece[0] > false_piece[1]):
                            next_pieces.append((slope, intercept, false_piece[0], false_piece[1]))
                else:
                    next_pieces.append((slope, intercept + delta, lo, hi))
            pieces = merge_pieces(next_pieces)
            continue

        match = SUBTRACT.fullmatch(line)
        if match:
            value, comparison, threshold = match.groups()
            value = int(value)
            threshold = int(threshold) if threshold is not None else None

            next_pieces = []
            for slope, intercept, lo, hi in pieces:
                if comparison is not None:
                    true_piece, false_piece = split_interval(
                        lo, hi, slope, intercept, comparison, threshold
                    )
                    if not (true_piece[0] is not None and true_piece[1] is not None
                            and true_piece[0] > true_piece[1]):
                        next_pieces.append((-slope, value - intercept,
                                            true_piece[0], true_piece[1]))
                    if not (false_piece[0] is not None and false_piece[1] is not None
                            and false_piece[0] > false_piece[1]):
                        next_pieces.append((slope, intercept,
                                            false_piece[0], false_piece[1]))
                else:
                    next_pieces.append((-slope, value - intercept, lo, hi))
            pieces = merge_pieces(next_pieces)
            continue

        raise ValueError(f"Invalid instruction: {line}")

    locations = set()
    for slope, intercept, lo, hi in pieces:
        if slope == 1:
            x = 2026 - intercept
        else:
            x = intercept - 2026
        if (lo is None or x >= lo) and (hi is None or x <= hi):
            locations.add(x)
    return sorted(locations)


def reverse_merge(intervals):
    merged = []
    valid = []
    for lo, hi in intervals:
        if lo is not None and hi is not None and lo > hi:
            continue
        valid.append((lo, hi))

    for lo, hi in sorted(valid, key=lambda p: (p[0] is None, p[0] if p[0] is not None else 0,
                                                p[1] is None, p[1] if p[1] is not None else 0)):
        if not merged:
            merged.append([lo, hi])
            continue

        prev_lo, prev_hi = merged[-1]
        touches = prev_hi is None or lo is None or lo <= prev_hi + 1
        if touches:
            new_lo = None if prev_lo is None or lo is None else min(prev_lo, lo)
            new_hi = None if prev_hi is None or hi is None else max(prev_hi, hi)
            merged[-1] = [new_lo, new_hi]
        else:
            merged.append([lo, hi])
    return [(lo, hi) for lo, hi in merged]


def shift_interval(lo: int | None, hi: int | None, delta: int
                   ) -> tuple[int | None, int | None]:
    return (None if lo is None else lo - delta,
            None if hi is None else hi - delta)


def reverse_preimage_locations(program: str, target: int = 2026, count_only: bool = False):
    intervals = [(target, target)]

    lines = [line.strip() for line in program.splitlines() if line.strip()]
    for line in reversed(lines):
        match = ADD.fullmatch(line)
        if match:
            sign, value, comparison, threshold = match.groups()
            value = int(value)
            delta = value if sign == '+' else -value
            threshold = int(threshold) if threshold is not None else None

            previous = []
            for lo, hi in intervals:
                if comparison is None:
                    previous.append(shift_interval(lo, hi, delta))
                    continue

                if comparison == '<':
                    false_interval = intersect(lo, hi, threshold, None)
                else:
                    false_interval = intersect(lo, hi, None, threshold)
                if not (false_interval[0] is not None and false_interval[1] is not None
                        and false_interval[0] > false_interval[1]):
                    previous.append(false_interval)

                if comparison == '<':
                    true_after = intersect(lo, hi, None, threshold + delta - 1)
                else:
                    true_after = intersect(lo, hi, threshold + delta + 1, None)
                if not (true_after[0] is not None and true_after[1] is not None
                        and true_after[0] > true_after[1]):
                    previous.append(shift_interval(true_after[0], true_after[1], delta))

            intervals = reverse_merge(previous)
            continue

        match = SUBTRACT.fullmatch(line)
        if match:
            value, comparison, threshold = match.groups()
            value = int(value)
            threshold = int(threshold) if threshold is not None else None

            previous = []
            for lo, hi in intervals:
                if comparison is None:
                    previous.append((value - hi if hi is not None else None,
                                     value - lo if lo is not None else None))
                    continue

                if comparison == '<':
                    false_interval = intersect(lo, hi, threshold, None)
                    true_after = intersect(lo, hi, value - threshold + 1, None)
                else:
                    false_interval = intersect(lo, hi, None, threshold)
                    true_after = intersect(lo, hi, None, value - threshold - 1)

                if not (false_interval[0] is not None and false_interval[1] is not None
                        and false_interval[0] > false_interval[1]):
                    previous.append(false_interval)

                if not (true_after[0] is not None and true_after[1] is not None
                        and true_after[0] > true_after[1]):
                    true_lo = value - true_after[1] if true_after[1] is not None else None
                    true_hi = value - true_after[0] if true_after[0] is not None else None
                    previous.append((true_lo, true_hi))

            intervals = reverse_merge(previous)
            continue

        raise ValueError(f"Invalid instruction: {line}")

    if any(lo is None or hi is None for lo, hi in intervals):
        raise ValueError("Location IDs are unbounded")

    if count_only:
        return sum(hi - lo + 1 for lo, hi in intervals)

    locations = set()
    for lo, hi in intervals:
        locations.update(range(lo, hi + 1))
    return sorted(locations)


def main() -> None:
    example = """\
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

    example_locations = preimage_locations(example)
    assert len(example_locations) == 40
    assert reverse_preimage_locations(example) == example_locations
    assert example_locations == [412, 415, 416, 421, 422, 423, 424, 429, 430, 433,
                                 438, 441, 442, 447, 448, 449, 450, 455, 456, 459,
                                 460, 463, 464, 469, 470, 471, 472, 477, 478, 481,
                                 486, 489, 490, 495, 496, 497, 498, 503, 504, 507]

    input_path = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
    program = input_path.read_text()

    print("Part 1:", execute(program, 2026))
    print("Part 2:", reverse_preimage_locations(program, count_only=True))


if __name__ == "__main__":
    main()
