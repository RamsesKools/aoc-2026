"""Day 4: Perilous Pier.

For a barcode, find the shortest instruction list of length k such that
repeating it produces a string matching every known colour. Output position i
takes instruction[i % k], so all known colours at positions sharing a residue
mod k must agree. '?' matches anything.

Part 1: sum of the minimum for each barcode line.
Part 2: join all lines into one barcode and take its minimum.
"""

import sys
from pathlib import Path

DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"


def is_valid(barcode: str, k: int) -> bool:
    # Each residue class mod k must contain at most one distinct known colour.
    for r in range(k):
        known = set(barcode[r::k])
        known.discard("?")
        if len(known) > 1:
            return False
    return True


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        if is_valid(barcode, k):
            return k
    return n


def part1(lines: list[str]) -> int:
    return sum(min_instructions(line) for line in lines if line)


def part2(lines: list[str]) -> int:
    return min_instructions("".join(line for line in lines if line))


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    lines = path.read_text().splitlines()
    print(f"Part 1: {part1(lines)}")
    print(f"Part 2: {part2(lines)}")


if __name__ == "__main__":
    main()
