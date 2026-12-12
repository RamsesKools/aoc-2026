import importlib.util,heapq
s=importlib.util.spec_from_file_location('sol','days/day12/solution-FH-GPT_6_1_Terra_low/solution.py'); m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
r=m.parse(open('inputs/day12/puzzle_input.txt').read()); c={k:m.base(v[1]) for k,v in r.items()}; top=r['T'][0]; n=len(top); N=n*n
layout=[''.join(r[ch][0][i] for ch in row) for row in top for i in range(n)]
D=[10**30]*(N*N*4); q=[]
for x in range(N):
 i=(x*N)*4+3;D[i]=0;heapq.heappush(q,(0,i))
while q:
 d,i=heapq.heappop(q)
 if d!=D[i]:continue
 cell,a=divmod(i,4);x,y=divmod(cell,N)
 if y==N-1 and a==1: print('exact',d);break
 for b,w in enumerate(c[layout[x][y]][a]):
  j=cell*4+b; z=d+w
  if z<D[j]:D[j]=z;heapq.heappush(q,(z,j))
 dx,dy=[(-1,0),(0,1),(1,0),(0,-1)][a];xx,yy=x+dx,y+dy
 if 0<=xx<N and 0<=yy<N:
  j=(xx*N+yy)*4+(a+2)%4
  if d+1<D[j]:D[j]=d+1;heapq.heappush(q,(d+1,j))
