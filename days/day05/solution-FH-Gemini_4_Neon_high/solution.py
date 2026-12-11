from pathlib import Path
import re


def parse_buttons(text: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", text)


def apply_button(value: int, button: str, max_value: int | None = None) -> int:
    if button == "oct":
        result = int(f"{value:o}")
    elif button == "bksp":
        result = value // 10
    elif button.startswith("*"):
        result = value * int(button[1:])
    elif button.startswith("/"):
        result = value // int(button[1:])
    elif "->" in button:
        src, dst = button.split("->", 1)
        result = int(str(value).replace(src, dst))
    elif button.isdigit():
        result = int(f"{value}{button}") if value != 0 else int(button)
    else:
        raise ValueError(f"Unknown button: {button!r}")

    if max_value is not None and result > max_value:
        return value
    return result


def reachable_numbers(
    buttons: list[str],
    max_presses: int | None = None,
    max_value: int | None = None,
) -> set[int]:
    reachable = {0}
    frontier = {0}
    step = 0
    while frontier and (max_presses is None or step < max_presses):
        next_frontier: set[int] = set()
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn, max_value=max_value)
                if nxt not in reachable:
                    reachable.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        step += 1
    return reachable


def solve_part1(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=3))


def solve_part2(text: str) -> int:
    buttons = parse_buttons(text)
    return sum(reachable_numbers(buttons, max_presses=None, max_value=9999))


def test_examples() -> None:
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    buttons = parse_buttons(example)
    reached = reachable_numbers(buttons, max_presses=3)
    expected_set = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
        119, 121, 143, 729, 819, 891, 999,
    }
    assert reached == expected_set, f"Mismatch: extra={reached - expected_set}, missing={expected_set - reached}"
    assert sum(reached) == 4268

    # Part 2 example checks
    assert apply_button(4096, "*2", max_value=9999) == 8192
    assert apply_button(8192, "*2", max_value=9999) == 8192
    assert solve_part2(example) == 35332647

    # Unit checks for individual button examples from the prompt
    assert apply_button(0, "3") == 3
    assert apply_button(3, "3") == 33
    assert apply_button(0, "*11") == 0
    assert apply_button(123, "*11") == 1353
    assert apply_button(118, "/7") == 16
    assert apply_button(16, "/7") == 2
    assert apply_button(101, "1->8") == 808
    assert apply_button(0, "0->8") == 8
    assert apply_button(123, "oct") == 173
    assert apply_button(173, "oct") == 255
    assert apply_button(26, "bksp") == 2
    assert apply_button(2, "bksp") == 0
    assert apply_button(0, "bksp") == 0


def main() -> None:
    test_examples()
    input_path = Path("inputs/day05/puzzle_input.txt")
    text = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
