from collections import deque
from pathlib import Path
import re
import sys


def press(value: int, button: str) -> int:
    if button == "oct":
        return int(format(value, "o"))
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        old, new = button.split("->")
        return int(str(value).replace(old, new))
    return int(f"{value}{button}")


def reachable(text: str, presses: int = 3) -> set[int]:
    buttons = re.findall(r"\[([^\]]+)\]", text)
    values = {0}
    for _ in range(presses):
        values |= {press(value, button) for value in values for button in buttons}
    return values


def reachable_with_limit(text: str, maximum: int = 9999) -> set[int]:
    buttons = re.findall(r"\[([^\]]+)\]", text)
    values = {0}
    pending = deque([0])
    while pending:
        value = pending.popleft()
        for button in buttons:
            result = press(value, button)
            if result <= maximum and result not in values:
                values.add(result)
                pending.append(result)
    return values


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day05/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {sum(reachable(text))}")
    print(f"Part 2: {sum(reachable_with_limit(text))}")


if __name__ == "__main__":
    main()
