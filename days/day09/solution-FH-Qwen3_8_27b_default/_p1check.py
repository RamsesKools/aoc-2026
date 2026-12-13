import sys
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
exec(src.split("if __name__")[0])
data=open('inputs/day09/puzzle_input.txt').read()
g=part1_deduce([list(l) for l in data.splitlines()])
dots=sum(1 for r in g for c in r if c=='.' or True and r is None) if False else sum(row.count('.') for row in g)
print('remaining dots after part1:',dots)
# total_time skipping dots
tot=0
for r in range(len(g)):
    for c in range(len(g[0])):
        t=g[r][c]
        if t=='#' or t=='.': continue
        tot+=BASE[t]*(1+r+1000*c)
print('PART1 (skip dots):',tot)
