from collections import deque
R={'T':['92tt9','2929t','TTt2T','ttt29','99t9t'],'t':['t9tt9','9t2tt','t9t9t','tt22t','9tt29'],'9':['92229','ttt9t','t2ttt','t9t29','9tt9t'],'2':['92299','222t2','222t2','9t222','29229']}
M={'T':['##.##','##..#','..#..','#...#','##.##'],'t':['##.##','##..#','..#..','#..##','##.##'],'9':['##.##','###.#','..#..','#.###','##.##'],'2':['##.##','#..##','..#..','##..#','##.##']}
def full(d):
 a=R['T']
 for _ in range(d):
  N=len(a);b=[]
  for i in range(N):
   for br in range(5):b.append(''.join(R[a[i][j]][br] for j in range(N)))
  a=b
 N=len(a);g=[]
 for i in range(N):
  for mr in range(5):g.append(''.join(M[a[i][j]][mr] for j in range(N)))
 return g
def bfs(g):
 h=len(g);w=len(g[0]);q=deque();d={}
 for y in range(h):
  if g[y][0]=='.':d[(0,y)]=0;q.append((0,y))
 ans=0
 while q:
  x,y=q.popleft();ds=d[(x,y)]
  if x==w-1:ans=ds;break
  for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
   xx,yy=x+dx,y+dy
   if 0<=xx<w and 0<=yy<h and g[yy][xx]=='.' and (xx,yy) not in d:d[(xx,yy)]=ds+1;q.append((xx,yy))
 return ans
for d in range(6):
 g=full(d);print(d,len(g),bfs(g))
