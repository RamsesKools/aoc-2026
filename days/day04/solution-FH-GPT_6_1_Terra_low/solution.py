from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        colors = {}
        for i, color in enumerate(barcode):
            if color == '?':
                continue
            position = i % period
            if position in colors and colors[position] != color:
                break
            colors[position] = color
        else:
            return period
    raise ValueError('barcode must not be empty')


def main() -> None:
    barcodes = Path('inputs/day04/puzzle_input.txt').read_text().splitlines()
    print('Part 1:', sum(map(minimum_instructions, barcodes)))
    print('Part 2:', minimum_instructions(''.join(barcodes)))


if __name__ == '__main__':
    main()
