from pathlib import Path
from collections import deque

SHAPES = {'|': 5, '-': 10, 'F': 6, '7': 12, 'L': 3, 'J': 9}
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
DELTA = ((-1,0),(0,1),(1,0),(0,-1)); OPP=(2,3,0,1)
ALL=(1<<6)-1

def solve(rows):
 h,w=len(rows),len(rows[0]); n=h*w
 # Domains are bitsets, shape bit ordering follows SHAPES insertion order.
 syms=list(SHAPES); masks=[SHAPES[s] for s in syms]; costs=[COST[s] for s in syms]
 dirs=[[bool(m&(1<<d)) for d in range(4)] for m in masks]
 adj=[[-1]*4 for _ in range(n)]
 for r in range(h):
  for c in range(w):
   v=r*w+c
   for d,(dr,dc) in enumerate(DELTA):
    rr,cc=r+dr,c+dc
    if 0<=rr<h and 0<=cc<w: adj[v][d]=rr*w+cc
 dom=[]; vertices=[]
 for r,row in enumerate(rows):
  for c,ch in enumerate(row):
   if ch=='#': dom.append(0); continue
   vertices.append(r*w+c)
   dom.append(1<<syms.index(ch) if ch in SHAPES else ALL)
 count=len(vertices)
 # precompute support masks for every direction, candidate shape
 def propagate(a):
  q=deque((v,d) for v in vertices for d in range(4))
  while q:
   v,d=q.popleft(); u=adj[v][d]; old=a[v]
   if not old: continue
   nu=a[u] if u>=0 else 0; keep=0
   for i in range(6):
    if old>>i&1:
     edge=dirs[i][d]
     if (u<0 and not edge) or (u>=0 and nu==0 and not edge) or (u>=0 and nu!=0 and any(nu>>j&1 and dirs[j][OPP[d]]==edge for j in range(6))):
      keep|=1<<i
   if keep!=old:
    if not keep:return False
    a[v]=keep
    for e in range(4):
     x=adj[v][e]
     if x>=0 and x!=u:q.append((x,OPP[e]))
  # Forbid an edge that completes a proper circuit among already fixed cells.
  # Repeat after changes to singleton domains.
  while True:
   par=list(range(n)); size=[0]*n
   for v in vertices:size[v]=1
   def find(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
   # Fixed edges, process once.
   bad=None
   for v in vertices:
    if a[v].bit_count()!=1: continue
    i=a[v].bit_length()-1
    for d in range(4):
     u=adj[v][d]
     if u>=0 and v<u and dirs[i][d]:
      x,y=find(v),find(u)
      if x==y:
       if size[x]!=count: bad=(v,d); break
      else: par[y]=x;size[x]+=size[y]
    if bad: break
   if bad:
    # contradiction when a fixed edge closes a small cycle
    return False
   # prune candidate pair that would close cycle in current fixed-edge forest
   altered=False
   for v in vertices:
    if a[v].bit_count()==1: continue
    old=a[v]; keep=old
    for i in range(6):
     if not old>>i&1:continue
     for d in range(4):
      u=adj[v][d]
      if u<0 or not dirs[i][d] or a[u].bit_count()!=1: continue
      # An edge between two fixed components only closes when other side already connected.
      # Conservative pruning is handled by cycle checks after full assignments.
    if keep!=old: a[v]=keep;altered=True
   if not altered: break
  return True

 def check_cycle(a):
  # Reject any completed cycle that omits vertices; a degree-two component
  # with every edge fixed is already a closed circuit.
  seen=set(); stack=[vertices[0]]
  while stack:
   v=stack.pop()
   if v in seen:continue
   seen.add(v); i=a[v].bit_length()-1
   for d in range(4):
    u=adj[v][d]
    if u>=0 and dirs[i][d]:stack.append(u)
  return len(seen)==count

 def search(a):
  if not propagate(a):return None
  undecided=[v for v in vertices if a[v].bit_count()>1]
  if not undecided:return a if check_cycle(a) else None
  v=min(undecided,key=lambda x:a[x].bit_count())
  choices=[i for i in range(6) if a[v]>>i&1]
  for i in choices:
   b=a.copy();b[v]=1<<i
   ans=search(b)
   if ans is not None:return ans
  return None
 ans=search(dom)
 if ans is None: raise ValueError('No valid single circuit found')
 return sum(costs[a[v].bit_length()-1]*(1+v//w+1000*(v%w)) for v in vertices for a in [ans])

if __name__=='__main__':
 print(solve(Path('inputs/day09/puzzle_input.txt').read_text().splitlines()))
