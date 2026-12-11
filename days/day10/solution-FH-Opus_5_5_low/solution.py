import sys
from collections import deque
from functools import lru_cache
from math import prod

def solve_region(g):
    cells = {(r,c):ch for r,l in enumerate(g) for c,ch in enumerate(l)}
    robots=[p for p,ch in cells.items() if ch=='@']
    shel=[p for p,ch in cells.items() if ch=='S']
    D=[]
    for s in robots:
        d={s:0};q=deque([s])
        while q:
            r,c=q.popleft()
            for n in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
                if cells.get(n,'#')!='#' and n not in d:
                    d[n]=d[(r,c)]+1;q.append(n)
        D.append([d.get(t,10**9) for t in shel])
    @lru_cache(None)
    def f(i,mask):
        if i==len(robots): return 0
        return min(D[i][j]+f(i+1,mask|1<<j) for j in range(len(shel)) if not mask>>j&1)
    return f(0,0)

def main(path):
    regs=[b.split('\n') for b in open(path).read().strip().split('\n\n')]
    vals=[solve_region(g) for g in regs]
    print(vals); print(prod(vals))

main(sys.argv[1] if len(sys.argv)>1 else 'inputs/day10/puzzle_input.txt')
