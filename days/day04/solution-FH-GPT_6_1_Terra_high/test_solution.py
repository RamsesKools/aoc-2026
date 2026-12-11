import itertools
import unittest

from solution import shortest_instructions, solve_part1, solve_part2


class BarcodeTests(unittest.TestCase):
    def test_examples(self):
        barcodes = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
        self.assertEqual([shortest_instructions(b) for b in barcodes], [3, 2, 5, 4, 1, 1])
        self.assertEqual(solve_part1("\n".join(barcodes)), 16)

    def test_part_two_example(self):
        example = """rro??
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
?r??v?r"""
        self.assertEqual(solve_part2(example), 16)
        barcode = "".join(example.split())
        instructions = "rrovbrgogryybvro"
        self.assertTrue(all(c == "?" or c == instructions[i % 16]
                            for i, c in enumerate(barcode)))

    def test_exhaustive_small_barcodes(self):
        # Independently enumerate all possible instruction strings over two colors.
        for size in range(1, 8):
            for chars in itertools.product("rg?", repeat=size):
                barcode = "".join(chars)
                for length in range(1, size + 1):
                    if any(
                        all(c == "?" or c == instructions[i % length] for i, c in enumerate(barcode))
                        for instructions in itertools.product("rg", repeat=length)
                    ):
                        break
                self.assertEqual(shortest_instructions(barcode), length, barcode)


if __name__ == "__main__":
    unittest.main()
