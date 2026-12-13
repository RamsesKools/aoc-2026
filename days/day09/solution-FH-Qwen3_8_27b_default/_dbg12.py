import sys, collections
sys.setrecursionlimit(100000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt').read()
raw=data.splitlines();cols=max(len(l) for l in raw);grid=[list(l.ljust(cols)) for l in raw];part1_deduce(grid);rows=len(grid)
print('part1-deduced ex3:')
for r in range(rows): print(''.join(grid[r]))
vid=[[None]*cols for _ in range(rows)];pos=[]
for r in range(rows):
    for c in range(cols):
        if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
N=len(pos);ports=[[None]*4 for _ in range(N)]
for i,(r,c,sh) in enumerate(pos):
    for di,d in enumerate(DIRS):
        dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
        if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
free_set=set(i for i in range(N) if pos[i][2]=='.');free=[i for i in free_set]
need={i:2 for i in free}
for i in free:
    for di,d in enumerate(DIRS):
        j=ports[i][di]
        if j is None or j in free_set: continue
        op=NEIGHBOR[d][2]
        if op in CONNECTS[pos[j][2]]: need[i]-=1
# The known solution
sol=["F7F-7F7F-7","|||FJ||L7|","||||FJL-J|","|LJLJF---J","L--7#L---7","F--JF-7F7|","|F7#L7||||","|||F7|LJLJ","|||||L---7","LJLJL----J"]
# Check the known solution restricted to a free component is a valid b-matching
# Build known on-edges
kon=set()
for r in range(rows):
    for c in range(cols):
        sh=sol[r][c]
        if sh=='#':continue
        for d in CONNECTS[sh]:
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and sol[nr][nc]!='#':
                kon.add(frozenset((vid[r][c],vid[nr][nc])))
# For a free component (the size-23 one), check
# Let's check overall: does known solution satisfy degree-2 at every free vertex per our need?
# need[v] = forced fixed connections. In known solution, free-v free-neighbor on-count should = need[v].
for i in free:
    oc=0
    for di,d in enumerate(DIRS):
        j=ports[i][di]
        if j is not None and j in free_set and frozenset((i,j)) in kon:
            oc+=1
    if oc!=need[i]:
        print('vertex',i,pos[i],'need',need[i],'known free-neighbor on-count',oc,'MISMATCH')
print('check done')
# count free-free on edges in known
ff_on=sum(1 for e in kon if e[0] in free_set and e[1] in free_set)
print('free-free on edges in known solution:',ff_on,'sum need:',sum(need.values()),'should match (each ff on contributes 2):',2*ff_on)
