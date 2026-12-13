import sys
sys.setrecursionlimit(300000)
from pathlib import Path
import repair
from solve import print_time, read_grid

path = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
rows = [[ch for ch in line] for line in read_grid(path)]
grid = repair.repair(rows, node_limit=50000000, time_limit=1800.0, report=True)
if grid is None:
    print("no repair found")
else:
    print("\n".join("".join(row) for row in grid))
    print("print time:", print_time(grid))
