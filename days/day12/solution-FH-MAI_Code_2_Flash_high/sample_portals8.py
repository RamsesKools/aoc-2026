import heapq
R={'T':['92tt9','2929t','TTt2T','ttt29','99t9t'],'t':['t9tt9','9t2tt','t9t9t','tt22t','9tt29'],'9':['92229','ttt9t','t2ttt','t9t29','9tt9t'],'2':['92299','222t2','222t2','9t222','29229']}
M={'T':['##.##','##..#','..#..','#...#','##.##'],'t':['##.##','##..#','..#..','#..##','##.##'],'9':['##.##','###.#','..#..','#.###','##.##'],'2':['##.##','#..##','..#..','##..#','##.##']}
def base_dist(m):
 p=[(0,2),(2,4),(4,2),(2,0)];a=[[0]*4 for _ in range(4)]
 for s,(sy,sx) in enumerate(p):
  d=[[-1]*5 for _ in range(5)];d[sy][sx]=0;q=[(sy,sx)]
  while q:
   y,x=q.pop()
   for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
    yy,xx=y+dy,x+dx
    if 0<=yy<5 and 0<=xx<5 and m[yy][xx]=='.' and d[yy][xx]<0:d[yy][xx]=d[y][x]+1;q.append((yy,xx))
  for t,(y,x) in enumerate(p):a[s][t]=d[y][x]
 return a
L={n:base_dist(m) for n,m in M.items()}
for depth in range(1,9):
 N={}
 for name in R:
  rec=R[name];g=[[] for _ in range(5*5*4)]
  def nd(i,j,s):return (i*5+j)*4+s
  for i in range(5):
   for j in range(5):
    z=(i*5+j)*4;sub=L[rec[i][j]]
    for a in range(4):
     for b in range(4):
      if sub[a][b]>=0:g[z+a].append((z+b,sub[a][b]))
  for i in range(5):
   for j in range(4):
    l=(i*5+j)*4;r=(i*5+j+1)*4;g[l+1].append((r+3,1));g[r+3].append((l+1,1))
  for i in range(4):
   for j in range(5):
    t=(i*5+j)*4;b=((i+1)*5+j)*4;g[t+2].append((b+0,1));g[b+0].append((t+2,1))
  outer=[nd(0,2,0),nd(2,4,1),nd(4,2,2),nd(2,0,3)]
  ans=[[0]*4 for _ in range(4)]
  for s,src in enumerate(outer):
   d=[10**18]*100;d[src]=0;q=[(0,src)]
   while q:
    ds,u=heapq.heappop(q)
    if ds!=d[u]:continue
    for v,w in g[u]:
     nds=ds+w
     if nds<d[v]:d[v]=nds;heapq.heappush(q,(nds,v))
   for t,dst in enumerate(outer):ans[s][t]=d[dst]
  N[name]=ans
 L=N
 print(depth,L['T'][3][1])
