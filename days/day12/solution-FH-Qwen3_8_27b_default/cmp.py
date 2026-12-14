import heapq
from collections import deque
ex='''Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
'''
def parse_rooms(text):
    rooms={}; lines=text.strip().split('\n'); i=0
    while i<len(lines):
        if lines[i].startswith('Room "'):
            name=lines[i][6]; i+=1
            while i<len(lines) and lines[i].strip()=='':i+=1
            template=[]
            while i<len(lines) and lines[i].strip()!='':
                template.append(list(lines[i].strip())); i+=1
            while i<len(lines) and lines[i].strip()=='':i+=1
            shape=[]
            while i<len(lines) and lines[i].strip()!='':
                shape.append(list(lines[i].strip())); i+=1
            rooms[name]={'template':template,'shape':shape}
        else: i+=1
    return rooms
rooms=parse_rooms(ex)

# ---- matrix approach ----
SIDES=['N','E','S','W']
def shape_matrix(shape):
    n=len(shape)
    ns=[c for c in range(n) if shape[0][c]=='.']
    sS=[c for c in range(n) if shape[n-1][c]=='.']
    wS=[r for r in range(n) if shape[r][0]=='.']
    eS=[r for r in range(n) if shape[r][n-1]=='.']
    doors={'N':(0,ns[0]),'E':(eS[0],n-1),'S':(n-1,sS[0]),'W':(wS[0],0)}
    M=[[10**9]*4 for _ in range(4)]
    for s in range(4):
        sy,sx=doors[SIDES[s]]
        dist=[[10**9]*n for _ in range(n)]; dq=deque([(sy,sx)]); dist[sy][sx]=0
        while dq:
            y,x=dq.popleft()
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny,nx=y+dy,x+dx
                if 0<=ny<n and 0<=nx<n and shape[ny][nx]=='.' and dist[ny][nx]>dist[y][x]+1:
                    dist[ny][nx]=dist[y][x]+1; dq.append((ny,nx))
        for t in range(4):
            ty,tx=doors[SIDES[t]]; M[s][t]=dist[ty][tx]
    return M
def expand_level(rooms,M):
    B=len(rooms[next(iter(rooms))]['template']); mid=(B-1)//2
    outer={'N':(0,mid,0),'E':(mid,B-1,1),'S':(B-1,mid,2),'W':(mid,0,3)}
    newM={}
    for c in rooms:
        tmpl=rooms[c]['template']
        def nid(i,j,s): return (i*B+j)*4+s
        Nnodes=B*B*4; adj=[dict() for _ in range(Nnodes)]
        def ae(a,b,w):
            if w<adj[a].get(b,10**18): adj[a][b]=w; adj[b][a]=w
        for i in range(B):
            for j in range(B):
                Msub=M[tmpl[i][j]]
                for a in range(4):
                    for b in range(4):
                        ae(nid(i,j,a),nid(i,j,b),Msub[a][b])
                if j+1<B: ae(nid(i,j,1),nid(i,j+1,3),1)
                if i+1<B: ae(nid(i,j,2),nid(i+1,j,0),1)
        Mc=[[10**18]*4 for _ in range(4)]
        for s in range(4):
            src=nid(*outer[SIDES[s]]); dist=[10**18]*Nnodes; dist[src]=0; pq=[(0,src)]
            while pq:
                d,u=heapq.heappop(pq)
                if d>dist[u]: continue
                for v,w in adj[u].items():
                    if dist[v]>d+w: dist[v]=d+w; heapq.heappush(pq,(dist[v],v))
            for t in range(4): Mc[s][t]=dist[nid(*outer[SIDES[t]])]
        newM[c]=Mc
    return newM
def matrix_answer(rooms,k):
    M={c:shape_matrix(rooms[c]['shape']) for c in rooms}
    for _ in range(k):
        M=expand_level(rooms,M)
    return M['T'][3][1]

# ---- full BFS for small levels ----
def build_full_flat(rooms,n_exp):
    grid=[list(row) for row in rooms['T']['template']]
    bsz=len(rooms[next(iter(rooms))]['template'])
    for _ in range(n_exp):
        H=len(grid);W=len(grid[0]);ng=[[None]*(W*bsz) for _ in range(H*bsz)]
        for yy in range(H):
            for xx in range(W):
                tmpl=rooms[grid[yy][xx]]['template']
                for i in range(bsz):
                    ri=yy*bsz+i
                    for j in range(bsz):
                        ng[ri][xx*bsz+j]=tmpl[i][j]
        grid=ng
    H=len(grid);W=len(grid[0]);ssize=len(rooms[next(iter(rooms))]['shape'])
    FW=W*ssize;FH=H*ssize
    flat=bytearray([35]*(FH*FW))
    for yy in range(H):
        for xx in range(W):
            shape=rooms[grid[yy][xx]]['shape']
            for i in range(ssize):
                srow=shape[i];fr=yy*ssize+i
                for j in range(ssize):
                    flat[fr*FW+xx*ssize+j]=ord(srow[j])
    return flat,FH,FW
def bfs_lr(flat,FH,FW):
    dist=[-1]*(FH*FW);dq=deque()
    for y in range(FH):
        idx=y*FW
        if flat[idx]==46: dist[idx]=0;dq.append(idx)
    while dq:
        p=dq.popleft();y=p//FW;x=p%FW
        if x==FW-1: return dist[p]
        if y>0:
            q=p-FW
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1;dq.append(q)
        if y<FH-1:
            q=p+FW
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1;dq.append(q)
        if x>0:
            q=p-1
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1;dq.append(q)
        if x<FW-1:
            q=p+1
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1;dq.append(q)
    return -1

print("Matrix answers (k = number of expand_levels, k=1 means 0 recursive exp):")
for k in [1,2,3,4,5,6,7,8,9]:
    print(f"  k={k} (recursive exp {k-1}): {matrix_answer(rooms,k)}")
print()
print("Full BFS ground truth (recursive exp e):")
for e in [0,1,2,3]:
    flat,FH,FW=build_full_flat(rooms,e)
    print(f"  recursive exp {e} (=matrix k={e+1}): {bfs_lr(flat,FH,FW)}  grid {FH}x{FW}")
print()
print("Target: recursive exp 8 = matrix k=9 =", matrix_answer(rooms,9))
