"""Day 5: enumerate the values reachable with the microwave buttons."""

from pathlib import Path
import sys


DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs/day05/puzzle_input.txt"


def parse_buttons(text: str) -> list[str]:
    buttons = text.split()
    if any(not (button.startswith("[") and button.endswith("]")) for button in buttons):
        raise ValueError("Buttons must be enclosed in brackets")
    return [button[1:-1] for button in buttons]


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
    # Converting back to an integer also handles appending to an initial zero.
    return int(str(value) + button)


def reachable(
    buttons: list[str], max_presses: int | None, limit: int | None = None
) -> set[int]:
    seen = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        next_values = {press(value, button) for value in frontier for button in buttons}
        # An overflowing press leaves the value unchanged, which is already seen.
        if limit is not None:
            next_values = {value for value in next_values if value <= limit}
        frontier = next_values - seen
        seen.update(frontier)
        presses += 1
    return seen


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    buttons = parse_buttons(path.read_text())
    print(f"Part 1: {sum(reachable(buttons, 3))}")
    print(f"Part 2: {sum(reachable(buttons, None, limit=9999))}")


if __name__ == "__main__":
    main()
