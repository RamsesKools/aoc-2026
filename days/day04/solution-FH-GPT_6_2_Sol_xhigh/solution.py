from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"


def minimum_instructions(barcode: str) -> int:
    known = [(index, color) for index, color in enumerate(barcode) if color != "?"]
    for period in range(1, len(barcode)):
        slots: dict[int, str] = {}
        for index, color in known:
            # Repeated positions must all use the same instruction.
            if slots.setdefault(index % period, color) != color:
                break
        else:
            return period
    # With one instruction per position, no two positions share a slot.
    return len(barcode)


def part1(barcodes: list[str]) -> int:
    return sum(map(minimum_instructions, barcodes))


def part2(lines: list[str]) -> int:
    return minimum_instructions("".join(lines))


def main() -> None:
    lines = INPUT.read_text().splitlines()
    print(f"Part 1: {part1(lines)}")
    print(f"Part 2: {part2(lines)}")


if __name__ == "__main__":
    main()
