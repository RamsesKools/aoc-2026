import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

# Question: once a robot is on its shelter, can we keep it there while others move?
# A robot on a shelter moves if the instruction is valid for it. To keep it on
# the shelter, every instruction must be invalid for it (wall or blocked).
# In broadcast mode we can't choose per-robot. So a robot on its shelter will
# keep moving unless the instruction is a wall for it.
# BUT: the puzzle says "robots can wait in shelters while other robots finish".
# So maybe a robot on a shelter is "safe" and doesn't need to move again?
# Re-read: "Robots don't all need to enter the shelter at the same time; robots
# can wait in shelters while other robots in the group finish their journey.
# However, robots still follow instructions while in a shelter; if a robot is
# in a shelter but receives an instruction it can follow, it will leave the
# shelter, and will need to be instructed to return to it."
# So a robot on a shelter WILL move if the instruction is valid. It does NOT
# stay put. So we need ALL robots on shelters SIMULTANEOUSLY at the end.
# This means the final state must have all robots on shelters, and the last
# instruction must not move any robot off its shelter... but actually the last
# instruction IS what puts them there. After the last instruction, all robots
# are on shelters. Good.
# So the problem is: find shortest word w such that applying w to the joint
# state puts every robot on a shelter (distinct shelters, but robots are in
# separate components so each robot has its own shelter).
# The joint state space is the product. Too big for BFS.
# BUT: each robot's motion is independent given the instruction! Because robots
# are in separate components, a robot's move depends only on its own position
# and the instruction. So the joint transition is: apply the same instruction
# to each robot independently. This is exactly a product automaton.
# The shortest word driving all 12 robots to their goals simultaneously.
# This is like finding a common "synchronizing word". 
# Key insight: each robot's reachable positions form a small graph (17 nodes).
# The instruction sequence is shared. We want the shortest sequence that brings
# each robot to its goal. Since they're independent, this is the product of 12
# small automata. BFS over the product is 17^12 ~ 5.8e14, too big.
# However, maybe the answer is bounded and we can use IDA* or bidirectional.
# Let's first compute, for each robot, the shortest sequence to its goal and
# the set of positions.
for i, (r, sh) in enumerate(zip(sorted(robots), sorted(shelters))):
    dist = {r: 0}
    q = deque([r])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (x+dx, y+dy)
            if n in walk and n not in dist:
                dist[n] = dist[(x,y)] + 1
                q.append(n)
    print(f'robot {r} -> shelter {sh}: {dist.get(sh)} steps, {len(dist)} positions')
