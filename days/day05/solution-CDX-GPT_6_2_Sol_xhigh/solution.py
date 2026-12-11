from pathlib import Path


def parse_buttons(text: str) -> list[str]:
    return [token[1:-1] for token in text.split()]


def apply_button(value: int, button: str) -> int:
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
    return int(f"{value}{button}") if value else int(button)


def reachable_values(
    buttons: list[str], max_presses: int | None = None, *, max_value: int | None = None
) -> set[int]:
    seen = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        # Expanding a value at its first occurrence leaves the most presses available.
        frontier = {
            apply_button(value, button) for value in frontier for button in buttons
        } - seen
        if max_value is not None:
            # An overflowing press leaves the already-seen display unchanged.
            frontier = {value for value in frontier if value <= max_value}
        seen.update(frontier)
        presses += 1
    return seen


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    buttons = parse_buttons((root / "inputs/day05/puzzle_input.txt").read_text())
    print(f"Part One: {sum(reachable_values(buttons, 3))}")
    print(f"Part Two: {sum(reachable_values(buttons, max_value=9999))}")


if __name__ == "__main__":
    main()
