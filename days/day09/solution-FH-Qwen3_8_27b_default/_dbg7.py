import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
print('N',N,'free',len(free),'M',len(ff),'cols',cols,'rows',rows)
forced=set()
for i in range(N):
    for di in range(4):
        j=ports[i][di]
        if j is None or i>j: continue
        if i in free_set and j in free_set: continue
        on=False
        if i in free_set: on= NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]]
        elif j in free_set: on= NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[i][2]]
        else: on= (NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[i][2]]) and (NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]])
        if on: forced.add(frozenset((i,j)))
print('forced count',len(forced))
# print forced edges with positions
for e in sorted(forced):
    a,b=sorted(e)
    print(' ',a,pos[a][:2],b,pos[b][:2])
print('ff edges:')
for ei,(a,b) in enumerate(ff):
    print(' ',ei,a,pos[a][:2],b,pos[b][:2])
