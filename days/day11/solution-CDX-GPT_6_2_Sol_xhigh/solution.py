import re
from dataclasses import dataclass
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
LINE = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<subtract>-?\d+) - acc)"
    r"(?: if acc (?P<comparison>[<>]) (?P<threshold>-?\d+))?"
)


@dataclass(frozen=True)
class Instruction:
    sign: int
    offset: int
    condition: tuple[str, int] | None

    def applies_to(self, acc: int) -> bool:
        if self.condition is None:
            return True
        comparison, threshold = self.condition
        return acc < threshold if comparison == "<" else acc > threshold


def parse_program(text: str) -> list[Instruction]:
    program = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = LINE.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction: {line!r}")
        add, subtract, comparison, threshold = match.groups()
        sign, offset = (1, int(add)) if add is not None else (-1, int(subtract))
        condition = (comparison, int(threshold)) if comparison is not None else None
        program.append(Instruction(sign, offset, condition))
    return program


def run(program: list[Instruction], acc: int) -> int:
    for instruction in program:
        if instruction.applies_to(acc):
            acc = instruction.sign * acc + instruction.offset
    return acc


def transform_counts(
    baseline: int, changes: dict[int, int], instruction: Instruction
) -> tuple[int, dict[int, int]]:
    if instruction.sign == 1:
        return baseline, {
            boundary + instruction.offset: delta for boundary, delta in changes.items()
        }

    # Reflection reverses the jumps. The old integers below boundary
    # become the integers at or above offset - boundary + 1.
    return baseline + sum(changes.values()), {
        instruction.offset - boundary + 1: -delta
        for boundary, delta in changes.items()
    }


def count_inputs(program: list[Instruction], target: int) -> int:
    # The count at x is the baseline plus all jumps at or below x.
    # Initially each accumulator value represents its own starting location.
    baseline = 1
    changes: dict[int, int] = {}
    for instruction in program:
        if instruction.condition is None:
            baseline, changes = transform_counts(baseline, changes, instruction)
            continue

        comparison, threshold = instruction.condition
        cut = threshold if comparison == "<" else threshold + 1
        below = {boundary: delta for boundary, delta in changes.items() if boundary < cut}
        above = {boundary: delta for boundary, delta in changes.items() if boundary > cut}

        # Split into x < cut and x >= cut, each zero outside its own side.
        before_cut = baseline + sum(below.values())
        below[cut] = -before_cut
        above[cut] = before_cut + changes.get(cut, 0)

        if comparison == "<":
            baseline, below = transform_counts(baseline, below, instruction)
        else:
            mapped_baseline, above = transform_counts(0, above, instruction)
            baseline += mapped_baseline

        # Add the counts where the executed and skipped paths overlap.
        for boundary, delta in above.items():
            below[boundary] = below.get(boundary, 0) + delta
        changes = {boundary: delta for boundary, delta in below.items() if delta}

    return baseline + sum(delta for boundary, delta in changes.items() if boundary <= target)


if __name__ == "__main__":
    program = parse_program(INPUT.read_text())
    print(run(program, 2026))
    print(count_inputs(program, 2026))
