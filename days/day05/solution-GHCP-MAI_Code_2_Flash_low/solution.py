import re
from pathlib import Path


def apply_button(value: int, button: str) -> int:
    digits = str(value)

    append = re.fullmatch(r"\[(\d+)\]", button)
    if append:
        result = int(append.group(1)) if value == 0 else int(digits + append.group(1))
        return result if result <= 9999 else value

    multiply = re.fullmatch(r"\[\*(\d+)\]", button)
    if multiply:
        result = value * int(multiply.group(1))
        return result if result <= 9999 else value

    divide = re.fullmatch(r"\[/(\d+)\]", button)
    if divide:
        return value // int(divide.group(1))

    replace = re.fullmatch(r"\[(\d+)->(\d+)\]", button)
    if replace:
        result = int(digits.replace(replace.group(1), replace.group(2)))
        return result if result <= 9999 else value

    if button == "[oct]":
        result = int(oct(value)[2:])
        return result if result <= 9999 else value

    if button == "[bksp]":
        return 0 if len(digits) == 1 else int(digits[:-1])

    raise ValueError(f"Unknown button: {button}")


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[[^\]]+\]", text)


def solve(text: str, max_presses: int | None = None) -> int:
    buttons = parse_buttons(text)
    reachable = {0}
    frontier = {0}

    while True:
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                result = apply_button(value, button)
                if result not in reachable:
                    reachable.add(result)
                    next_frontier.add(result)

        if max_presses is not None:
            max_presses -= 1
            if max_presses <= 0:
                break

        if not next_frontier:
            break
        frontier = next_frontier

    return sum(reachable)


def main() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve(example, 3) == 4268
    assert solve(example) == 35332647

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day05" / "puzzle_input.txt"
    print(solve(input_path.read_text().strip()))


if __name__ == "__main__":
    main()
