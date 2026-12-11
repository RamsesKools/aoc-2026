from pathlib import Path
import sys


COLORS = "roygbv"
POSITIONS = {color: index for index, color in enumerate(COLORS)}


def travel_distance(program: str) -> int:
    position = 0
    distance = 0
    for color in program.strip():
        target = POSITIONS[color]
        distance += (target - position) % len(COLORS) or len(COLORS)
        position = target
    return distance


def rearrange_greedily(program: str) -> str:
    counts = [0] * len(COLORS)
    for color in program.strip():
        counts[POSITIONS[color]] += 1

    position = 0
    rearranged = []
    for _ in range(sum(counts)):
        # The current color moves 6, the preceding color 5, and so on.
        for offset in range(len(COLORS)):
            target = (position - offset) % len(COLORS)
            if counts[target]:
                counts[target] -= 1
                rearranged.append(COLORS[target])
                position = target
                break
    return "".join(rearranged)


def main() -> None:
    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).resolve().parents[3] / "inputs/day02/puzzle_input.txt"
    )
    program = input_path.read_text()
    print(f"Part 1: {travel_distance(program)}")
    print(f"Part 2: {travel_distance(rearrange_greedily(program))}")


if __name__ == "__main__":
    main()
