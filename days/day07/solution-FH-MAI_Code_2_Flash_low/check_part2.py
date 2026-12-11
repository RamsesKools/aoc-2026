import importlib.util
import re

spec = importlib.util.spec_from_file_location('solution', 'days/day07/solution-FH-MAI_Code_2_Flash_low/solution.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
lines = open('inputs/day07/puzzle_input.txt').read().splitlines()
x, y = m.solve(lines, 'X')
assert x.denominator == y.denominator == 1
print(f'{x.numerator},{y.numerator}')
