"""Day 2: Fulminating Farmland.

Part One: total distance for the given program.
Part Two: rearrange the program so that at each step the robot takes the
instruction causing the FURTHEST move (greedy by distance, breaking ties by
the natural distance order).
"""
from heapq import heappush, heappop
from pathlib import Path
from collections import Counter

PATTERN = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(PATTERN)}


def total_distance(program: str) -> int:
    residue = 0  # pos mod 6, starts at red = 0
    total = 0
    for c in program:
        target = COLOR_INDEX[c]
        delta = (target - residue) % 6
        if delta == 0:
            delta = 6
        total += delta
        residue = (residue + delta) % 6
    return total


def rearranged_distance(program: str) -> int:
    counts = Counter(COLOR_INDEX[c] for c in program)
    residue = 0
    total = 0
    # min-heap of (-distance, color_index) so the largest distance pops first
    heap = []
    for c in PATTERN:
        idx = COLOR_INDEX[c]
        if counts[idx] > 0:
            heappush(heap, (0, idx))  # placeholder; recompute distance each step
    # We must recompute distance from current residue, so heap key can't be fixed.
    # Simpler: at each step, scan the 6 colors and pick the available one with max distance.
    remaining = dict(counts)
    for _ in range(len(program)):
        best = None
        for c in PATTERN:
            idx = COLOR_INDEX[c]
            if remaining.get(idx, 0) <= 0:
                continue
            delta = (idx - residue) % 6
            if delta == 0:
                delta = 6
            if best is None or delta > best[0]:
                best = (delta, idx)
        delta, idx = best
        remaining[idx] = remaining.get(idx,0) - 1
        total += delta
        residue = (residue + delta) % 6
    return total


def main() -> None:
    base = Path(__file__).resolve().parents[3]
    inp = base / "inputs" / "day02" / "puzzle_input.txt"
    program = inp.read_text().strip()
    print("part1:", total_distance(program))
    print("part2:", rearranged_distance(program))


if __name__ == "__main__":
    main()
