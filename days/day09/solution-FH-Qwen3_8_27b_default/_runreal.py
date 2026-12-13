import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_global4.py').read().split('for name,f')[0])
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_run.py').read().split('for name,f')[0])
data=open('inputs/day09/puzzle_input.txt').read()
print('PART1:', total_time(part1_deduce([list(l) for l in data.splitlines()])))
t0=time.time()
res,nodes=solve(data, time_limit=180)
print('nodes',nodes,'time',round(time.time()-t0,2),'result',res if res is None else 'FOUND')
if res:
    g=finish(data,res)
    print('PART2:', total_time(g))
