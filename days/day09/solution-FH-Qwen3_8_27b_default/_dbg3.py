import sys, collections, time
sys.setrecursionlimit(200000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
M=len(ff)
floc={i:k for k,i in enumerate(free)};L=len(free)
fadj=collections.defaultdict(list)
for ei,(a,b) in enumerate(ff):
    fadj[floc[a]].append((floc[b],ei));fadj[floc[b]].append((floc[a],ei))
lneed=[need[i] for i in free]
base_deg=[0]*N; forced_edges=[]
for i in range(N):
    for di,d in enumerate(DIRS):
        j=ports[i][di]
        if j is None or i>j: continue
        if i in free_set and j in free_set: continue
        on=False
        if i in free_set: on= NEIGHBOR[d][2] in CONNECTS[pos[j][2]]
        elif j in free_set: on= NEIGHBOR[d][2] in CONNECTS[pos[i][2]]
        else: on= (NEIGHBOR[d][2] in CONNECTS[pos[i][2]]) and (NEIGHBOR[d][2] in CONNECTS[pos[j][2]])
        if on:
            base_deg[i]+=1; base_deg[j]+=1; forced_edges.append((i,j))
print('N',N,'forced_edges',len(forced_edges),'free-free edges',M,'sum lneed',sum(lneed),'(should=2*M=)',2*M)
# Build full expected solution and count
# The expected ex1 solution:
sol="""F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
# verify single cycle: count edges
g=[list(l) for l in sol.splitlines()]
# total on-edges in this solution = N/... each vertex degree 2 => edges=N
# count forced + free-free that match
# Check: is forced_edges a forest?
parent=list(range(N))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
    return x
for a,b in forced_edges:
    ra,rb=find(a),find(b)
    if ra==rb:
        print('CYCLE in forced_edges!',a,b)
        break
else:
    print('forced_edges is a forest (good)')
# Check degrees: each vertex degree from forced + needed
print('sample lneed', lneed[:5], 'need', [need[i] for i in free[:5]])
