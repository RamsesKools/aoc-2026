from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    known = [(i, color) for i, color in enumerate(barcode) if color != '?']
    for length in range(1, len(barcode) + 1):
        # Each instruction controls every position with the same remainder.
        instructions: dict[int, str] = {}
        for i, color in known:
            if instructions.setdefault(i % length, color) != color:
                break
        else:
            return length
    raise ValueError('Empty barcode')


def part1(text: str) -> int:
    return sum(minimum_instructions(line) for line in text.splitlines())


def part2(text: str) -> int:
    return minimum_instructions(''.join(text.splitlines()))


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[3]
    text = (root / 'inputs/day04/puzzle_input.txt').read_text()
    print(f'Part One: {part1(text)}')
    print(f'Part Two: {part2(text)}')
