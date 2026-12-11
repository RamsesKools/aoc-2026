import sys
from pathlib import Path


def count_any_squares(grid: list[str]) -> int:
    trees = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"}
    pts = sorted(trees)
    total = 0
    for ar, ac in pts:
        for br, bc in pts:
            if (ar, ac) == (br, bc):
                continue
            vr, vc = br - ar, bc - ac
            # rotate vector 90 degrees
            rr, rc = -vc, vr
            cr, cc = br + rr, bc + rc
            dr, dc = ar + rr, ac + rc
            if (cr, cc) in trees and (dr, dc) in trees:
                total += 1
    # each square has 4 directed edges with its interior on the chosen side
    return total // 4


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    grid = [line.rstrip("\n") for line in path.read_text().splitlines() if line.strip()]
    print(count_any_squares(grid))


if __name__ == "__main__":
    main()
