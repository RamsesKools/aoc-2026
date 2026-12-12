"""Day 8: Word Pass (https://adventofcode.com/2026/day/8).

Part One: extend a seed string, then read a slice of it as the password.

Part Two: the password start gains 100000000000000, so the position is far
beyond what could ever be built as a string. Instead of building it, each
position is traced back to the seed letter that produced it:

- After `k` steps the string has `len(seed) + k * (k + 1) / 2` letters, so the
  step that wrote position `p` is the `k` with `T(k - 1) < p - len(seed) <= T(k)`.
- Step `k` copies the reversed letters at positions `k .. 2k - 1` of the string
  it read, so position `j` of that step is position `2k - j` of the previous
  one, with `j = p - T(k - 1)`.
- Repeating this lands on a seed position, and every letter of the extended
  string is a seed letter.
"""

from __future__ import annotations

from math import isqrt
from pathlib import Path

PART_TWO_OFFSET = 100000000000000


def extend(seed: str, target_length: int) -> str:
    """Extend `seed` with the reversal steps until it is at least `target_length` long."""
    text = seed
    step = 1
    while len(text) < target_length:
        text += text[step - 1 : 2 * step - 1][::-1]
        step += 1
    return text


def parse(text: str) -> tuple[str, int, int]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        key, _, value = line.partition(":")
        values[key.strip()] = value.strip()
    return values["Seed"], int(values["Password start"]), int(values["Password length"])


class Pass:
    """A seed plus the two parameters, able to answer both parts."""

    def __init__(self, seed: str) -> None:
        self.seed = seed
        self.base = len(seed)

    def _total_after(self, steps: int) -> int:
        """Length of the string after `steps` extension steps."""
        return self.base + steps * (steps + 1) // 2

    def source(self, position: int) -> int:
        """The position `position` holds in the string of the step before it wrote it."""
        start = self._total_after(1) - 1  # end of the string before the step that writes it
        step = (isqrt(8 * (position - self.base) + 1) - 1) // 2
        while self._total_after(step) < position:
            step += 1
        while self._total_after(step - 1) >= position:
            step -= 1
        # The step reads positions `step .. 2 * step - 1` and appends them reversed,
        # so the last appended letter comes first in that reversed block.
        return 2 * step - (position - self._total_after(step - 1))

    def letter(self, position: int) -> str:
        """The 1-based `position`th letter of the extended string."""
        current = position
        while current > self.base:
            current = self.source(current)
        return self.seed[current - 1]

    def part_one(self, start: int, length: int) -> str:
        return "".join(self.letter(start + i) for i in range(length))

    def part_two(self, start: int, length: int) -> str:
        return self.part_one(start + PART_TWO_OFFSET, length)


EXAMPLE = """Seed: abcde
Password start: 60
Password length: 8"""


def self_test() -> None:
    seed, start, length = parse(EXAMPLE)
    assert extend(seed, start + length - 1) == (
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    )
    pass_ = Pass(seed)
    assert pass_.part_one(start, length) == "dceacbed"
    # The back-tracing agrees with the built string everywhere a build is feasible.
    built = extend(seed, 5000)
    for position in range(1, len(built) + 1):
        assert pass_.letter(position) == built[position - 1], position
    assert pass_.part_two(start, length) == "edebcaac"
    print("self test ok")


def main() -> None:
    self_test()
    input_path = (
        Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    )
    seed, start, length = parse(input_path.read_text())
    pass_ = Pass(seed)
    print(f"Seed: {seed} start: {start} length: {length}")
    print(f"Part one: {pass_.part_one(start, length)}")
    print(f"Part two: {pass_.part_two(start, length)}")


if __name__ == "__main__":
    main()
