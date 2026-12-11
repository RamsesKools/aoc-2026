from pathlib import Path
import re


BUTTON_PATTERN = re.compile(r"\[(\*?\d+|/\d+|\d+->\d+|oct|bksp)\]")


def parse_buttons(text: str) -> list[str]:
    buttons = BUTTON_PATTERN.findall(text)
    if not buttons or " ".join(f"[{button}]" for button in buttons) != " ".join(text.split()):
        raise ValueError("Input contains an invalid or unparsed button")
    return buttons


def press(value: int, button: str) -> int:
    if button == "oct":
        return int(format(value, "o"))
    if button == "bksp":
        return value // 10
    if "->" in button:
        old, new = button.split("->")
        return int(str(value).replace(old, new))
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])

    appended = int(button)
    if value == 0:
        return appended
    return int(f"{value}{appended}")


def reachable_sum(buttons: list[str], max_presses: int = 3) -> int:
    reached = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = {
            press(value, button)
            for value in frontier
            for button in buttons
        } - reached
        reached.update(next_frontier)
        frontier = next_frontier
    return sum(reached)


def reachable_sum_with_limit(buttons: list[str], max_value: int = 9999) -> int:
    reached = {0}
    frontier = [0]
    while frontier:
        value = frontier.pop()
        for button in buttons:
            result = press(value, button)
            if result > max_value:
                result = value
            if result not in reached:
                reached.add(result)
                frontier.append(result)
    return sum(reached)


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day05/puzzle_input.txt"
    buttons = parse_buttons(input_path.read_text())
    print(reachable_sum_with_limit(buttons))


if __name__ == "__main__":
    main()
