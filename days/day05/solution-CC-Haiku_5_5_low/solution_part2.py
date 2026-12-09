import re
from pathlib import Path

MAX_VALUE = 9999  # at most four digits


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", text)


def apply(value: int, button: str) -> int:
    if button == "oct":
        result = int(format(value, "o"))
    elif button == "bksp":
        result = value // 10
    elif button.startswith("*"):
        result = value * int(button[1:])
    elif button.startswith("/"):
        result = value // int(button[1:])
    elif "->" in button:
        src, dst = button.split("->")
        result = int(str(value).replace(src, dst))
    elif value == 0:
        result = int(button)
    else:
        result = value * 10 + int(button)
    # A press that would exceed four digits does nothing.
    return value if result > MAX_VALUE else result


def reachable(buttons: list[str]) -> set[int]:
    seen = {0}
    stack = [0]
    while stack:
        value = stack.pop()
        for button in buttons:
            nxt = apply(value, button)
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def solve(text: str) -> int:
    return sum(reachable(parse_buttons(text)))


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve(example) == 35332647, solve(example)

    root = Path(__file__).resolve().parents[3]
    text = (root / "inputs" / "day05" / "puzzle_input.txt").read_text()
    print(solve(text))


if __name__ == "__main__":
    main()
