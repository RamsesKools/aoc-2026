from pathlib import Path


def location(program: str, acc: int) -> int:
    for line in program.splitlines():
        if not line.strip():
            continue
        instruction, _, condition = line.partition(" if ")
        if condition:
            _, comparison, threshold = condition.split()
            bound = int(threshold)
            if comparison == "<" and acc >= bound:
                continue
            if comparison == ">" and acc <= bound:
                continue
        left, operator, right = instruction.removeprefix("acc = ").split()
        if operator == "+":
            acc += int(right)
        else:
            acc = int(left) - acc
    return acc


def preimage(program: str, target: int) -> list[tuple[int, int]]:
    # Each pair is an inclusive interval of accumulator values.
    values = [(target, target)]
    for line in reversed(program.splitlines()):
        if not line.strip():
            continue
        instruction, _, condition = line.partition(" if ")
        left, operator, right = instruction.removeprefix("acc = ").split()
        offset = int(right if operator == "+" else left)
        comparison, bound = None, 0
        if condition:
            _, comparison, threshold = condition.split()
            bound = int(threshold)
        candidates = []
        for low, high in values:
            if operator == "+":
                a, b = low - offset, high - offset
            else:
                a, b = offset - high, offset - low
            # Restrict the inverse to inputs where the instruction ran,
            # and the unchanged values to inputs where it was skipped.
            if comparison == "<":
                b = min(b, bound - 1)
                candidates.append((max(low, bound), high))
            elif comparison == ">":
                a = max(a, bound + 1)
                candidates.append((low, min(high, bound)))
            candidates.append((a, b))
        values = []
        for a, b in sorted(candidates):
            if a > b:
                continue
            if values and a <= values[-1][1] + 1:
                first, last = values[-1]
                values[-1] = first, max(last, b)
            else:
                values.append((a, b))
    return values


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    program = (root / "inputs/day11/puzzle_input.txt").read_text()
    print(location(program, 2026))
    print(sum(high - low + 1 for low, high in preimage(program, 2026)))
