import re
from pathlib import Path

AT = re.compile(r"^(.+) is at (-?\d+),(-?\d+)$")
FROM = re.compile(r"^(.+) is ([+-]\d+),([+-]\d+) from (.+)$")
BETWEEN = re.compile(r"^(.+) is between (.+) and (.+)$")


def solve(lines, target="SHOVEL"):
    rules = {}
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        match = AT.match(line)
        if match:
            rules[match[1]] = ("at", int(match[2]), int(match[3]))
            continue
        match = FROM.match(line)
        if match:
            rules[match[1]] = ("from", int(match[2]), int(match[3]), match[4])
            continue
        match = BETWEEN.match(line)
        if match:
            rules[match[1]] = ("between", match[2], match[3])
            continue
        raise ValueError(f"Unrecognized instruction: {line}")

    resolved = {}
    visiting = set()

    def resolve(name):
        if name in resolved:
            return resolved[name]
        if name not in rules:
            for owner, owner_rule in rules.items():
                if owner_rule[0] == "between" and name in (owner_rule[1], owner_rule[2]):
                    owner_pos = resolve(owner)
                    other_name = owner_rule[2] if owner_rule[1] == name else owner_rule[1]
                    other_pos = resolve(other_name)
                    result = (2 * owner_pos[0] - other_pos[0], 2 * owner_pos[1] - other_pos[1])
                    visiting.remove(name)
                    resolved[name] = result
                    return result
            raise KeyError(f"Unknown location: {name}")
        if name in visiting:
            raise ValueError(f"Circular location dependency: {name}")
        visiting.add(name)
        rule = rules[name]
        if rule[0] == "at":
            result = (rule[1], rule[2])
        elif rule[0] == "from":
            bx, by = resolve(rule[3])
            result = (bx + rule[1], by + rule[2])
        else:
            ax, ay = resolve(rule[1])
            bx, by = resolve(rule[2])
            sx, sy = ax + bx, ay + by
            if sx % 2 or sy % 2:
                raise ValueError(f"Midpoint is not integral for {name}")
            result = (sx // 2, sy // 2)
        visiting.remove(name)
        resolved[name] = result
        return result

    return resolve(target)


example = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""".splitlines()
assert solve(example) == (10185, 13797)

input_path = Path("inputs/day07/puzzle_input.txt")
lines = input_path.read_text().splitlines()
print("SHOVEL", solve(lines, "SHOVEL"))
print("X", solve(lines, "X"))
