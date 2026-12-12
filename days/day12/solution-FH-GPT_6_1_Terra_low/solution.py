import re, heapq
from collections import deque
from pathlib import Path

def parse(s):
 return {a:(b.splitlines(),c.strip().splitlines()) for a,b,c in re.findall(r'Room "(.)":\s*([\w\n]+?)\n\n([.#\n]+)',s)}

def base(grid):
 n=len(grid); m=n//2; points=[(0,m),(m,n-1),(n-1,m),(m,0)]; out=[]
 for start in points:
  q=deque([start]); d={start:0}
  while q:
   x,y=q.popleft()
   for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
    p=x+dx,y+dy
    if 0<=p[0]<n and 0<=p[1]<n and grid[p[0]][p[1]]=='.' and p not in d:
     d[p]=d[x,y]+1; q.append(p)
  out.append([d.get(p,10**100) for p in points])
 return out

def combine(layout, costs):
 n=len(layout); size=n*n*4; adj=[[] for _ in range(size)]
 for x in range(n):
  for y in range(n):
   idx=(x*n+y)*4; c=costs[layout[x][y]]
   for a in range(4):
    for b in range(4):
     if a!=b: adj[idx+a].append((idx+b,c[a][b]))
   if x+1<n:
    j=((x+1)*n+y)*4; adj[idx+2].append((j,1)); adj[j].append((idx+2,1))
   if y+1<n:
    j=(x*n+y+1)*4; adj[idx+1].append((j+3,1)); adj[j+3].append((idx+1,1))
 def distances(starts):
  dist=[10**100]*size; q=[]
  for i in starts: dist[i]=0; heapq.heappush(q,(0,i))
  while q:
   d,i=heapq.heappop(q)
   if d!=dist[i]: continue
   for j,w in adj[i]:
    z=d+w
    if z<dist[j]: dist[j]=z; heapq.heappush(q,(z,j))
  return dist
 m=n//2; pts=[m*4, (m*n+n-1)*4+1, ((n-1)*n+m)*4+2, m*n*4+3]
 out=[[distances([i])[j] for j in pts] for i in pts]
 d=distances([(x*n)*4+3 for x in range(n)])
 return out,min(d[(x*n+n-1)*4+1] for x in range(n))

def solve(rooms,depth):
 c={k:base(v[1]) for k,v in rooms.items()}
 for i in range(depth+1):
  nextc={}; crossings={}
  for k,(layout,_) in rooms.items(): nextc[k],crossings[k]=combine(layout,c)
  c=nextc
  print(i,crossings['T'])
 return crossings['T']

if __name__=='__main__':
 import sys
 s=Path(sys.argv[1] if len(sys.argv)>1 else 'inputs/day12/puzzle_input.txt').read_text()
 solve(parse(s),int(sys.argv[2]) if len(sys.argv)>2 else 8)
