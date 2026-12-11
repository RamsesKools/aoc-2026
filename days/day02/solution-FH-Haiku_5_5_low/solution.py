from pathlib import Path
import sys

COLORS = "roygbv"


def distance_for(pos: int, color: str) -> int:
    target = COLORS.index(color)
    d = (target - pos) % 6
    return d if d else 6


def run(program: str) -> int:
    pos = 0
    total = 0
    for c in program:
        d = distance_for(pos, c)
        total += d
        pos += d
    return total


def main() -> None:
    if len(sys.argv) > 1:
        print(run(sys.argv[1]))
        return
    path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    program = path.read_text().strip()
    print(run(program))


if __name__ == "__main__":
    main()
