import re
import sys
from fractions import Fraction
from pathlib import Path

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
OFFSET_RE = re.compile(r"^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(text):
    """Return name -> list of rules. The puzzle says names are unique, but the real input
    repeats some names, so every definition is kept and only checked when it is needed."""
    rules = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            rule = ("at", (int(m[2]), int(m[3])))
        elif m := OFFSET_RE.match(line):
            rule = ("off", (int(m[2]), int(m[3])), m[4])
        elif m := BETWEEN_RE.match(line):
            rule = ("between", m[2], m[3])
        else:
            raise ValueError(f"Unrecognised line: {line!r}")
        rules.setdefault(m[1], []).append(rule)
    return rules


def locate(name, rules, cache, stack=()):
    """Work out the position of `name` by following only the dependencies it needs."""
    if name in cache:
        return cache[name]
    if name in stack:
        raise ValueError(f"Circular definition through {name}")
    if name not in rules:
        raise ValueError(f"No definition for {name}")
    if len(rules[name]) > 1:
        raise ValueError(f"Ambiguous definition for {name}: {rules[name]}")
    rule = rules[name][0]
    if rule[0] == "at":
        pos = (Fraction(rule[1][0]), Fraction(rule[1][1]))
    elif rule[0] == "off":
        bx, by = locate(rule[2], rules, cache, stack + (name,))
        dx, dy = rule[1]
        pos = (bx + dx, by + dy)
    else:
        ax, ay = locate(rule[1], rules, cache, stack + (name,))
        bx, by = locate(rule[2], rules, cache, stack + (name,))
        pos = ((ax + bx) / 2, (ay + by) / 2)
    cache[name] = pos
    return pos


def fmt(v):
    return str(int(v)) if v.denominator == 1 else str(float(v))


def solve(text, target="SHOVEL"):
    rules = parse(text)
    x, y = locate(target, rules, {})
    return f"{fmt(x)},{fmt(y)}"


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    print(solve(path.read_text()))


if __name__ == "__main__":
    main()
