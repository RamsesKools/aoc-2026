"""Day 11: Sprawling Warehouse.

Single-register accumulator program. Item number 2026 -> location ID.
"""
import re
from pathlib import Path

# acc = acc + X  |  acc = X - acc, each optionally suffixed with
# " if acc < Y" or " if acc > Y".
LINE_RE = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc (<|>) (-?\d+))?$"
)


def run(program: str, start: int) -> int:
    acc = start
    for raw in program.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        m = LINE_RE.match(raw)
        if not m:
            raise ValueError(f"Unrecognized instruction: {raw!r}")

        add_x, sub_x, cond_op, cond_y = m.groups()
        cond_ok = True
        if cond_op:
            y = int(cond_y)
            if cond_op == "<":
                cond_ok = acc < y
            else:
                cond_ok = acc > y

        if not cond_ok:
            continue

        if add_x is not None:
            acc = acc + int(add_x)
        else:
            acc = int(sub_x) - acc
    return acc


def parse(program: str):
    """Return a list of (op, x, cond_op, cond_y) tuples."""
    instr = []
    for raw in program.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        m = LINE_RE.match(raw)
        if not m:
            raise ValueError(f"Unrecognized instruction: {raw!r}")
        add_x, sub_x, cond_op, cond_y = m.groups()
        op = "add" if add_x is not None else "sub"
        x = int(add_x if add_x is not None else sub_x)
        instr.append(
            (op, x, cond_op, None if cond_y is None else int(cond_y))
        )
    return instr


# --- Part Two: reverse preimage over disjoint integer intervals ---

def _shift(intervals, d):
    return [(lo + d, hi + d) for lo, hi in intervals]


def _reflect(intervals, x):
    # output = x - input  ->  input = x - output
    return [(x - hi, x - lo) for lo, hi in intervals]


def _clip_hi(intervals, c):
    return [(lo, min(hi, c)) for lo, hi in intervals if lo <= c]


def _clip_lo(intervals, c):
    return [(max(lo, c), hi) for lo, hi in intervals if hi >= c]


def _merge(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [list(intervals[0])]
    for lo, hi in intervals[1:]:
        last = merged[-1]
        if lo <= last[1] + 1:
            last[1] = max(last[1], hi)
        else:
            merged.append([lo, hi])
    return [(lo, hi) for lo, hi in merged]


def _preimage(intervals, op, x, cond_op, cond_y):
    """Set of input values that map (after this instruction) into `intervals`."""
    if op == "add":
        inv = _shift(intervals, -x)
    else:
        inv = _reflect(intervals, x)

    if cond_op is None:
        return inv
    if cond_op == "<":
        # apply when input < cond_y; skip (acc unchanged) otherwise.
        apply_part = _clip_hi(inv, cond_y - 1)
        skip_part = _clip_lo(intervals, cond_y)
    else:  # ">"
        apply_part = _clip_lo(inv, cond_y + 1)
        skip_part = _clip_hi(intervals, cond_y)
    return _merge(apply_part + skip_part)


def count_locations(program: str, target: int) -> int:
    instr = parse(program)
    good = [(target, target)]  # acc values that must be present to reach target
    for op, x, cond_op, cond_y in reversed(instr):
        good = _preimage(good, op, x, cond_op, cond_y)
        if not good:
            return 0
    return sum(hi - lo + 1 for lo, hi in good)


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    program = input_path.read_text()
    print(run(program, 2026))
    print(count_locations(program, 2026))


if __name__ == "__main__":
    main()
