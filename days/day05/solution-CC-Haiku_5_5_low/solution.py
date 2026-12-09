import re
from pathlib import Path

MAX_PRESSES = 3


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", text)


def apply(value: int, button: str) -> int:
    if button == "oct":
        return int(format(value, "o"))
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        src, dst = button.split("->")
        return int(str(value).replace(src, dst))
    digit = int(button)
    if value == 0:
        return digit
    return value * 10 + digit


def reachable(buttons: list[str]) -> set[int]:
    seen = {0}
    frontier = {0}
    for _ in range(MAX_PRESSES):
        nxt = set()
        for value in frontier:
            for button in buttons:
                nxt.add(apply(value, button))
        frontier = nxt - seen
        seen |= nxt
    return seen


def solve(text: str) -> int:
    return sum(reachable(parse_buttons(text)))


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve(example) == 4268, solve(example)

    root = Path(__file__).resolve().parents[3]
    text = (root / "inputs" / "day05" / "puzzle_input.txt").read_text()
    print(solve(text))


if __name__ == "__main__":
    main()
