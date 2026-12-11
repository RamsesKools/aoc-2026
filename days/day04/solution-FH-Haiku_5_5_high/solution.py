import sys
from pathlib import Path


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for p in range(1, n + 1):
        ok = True
        for r in range(p):
            seen = None
            for i in range(r, n, p):
                c = barcode[i]
                if c == "?":
                    continue
                if seen is None:
                    seen = c
                elif seen != c:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return p
    return n


def total(lines) -> int:
    return sum(min_instructions(line.strip()) for line in lines if line.strip())


def main() -> None:
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    print(total(path.read_text().splitlines()))


if __name__ == "__main__":
    main()
