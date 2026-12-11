import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solution import parse_line  # noqa: E402

INF = 10**40
TARGET = 2026


def merge(intervals):
    intervals = sorted((lo, hi) for lo, hi in intervals if lo <= hi)
    out = []
    for lo, hi in intervals:
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def intersect(intervals, lo, hi):
    return [(max(a, lo), min(b, hi)) for a, b in intervals if max(a, lo) <= min(b, hi)]


def preimage(S, kind, x):
    # Set of acc values v such that f(v) lies in S, where f is the instruction op.
    if kind == "add":  # f(v) = v + x
        return [(lo - x, hi - x) for lo, hi in S]
    # kind == "sub": f(v) = x - v  -> v in [x - hi, x - lo]
    return [(x - hi, x - lo) for lo, hi in S]


def solve(program: list[str], target: int):
    # S = set of acc values *before* the current instruction that lead to `target`
    # at the end of the program. Walk backwards from the last instruction.
    S = [(target, target)]
    for raw in reversed(program):
        if not raw.strip():
            continue
        kind, x, cond = parse_line(raw)
        if cond is None:
            S = merge(preimage(S, kind, x))
            # unconditional: every acc value is taken, so S becomes the preimage only
            continue
        op, y = cond
        if op == "<":
            r_true = (-INF, y - 1)
            r_false = (y, INF)
        else:
            r_true = (y + 1, INF)
            r_false = (-INF, y)
        not_taken = intersect(S, *r_false)
        taken = intersect(preimage(S, kind, x), *r_true)
        S = merge(not_taken + taken)
    return S


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    program = path.read_text().splitlines()
    S = solve(program, TARGET)
    print(sum(hi - lo + 1 for lo, hi in S))
    print(f"(intervals: {len(S)})", file=sys.stderr)


if __name__ == "__main__":
    main()
