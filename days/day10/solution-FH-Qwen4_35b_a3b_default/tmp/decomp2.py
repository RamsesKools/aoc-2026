import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
height, width = len(grid), len(grid[0])
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

# Are robots in separate components? Yes (verified). So the joint state is a
# tuple of 12 single-robot positions, one per block. The broadcast instruction
# applies to all; a robot that can't move stays. The cost is the length of the
# shortest instruction sequence that brings every robot to its shelter.
# This is a product state space: 17^12 ~ 5.8e14. Too big for plain BFS.
# BUT: each robot's reachable set is only 17 tiles, and the instruction is the
# same for all. We need the shortest word w over {U,D,L,R} such that applying
# w to each robot's start reaches its shelter.
# This is a shortest synchronizing / "programming" problem.
# State = (pos0, pos1, ..., pos11), but robots that reach their shelter can be
# frozen? No - they keep moving if instructed. However, once a robot is on its
# shelter, further instructions might move it off. We need ALL simultaneously.
# Actually we can treat each robot independently: the sequence is shared, so
# this is like finding a word that drives each robot to its goal. That's the
# product automaton. 17^12 is too big.
# Let's check: maybe robots can be "parked" - once on shelter, do they stay?
# A robot on a shelter moves if the instruction is valid. So no parking.
# Hmm. But maybe the answer is just the max over robots? No.
print('This needs a smarter approach.')
# Let's compute, for each robot, the set of instruction sequences that reach
# its shelter, and find a common sequence. First, per-robot BFS over (pos)
# with the shared instruction.
