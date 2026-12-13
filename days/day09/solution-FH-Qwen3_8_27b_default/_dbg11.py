import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
g=solve_part2(data)
print('grid:')
for row in g: print(''.join(row))
print('any .:', any(c=='.' for row in g for c in row))
