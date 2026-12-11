from pathlib import Path
from math import isqrt


def generate_password(seed: str, password_start: int, password_length: int) -> str:
    letters = list(seed)
    step = 1

    while len(letters) < password_start + password_length - 1:
        begin = step - 1
        extension = letters[begin : begin + step]
        if len(extension) != step:
            raise ValueError(f"step {step} selects letters beyond the current string")
        letters.extend(reversed(extension))
        step += 1

    start = password_start - 1
    return "".join(letters[start : start + password_length])


def character_at(seed: str, index: int) -> str:
    """Return a zero-based character without constructing the extended string."""
    seed_length = len(seed)
    while index >= seed_length:
        offset_from_seed = index - seed_length
        step = (isqrt(8 * offset_from_seed + 1) + 1) // 2
        previous_length = seed_length + (step - 1) * step // 2
        offset_in_extension = index - previous_length
        index = 2 * step - 2 - offset_in_extension

    return seed[index]


def generate_password_at_large_index(
    seed: str, password_start: int, password_length: int
) -> str:
    first_index = password_start - 1
    return "".join(
        character_at(seed, first_index + offset)
        for offset in range(password_length)
    )


def read_parameters(path: Path) -> tuple[str, int, int]:
    values: dict[str, str] = {}
    for line in path.read_text().splitlines():
        key, value = line.split(": ", maxsplit=1)
        values[key] = value

    return values["Seed"], int(values["Password start"]), int(values["Password length"])


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
    seed, password_start, password_length = read_parameters(input_path)
    password_start += 100_000_000_000_000
    print(generate_password_at_large_index(seed, password_start, password_length))
