import re, sys
from fractions import Fraction
from functools import cache
from pathlib import Path

def solve(text):
    rules = {}
    for line in text.strip().splitlines():
        if m := re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)", line):
            rules[m[1]] = ("at", int(m[2]), int(m[3]))
        elif m := re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line):
            rules[m[1]] = ("from", int(m[2]), int(m[3]), m[4])
        elif m := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line):
            rules[m[1]] = ("btw", m[2], m[3])
        else:
            raise ValueError(line)
    sys.setrecursionlimit(100000)
    @cache
    def pos(n):
        r = rules[n]
        if r[0] == "at": return (Fraction(r[1]), Fraction(r[2]))
        if r[0] == "from":
            x, y = pos(r[3]); return (x + r[1], y + r[2])
        a, b = pos(r[1]), pos(r[2])
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    x, y = pos("SHOVEL")
    return f"{x},{y}"

EX = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
assert solve(EX) == "10185,13797", solve(EX)
print(solve(Path(__file__).parents[3].joinpath("inputs/day07/puzzle_input.txt").read_text()))
