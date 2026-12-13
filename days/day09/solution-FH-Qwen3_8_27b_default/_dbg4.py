import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
print('N',N,'free',len(free),'M(ff)',len(ff))
# The known ex1 solution
sol="""F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
gsol=[list(l) for l in sol.splitlines()]
# For each free vertex, print its 4 neighbor shapes and the known on-directions
for i in free:
    r,c,sh=pos[i]
    nb=[]
    for di,d in enumerate(DIRS):
        j=ports[i][di]
        if j is None: nb.append(('.'))
        else: nb.append(pos[j][2] if j not in free_set else 'free')
    # known on directions in solution
    shs=gsol[r][c]
    on=set()
    for di,d in enumerate(DIRS):
        if d in CONNECTS[shs]: on.add(d)
    print(i,pos[i], 'need=',need[i], 'neighbors',dict(zip(DIRS,nb)),'known_shape',shs,'known_on',sorted(on))
