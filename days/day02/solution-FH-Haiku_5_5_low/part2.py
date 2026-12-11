from collections import Counter
from pathlib import Path
import sys

from solution import COLORS, distance_for


def run_rearranged(program: str) -> int:
    counts = Counter(program)
    pos = 0
    total = 0
    for _ in range(len(program)):
        best = max((c for c in COLORS if counts[c] > 0),
                   key=lambda c: distance_for(pos, c))
        counts[best] -= 1
        d = distance_for(pos, best)
        total += d
        pos += d
    return total


def main() -> None:
    if len(sys.argv) > 1:
        print(run_rearranged(sys.argv[1]))
        return
    path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    print(run_rearranged(path.read_text().strip()))


if __name__ == "__main__":
    main()
