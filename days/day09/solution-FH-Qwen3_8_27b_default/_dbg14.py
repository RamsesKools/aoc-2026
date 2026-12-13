import sys, collections
sys.setrecursionlimit(200000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
data=open('inputs/day09/puzzle_input.txt').read()
g=solve_part2(data)
print('returned None?',g is None)
if g is not None:
    # find . cells
    dots=[(r,c) for r in range(len(g)) for c in range(len(g[0])) if g[r][c]=='.']
    print('num remaining dots',len(dots),'sample',dots[:10])
