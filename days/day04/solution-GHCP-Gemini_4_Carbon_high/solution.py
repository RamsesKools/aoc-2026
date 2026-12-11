from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        valid = True
        for r in range(k):
            seen: str | None = None
            for i in range(r, n, k):
                ch = barcode[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return k
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line) for line in lines if line)


def solve_part2(lines: list[str]) -> int:
    return min_instructions("".join(lines))


def main() -> None:
    lines = INPUT_PATH.read_text().splitlines()
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
