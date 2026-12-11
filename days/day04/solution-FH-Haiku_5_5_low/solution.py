from pathlib import Path


def min_instructions(line: str) -> int:
    n = len(line)
    for p in range(1, n + 1):
        ok = True
        for r in range(p):
            seen = {c for c in line[r::p] if c != "?"}
            if len(seen) > 1:
                ok = False
                break
        if ok:
            return p
    return n


def main() -> None:
    path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    lines = [l.strip() for l in path.read_text().splitlines() if l.strip()]
    print("part1:", sum(min_instructions(l) for l in lines))
    print("part2:", min_instructions("".join(lines)))


if __name__ == "__main__":
    main()
