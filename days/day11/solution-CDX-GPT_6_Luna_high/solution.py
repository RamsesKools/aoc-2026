from pathlib import Path
import re


INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc ([<>]) (-?\d+))?"
)


def instructions(program: str):
    parsed = []
    for line_number, line in enumerate(program.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue

        match = INSTRUCTION.fullmatch(line)
        if match is None:
            raise ValueError(f"invalid instruction on line {line_number}: {line}")

        add_operand, reverse_operand, comparison, threshold = match.groups()
        parsed.append(
            (
                int(add_operand) if add_operand is not None else None,
                int(reverse_operand) if reverse_operand is not None else None,
                comparison,
                int(threshold) if threshold is not None else None,
            )
        )
    return parsed


def run(program: str, initial: int = 2026) -> int:
    acc = initial

    for add_operand, reverse_operand, comparison, threshold in instructions(program):
        if comparison is not None:
            if comparison == "<" and not acc < threshold:
                continue
            if comparison == ">" and not acc > threshold:
                continue

        if add_operand is not None:
            acc += add_operand
        else:
            acc = reverse_operand - acc

    return acc


def count_preimages(program: str, target: int = 2026) -> int:
    def intersect(
        interval: tuple[int, int],
        lower: int | None = None,
        upper: int | None = None,
    ) -> tuple[int, int] | None:
        low, high = interval
        if lower is not None:
            low = max(low, lower)
        if upper is not None:
            high = min(high, upper)
        return (low, high) if low <= high else None

    def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
        intervals.sort()
        merged = []
        for low, high in intervals:
            if merged and low <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], high))
            else:
                merged.append((low, high))
        return merged

    # Work backward from the target. Each interval contains all values that
    # can reach the target after the instructions processed so far.
    intervals = [(target, target)]
    for add_operand, reverse_operand, comparison, threshold in reversed(
        instructions(program)
    ):
        previous = []
        if comparison is None:
            for low, high in intervals:
                if add_operand is not None:
                    previous.append((low - add_operand, high - add_operand))
                else:
                    previous.append(
                        (reverse_operand - high, reverse_operand - low)
                    )
        else:
            for interval in intervals:
                # The instruction was skipped, so input equals output and
                # must fail the condition.
                if comparison == "<":
                    skipped = intersect(interval, lower=threshold)
                else:
                    skipped = intersect(interval, upper=threshold)
                if skipped is not None:
                    previous.append(skipped)

                # For the active branch, restrict output values to those
                # whose inverse input satisfies the condition.
                if add_operand is not None:
                    if comparison == "<":
                        active = intersect(
                            interval, upper=threshold + add_operand - 1
                        )
                    else:
                        active = intersect(
                            interval, lower=threshold + add_operand + 1
                        )
                    if active is not None:
                        previous.append(
                            (
                                active[0] - add_operand,
                                active[1] - add_operand,
                            )
                        )
                else:
                    if comparison == "<":
                        active = intersect(
                            interval, lower=reverse_operand - threshold + 1
                        )
                    else:
                        active = intersect(
                            interval, upper=reverse_operand - threshold - 1
                        )
                    if active is not None:
                        previous.append(
                            (
                                reverse_operand - active[1],
                                reverse_operand - active[0],
                            )
                        )

        intervals = merge(previous)

    return sum(high - low + 1 for low, high in intervals)


def main() -> None:
    workspace = Path(__file__).resolve().parents[3]
    program = (workspace / "inputs/day11/puzzle_input.txt").read_text()
    print(count_preimages(program))


if __name__ == "__main__":
    main()
