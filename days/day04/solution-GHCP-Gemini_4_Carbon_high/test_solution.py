import importlib.util
import itertools
import unittest
from pathlib import Path

SOLUTION_PATH = Path(__file__).resolve().parent / "solution.py"
spec = importlib.util.spec_from_file_location("solution", SOLUTION_PATH)
assert spec is not None and spec.loader is not None
solution = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solution)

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


def brute_force_min_instructions(barcode: str) -> int:
    colors = ("r", "o", "y", "g", "b", "v")
    n = len(barcode)
    for k in range(1, n + 1):
        for instr in itertools.product(colors, repeat=k):
            if all(barcode[i] in ("?", instr[i % k]) for i in range(n)):
                return k
    raise AssertionError("Unreachable")


class TestDay04(unittest.TestCase):
    def test_example_part1_individual(self) -> None:
        cases = [
            ("rgbrgbrgbr", 3),
            ("?rv", 2),
            ("o??v???y", 5),
            ("??bg?v??", 4),
            ("??b?????", 1),
            ("???", 1),
        ]
        for barcode, expected in cases:
            with self.subTest(barcode=barcode):
                self.assertEqual(solution.min_instructions(barcode), expected)

    def test_example_part1_total(self) -> None:
        lines = EXAMPLE_PART1.splitlines()
        self.assertEqual(solution.solve_part1(lines), 16)

    def test_example_part2(self) -> None:
        lines = EXAMPLE_PART2.splitlines()
        self.assertEqual(
            "".join(lines),
            "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r",
        )
        self.assertEqual(solution.solve_part2(lines), 16)

    def test_against_brute_force_small(self) -> None:
        samples = [
            "??",
            "?r",
            "r?",
            "ro",
            "rr",
            "?rv",
            "r?r",
            "r?o",
            "o?y?y",
            "rg?g",
            "v?gg?",
            "??ovbo?",
        ]
        for barcode in samples:
            with self.subTest(barcode=barcode):
                self.assertEqual(
                    solution.min_instructions(barcode),
                    brute_force_min_instructions(barcode),
                )


if __name__ == "__main__":
    unittest.main()
