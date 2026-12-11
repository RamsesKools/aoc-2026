from pathlib import Path

EXAMPLE_PART1 = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

EXAMPLE_PART2 = """\
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""

EXAMPLE_PART2_JOINED = (
    "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
)


def min_instructions_for_barcode(barcode: str) -> int:
    n = len(barcode)
    if n == 0:
        return 0
    # Fast check using Python's slice comparison / residue classes, or bitmasks for large n
    if n <= 256:
        for k in range(1, n + 1):
            valid = True
            for r in range(k):
                seen = None
                for i in range(r, n, k):
                    ch = barcode[i]
                    if ch != "?":
                        if seen is None:
                            seen = ch
                        elif seen != ch:
                            valid = False
                            break
                if not valid:
                    break
            if valid:
                return k
        raise AssertionError(f"Unreachable for barcode of length {n}")

    # For large barcodes: compute forbidden differences via bitmasks, then sieve periods k
    colors = "roygbv"
    color_masks = {c: 0 for c in colors}
    known_mask = 0
    for i, ch in enumerate(barcode):
        if ch != "?":
            bit = 1 << i
            color_masks[ch] |= bit
            known_mask |= bit

    not_color_masks = {c: known_mask ^ m for c, m in color_masks.items()}
    active_pairs = [(m, not_color_masks[c]) for c, m in color_masks.items() if m]

    diff_conflict = bytearray(n)
    for d in range(1, n):
        for m, not_m in active_pairs:
            if (m >> d) & not_m:
                diff_conflict[d] = 1
                break

    for k in range(1, n + 1):
        # k is valid iff no multiple of k has diff_conflict[m] == 1
        if not any(diff_conflict[m] for m in range(k, n, k)):
            return k
    raise AssertionError(f"Unreachable for barcode of length {n}")


def _min_instructions_direct(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        valid = True
        for r in range(k):
            seen = None
            for i in range(r, n, k):
                ch = barcode[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return k
    raise AssertionError("Unreachable")


def solve_part1(text: str) -> int:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return sum(min_instructions_for_barcode(line) for line in lines)


def solve_part2(text: str) -> int:
    giant_barcode = "".join(text.split())
    return min_instructions_for_barcode(giant_barcode)


def _verify_solution(barcode: str, k: int) -> None:
    """Construct concrete instructions of length k and verify validity and minimality."""
    n = len(barcode)
    assert 1 <= k <= n
    instr = []
    for r in range(k):
        chars = {barcode[i] for i in range(r, n, k) if barcode[i] != "?"}
        assert len(chars) <= 1, f"Conflict at residue {r} for k={k}"
        instr.append(next(iter(chars), "r"))
    instr_str = "".join(instr)
    produced = (instr_str * ((n // k) + 1))[:n]
    assert len(produced) == n
    for b_ch, p_ch in zip(barcode, produced, strict=True):
        assert b_ch == "?" or b_ch == p_ch

    assert _min_instructions_direct(barcode) == k


def run_tests() -> None:
    expected_per_line = [3, 2, 5, 4, 1, 1]
    lines = [line.strip() for line in EXAMPLE_PART1.splitlines() if line.strip()]
    got = [min_instructions_for_barcode(line) for line in lines]
    assert got == expected_per_line, f"Expected {expected_per_line}, got {got}"
    assert solve_part1(EXAMPLE_PART1) == 16

    joined = "".join(EXAMPLE_PART2.split())
    assert joined == EXAMPLE_PART2_JOINED
    p2_example = solve_part2(EXAMPLE_PART2)
    assert p2_example == 16, f"Expected 16, got {p2_example}"
    _verify_solution(joined, p2_example)


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    text = input_path.read_text(encoding="utf-8")
    part1 = solve_part1(text)
    giant_barcode = "".join(text.split())
    part2 = solve_part2(text)
    _verify_solution(giant_barcode, part2)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
