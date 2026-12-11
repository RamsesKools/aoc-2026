import re
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs/day07/puzzle_input.txt"

AT_RE = re.compile(r"^(.+?) is at ([+-]?\d+),([+-]?\d+)$")
FROM_RE = re.compile(r"^(.+?) is ([+-]?\d+),([+-]?\d+) from (.+)$")
BETWEEN_RE = re.compile(r"^(.+?) is between (.+) and (.+)$")


def parse(line):
    match = AT_RE.fullmatch(line)
    if match:
        return match.group(1), ("at", int(match.group(2)), int(match.group(3)))
    match = FROM_RE.fullmatch(line)
    if match:
        return match.group(1), ("from", int(match.group(2)), int(match.group(3)), match.group(4))
    match = BETWEEN_RE.fullmatch(line)
    if match:
        return match.group(1), ("between", match.group(2), match.group(3))
    raise ValueError(f"Invalid instruction: {line}")


def solve(lines, target):
    definitions = {}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        name, rule = parse(line)
        definitions.setdefault(name, []).append(rule)

    coordinates = {}
    while True:
        changed = False
        for name, rules in definitions.items():
            candidates = []
            for rule in rules:
                if rule[0] == "at":
                    candidates.append((rule[1], rule[2]))
                elif rule[0] == "from":
                    _, dx, dy, source = rule
                    if source in coordinates:
                        sx, sy = coordinates[source]
                        candidates.append((sx + dx, sy + dy))
                else:
                    _, first, second = rule
                    if first in coordinates and second in coordinates:
                        x1, y1 = coordinates[first]
                        x2, y2 = coordinates[second]
                        if (x1 + x2) % 2 == 0 and (y1 + y2) % 2 == 0:
                            candidates.append(((x1 + x2) // 2, (y1 + y2) // 2))

            if not candidates:
                continue
            unique = set(candidates)
            if len(unique) != 1:
                raise ValueError(f"Conflicting coordinates for {name}: {sorted(unique)}")
            value = next(iter(unique))
            if name not in coordinates:
                coordinates[name] = value
                changed = True
            elif coordinates[name] != value:
                raise ValueError(f"Conflicting coordinates for {name}: {coordinates[name]} != {value}")
        if not changed:
            break

    if target not in coordinates:
        return None, len(coordinates), len(definitions)
    return coordinates[target], len(coordinates), len(definitions)


def test_example():
    example = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""".splitlines()
    answer, _, _ = solve(example, "SHOVEL")
    assert answer == (10185, 13797), answer


if __name__ == "__main__":
    test_example()
    lines = INPUT.read_text().splitlines()

    shovel, resolved, total = solve(lines, "SHOVEL")
    print("SHOVEL", shovel)

    x, resolved, total = solve(lines, "X")
    if x is None:
        print("X is unresolved")
        raise SystemExit(2)
    print("X", x)
