from collections import Counter
from pathlib import Path
import sys


def solve(text: str, part: int = 1) -> int:
    ids = [int(line) for line in text.splitlines() if line.strip()]
    counts = Counter(ids)
    selected = counts.most_common(3) if part == 1 else counts.most_common()[-3:]
    if len(selected) < 3:
        raise ValueError("need at least three distinct IDs")
    product = 1
    for value, _count in selected:
        product *= value
    return product


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] not in {"1", "2"} else Path("inputs/day01/puzzle_input.txt")
    part = int(sys.argv[2]) if len(sys.argv) > 2 else (int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] in {"1", "2"} else 1)
    print(solve(path.read_text(), part))
