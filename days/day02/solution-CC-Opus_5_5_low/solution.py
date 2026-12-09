from pathlib import Path


def part1(prog: str) -> int:
    pos, total = 0, 0
    for ch in prog.strip():
        d = ("roygbv".index(ch) - pos) % 6 or 6
        total += d
        pos = (pos + d) % 6
    return total


def part2(prog: str) -> int:
    cnt = [0] * 6
    for ch in prog.strip():
        cnt["roygbv".index(ch)] += 1
    pos, total = 0, 0
    for _ in range(sum(cnt)):
        for d in range(6, 0, -1):
            c = (pos + d) % 6
            if cnt[c]:
                cnt[c] -= 1
                total += d
                pos = c
                break
    return total


if __name__ == "__main__":
    for p, e in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]:
        assert part1(p) == e, (p, part1(p))
    for p, e in [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)]:
        assert part2(p) == e, (p, part2(p))
    data = (Path(__file__).parents[3] / "inputs/day02/puzzle_input.txt").read_text()
    print(part1(data))
    print(part2(data))
