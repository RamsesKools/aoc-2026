from pathlib import Path
import re


BUTTON_RE = re.compile(r"\[(\*?\d+|/\d+|\d+->\d+|oct|bksp)\]")


def parse_buttons(text: str) -> list[str]:
    return BUTTON_RE.findall(text)


def press(value: int, button: str, limit: int | None = None) -> int:
    if button == "oct":
        result = int(oct(value)[2:])
    elif button == "bksp":
        result = value // 10
    elif button.startswith("*"):
        result = value * int(button[1:])
    elif button.startswith("/"):
        result = value // int(button[1:])
    elif "->" in button:
        source, target = button.split("->")
        result = int(str(value).replace(source, target))
    else:
        digit = int(button)
        result = digit if value == 0 else value * (10 ** len(button)) + digit
    return value if limit is not None and result > limit else result


def reachable(buttons: list[str], presses: int = 3) -> set[int]:
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {
            press(value, button)
            for value in frontier
            for button in buttons
        } - seen
        seen.update(frontier)
    return seen


def reachable_with_limit(buttons: list[str], limit: int = 9999) -> set[int]:
    seen = {0}
    frontier = [0]
    while frontier:
        following = {
            press(value, button, limit)
            for value in frontier
            for button in buttons
        } - seen
        seen.update(following)
        frontier = list(following)
    return seen


def main() -> None:
    input_path = Path(__file__).parents[3] / "inputs/day05/puzzle_input.txt"
    buttons = parse_buttons(input_path.read_text())
    print(sum(reachable_with_limit(buttons)))


if __name__ == "__main__":
    main()
