import re
import sys
from pathlib import Path

ADD_RE = re.compile(r"^acc = acc \+ (-?\d+)$")
SUB_RE = re.compile(r"^acc = (-?\d+) - acc$")
COND_RE = re.compile(r"^(.*?) if acc ([<>]) (-?\d+)$")


def parse_line(line: str):
    line = line.strip()
    cond = None
    m = COND_RE.match(line)
    if m:
        line = m.group(1).strip()
        cond = (m.group(2), int(m.group(3)))
    m = ADD_RE.match(line)
    if m:
        return ("add", int(m.group(1)), cond)
    m = SUB_RE.match(line)
    if m:
        return ("sub", int(m.group(1)), cond)
    raise ValueError(f"Unparsed instruction: {line!r}")


def run(program: list[str], start: int) -> int:
    acc = start
    for raw in program:
        if not raw.strip():
            continue
        kind, x, cond = parse_line(raw)
        if cond is not None:
            op, y = cond
            ok = acc < y if op == "<" else acc > y
            if not ok:
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc


def main() -> None:
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    program = path.read_text().splitlines()
    print(run(program, 2026))


if __name__ == "__main__":
    main()
