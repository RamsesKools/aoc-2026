from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    known_colors = [(i, color) for i, color in enumerate(barcode) if color != "?"]

    for length in range(1, len(barcode)):
        instructions: list[str | None] = [None] * length
        for i, color in known_colors:
            # Positions with the same remainder use the same instruction.
            slot = i % length
            if instructions[slot] not in (None, color):
                break
            instructions[slot] = color
        else:
            return length

    # A full-length list never uses the same instruction for two positions.
    return len(barcode)


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    lines = input_path.read_text().splitlines()
    print(sum(minimum_instructions(line) for line in lines))
    print(minimum_instructions("".join(lines)))


if __name__ == "__main__":
    main()
