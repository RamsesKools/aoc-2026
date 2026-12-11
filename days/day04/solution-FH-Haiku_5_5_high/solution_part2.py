import sys
from pathlib import Path


def min_period(barcode: str) -> int:
    n = len(barcode)
    for p in range(1, n + 1):
        ok = True
        for r in range(p):
            known = barcode[r::p].replace("?", "")
            if known and known.count(known[0]) != len(known):
                ok = False
                break
        if ok:
            return p
    return n


def main() -> None:
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    barcode = "".join(line.strip() for line in path.read_text().splitlines())
    print(min_period(barcode))


if __name__ == "__main__":
    main()
