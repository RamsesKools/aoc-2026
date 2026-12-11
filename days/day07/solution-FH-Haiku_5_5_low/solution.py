import re
import sys
from pathlib import Path

sys.setrecursionlimit(100000)

PATH = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"

AT = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
FROM = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(text):
    rules = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if m := AT.match(line):
            rules[m[1]] = ("abs", int(m[2]), int(m[3]))
        elif m := FROM.match(line):
            rules[m[1]] = ("rel", int(m[2]), int(m[3]), m[4])
        elif m := BETWEEN.match(line):
            rules[m[1]] = ("mid", m[2], m[3])
        else:
            raise ValueError(f"unparsed line: {line!r}")
    return rules


def solve(text, target="SHOVEL"):
    rules = parse(text)
    cache = {}

    def resolve(name, stack=()):
        if name in cache:
            return cache[name]
        if name in stack:
            raise ValueError(f"cycle at {name}")
        r = rules[name]
        if r[0] == "abs":
            pos = (r[1], r[2])
        elif r[0] == "rel":
            bx, by = resolve(r[3], stack + (name,))
            pos = (bx + r[1], by + r[2])
        else:
            ax, ay = resolve(r[1], stack + (name,))
            bx, by = resolve(r[2], stack + (name,))
            pos = ((ax + bx) // 2, (ay + by) // 2)
        cache[name] = pos
        return pos

    return resolve(target)


if __name__ == "__main__":
    x, y = solve(PATH.read_text())
    print(f"{x},{y}")
