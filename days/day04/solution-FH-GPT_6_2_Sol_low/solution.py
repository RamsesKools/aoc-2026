from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    known = [(index, color) for index, color in enumerate(barcode) if color != '?']
    for length in range(1, len(barcode) + 1):
        slots = {}
        for index, color in known:
            # Repetition forces these indices to share an instruction.
            if slots.setdefault(index % length, color) != color:
                break
        else:
            return length
    raise ValueError('Expected a nonempty barcode')


def main() -> None:
    path = Path('inputs/day04/puzzle_input.txt')
    barcodes = path.read_text().splitlines()
    print(sum(map(minimum_instructions, barcodes)))
    print(minimum_instructions("".join(barcodes)))


if __name__ == '__main__':
    main()
