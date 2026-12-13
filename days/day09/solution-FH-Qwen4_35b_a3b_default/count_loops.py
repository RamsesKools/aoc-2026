import sys, time
sys.setrecursionlimit(300000)
from solve import DIRS, PIECES, BASE, read_grid, print_time
rows=[[ch for ch in l] for l in read_grid('/Users/ramses.kools/orca/workspaces/aoc-2026/day09-FH-Qwen4_35b_a3b_default/inputs/day09/puzzle_input.txt')]
H=len(rows); W=len(rows[0])
free=[(r,c) for r in range(H) for c in range(W) if rows[r][c]!='#']
adj={(r,c):[(r+DIRS[d][0],c+DIRS[d][1]) for d in DIRS
            if 0<=r+DIRS[d][0]<H and 0<=c+DIRS[d][1]<W and rows[r+DIRS[d][0]][c+DIRS[d][1]]!='#']
     for r,c in free}
total=len(free)
def fits(cell,prev,nxt):
    ch=rows[cell[0]][cell[1]]
    if ch not in BASE: return True
    pair=set()
    for t in (prev,nxt):
        if t is None: continue
        for d in DIRS:
            if (cell[0]+DIRS[d][0],cell[1]+DIRS[d][1])==t: pair.add(d)
    return pair<=set(PIECES[ch])
def cut_off(path,vis):
    unv=[c for c in free if c not in vis]
    if not unv: return False
    reach=set(); stack=[path[-1]]
    while stack:
        cell=stack.pop()
        for n in adj[cell]:
            if n not in vis and n not in reach:
                reach.add(n); stack.append(n)
    return len(reach)!=len(unv)
SHAPES={frozenset(v):k for k,v in PIECES.items()}
sols=[]
nodes=[0]
def dfs(path,vis):
    nodes[0]+=1
    if nodes[0]%100000==0:
        print('nodes',nodes[0],'depth',len(path),flush=True)
    if nodes[0]>5000000: raise StopIteration
    if len(path)==total:
        f,l=path[0],path[-1]
        if abs(f[0]-l[0])+abs(f[1]-l[1])==1 and fits(l,path[-2],f):
            sols.append(list(path))
        return
    head=path[-1]
    opts=[n for n in adj[head] if n not in vis]
    opts.sort(key=lambda c:(sum(1 for n in adj[c] if n not in vis and n!=head),c))
    for n in opts:
        if not fits(head, path[-2] if len(path)>1 else None, n): continue
        vis.add(n); path.append(n)
        if not cut_off(path,vis) and dfs(path,vis): pass
        path.pop(); vis.discard(n)
s=free[0]
t=time.time()
try:
    dfs([s],{s})
except StopIteration:
    pass
print('solutions',len(sols),'nodes',nodes[0],'time',round(time.time()-t,2),flush=True)
costs=set()
for p in sols:
    grid=[['#']*W for _ in range(H)]
    n=len(p)
    for i in range(n):
        r,c=p[i]; pr,nx=p[i-1],p[(i+1)%n]
        pair=set()
        for t2 in (pr,nx):
            for d in DIRS:
                if (r+DIRS[d][0],c+DIRS[d][1])==t2: pair.add(d)
        grid[r][c]=SHAPES[frozenset(pair)]
    costs.add(print_time(grid))
print('distinct costs',costs,flush=True)
