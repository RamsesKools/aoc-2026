"""Checks both parts against the example in days/day01/part1.md and part2.md."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from solution import solve_least_common, solve_most_common  # noqa: E402

EXAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""

assert solve_most_common(EXAMPLE) == 186276, solve_most_common(EXAMPLE)
assert solve_least_common(EXAMPLE) == 193050, solve_least_common(EXAMPLE)
print("example ok")
