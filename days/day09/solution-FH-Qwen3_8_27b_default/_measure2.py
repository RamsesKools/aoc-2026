import sys
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
# extract functions only (cut at main)
code=src.split("if __name__")[0]
exec(code)
for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
    data=open(f).read()
    g=solve_part2(data)
    if g is None:
        print(name,'-> None')
    else:
        print(name,'->',total_time(g),'expected',exp,'OK' if total_time(g)==exp else 'FAIL')
        print('\n'.join(''.join(r) for r in g))
