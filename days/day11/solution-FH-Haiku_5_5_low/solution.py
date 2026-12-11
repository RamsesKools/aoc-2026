import re
from pathlib import Path

LINE = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc (<|>) (-?\d+))?$"
)


def run(lines, start=2026):
    acc = start
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        m = LINE.match(line)
        if not m:
            raise ValueError(f"cannot parse: {line!r}")
        add, sub, op, y = m.groups()
        if op is not None:
            y = int(y)
            if op == "<" and not acc < y:
                continue
            if op == ">" and not acc > y:
                continue
        if add is not None:
            acc = acc + int(add)
        else:
            acc = int(sub) - acc
    return acc


def main():
    path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    lines = path.read_text().splitlines()
    print(run(lines))


if __name__ == "__main__":
    main()
