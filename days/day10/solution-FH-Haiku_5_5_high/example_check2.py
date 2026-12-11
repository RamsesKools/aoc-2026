from example_check import EXAMPLE
from part2 import min_broadcast
from solution import parse_regions

results = [min_broadcast(r) for r in parse_regions(EXAMPLE)]
print(results)
assert results == [21, 16, 34], results
print("part2 example OK, product =", 21 * 16 * 34)
