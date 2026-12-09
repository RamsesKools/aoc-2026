"""Example tests for day 9. Run: uv run python days/day09/solution-CC-Opus_5_5_xhigh/test_solution.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from solution import deduce, parse, part1, part2, score, solve_loop  # noqa: E402

EX1 = """\
...#..
......
F...F.
L..7..
......
...#..
"""
EX1_OUT = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
"""

EX2 = """\
F-7
|#|
L-J
"""

EX3 = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
EX3_OUT = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
"""

EX1_LOOP = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""

EX3_LOOP = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""


def check(name, got, want):
    status = "ok" if got == want else "FAIL"
    print(f"{status:4} {name}: got {got!r}, want {want!r}" if got != want else f"ok   {name}")
    return got == want


def main():
    ok = True
    g1 = ["".join(r) for r in deduce(parse(EX1))]
    ok &= check("ex1 grid", g1, parse(EX1_OUT))
    ok &= check("ex1 total", part1(EX1), 290521)
    ok &= check("ex1 total from expected grid", score(parse(EX1_OUT)), 290521)
    ok &= check("ex2 total", part1(EX2), 50104)
    g3 = ["".join(r) for r in deduce(parse(EX3))]
    ok &= check("ex3 grid", g3, parse(EX3_OUT))
    ok &= check("ex3 total", part1(EX3), 1853455)
    ok &= check("single corner", score([["J"] * 3] * 26) - score([["J"] * 3] * 25 + [["J", "J", "."]]), 26338)
    # Part Two
    ok &= check("ex1 loop total from expected grid", score(parse(EX1_LOOP)), 662985)
    ok &= check("ex3 loop total from expected grid", score(parse(EX3_LOOP)), 2663193)
    boards, _ = solve_loop(EX1, find_all=True)
    ok &= check("ex1 loop unique", len(boards), 1)
    ok &= check("ex1 loop grid", boards[0], parse(EX1_LOOP))
    ok &= check("ex1 part2", part2(EX1), 662985)
    boards, _ = solve_loop(EX3, find_all=True)
    ok &= check("ex3 loop unique", len(boards), 1)
    ok &= check("ex3 loop grid", boards[0], parse(EX3_LOOP))
    ok &= check("ex3 part2", part2(EX3), 2663193)
    boards, _ = solve_loop(EX2, find_all=True)
    ok &= check("ex2 loop unique", len(boards), 1)
    ok &= check("ex2 part2", part2(EX2), 50104)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
