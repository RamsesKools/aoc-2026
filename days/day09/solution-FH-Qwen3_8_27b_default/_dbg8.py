import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
# print ports and need for a few free and fixed
for i in [8,13,14,19,21,25]:
    print(i,pos[i], 'ports',{DIRS[d]:ports[i][d] for d in range(4)})
# Recompute forced manually with explicit check
print('--- manual forced ---')
cnt=0
for i in range(N):
    for di in range(4):
        j=ports[i][di]
        if j is None or i>=j: continue
        if i in free_set and j in free_set: continue
        d=DIRS[di]; op=NEIGHBOR[d][2]
        if i in free_set:
            on= op in CONNECTS[pos[j][2]]
        elif j in free_set:
            on= op in CONNECTS[pos[i][2]]
        else:
            on= op in CONNECTS[pos[i][2]] and op in CONNECTS[pos[j][2]]
        if on: cnt+=1
print('manual forced',cnt)
# Now check: what is the part1-deduced grid shapes? maybe build returns the ORIGINAL not deduced
print('grid after build:')
for r in range(rows): print(''.join(grid[r]))
