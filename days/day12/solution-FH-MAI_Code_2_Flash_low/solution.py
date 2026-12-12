import heapq, re
from pathlib import PurePath

N=19
B=76
INF=10**18

def lid(r): return r

def rid(r): return 19+r

def tid(c): return 38+c

def bid(c): return 57+c

text=open('inputs/day12/puzzle_input.txt').read()
rooms={}
for m in re.finditer(r'^Room "(.)":\n', text, re.M):
    pos=m.end()
    while pos<len(text) and text[pos]=='\n': pos+=1
    rec=[]
    for _ in range(N):
        line=text[pos:text.find('\n',pos)]
        rec.append(line)
        pos=text.find('\n',pos)+1
    while pos<len(text) and text[pos]=='\n': pos+=1
    mund=[]
    for _ in range(N):
        line=text[pos:text.find('\n',pos)]
        mund.append(line)
        pos=text.find('\n',pos)+1
    rooms[m.group(1)]=(rec,mund)

# Leaf summaries
leaf={}
for c,(_,g) in rooms.items():
    d=[[INF]*B for _ in range(B)]
    for src in range(B):
        if src<N: y,x=src,0
        elif src<38: y,x=src-19,18
        elif src<57: y,x=0,src-38
        else: y,x=18,src-57
        if g[y][x]!='.': continue
        dist=[[INF]*N for _ in range(N)]
        dist[y][x]=0
        q=[(0,y,x)]
        while q:
            du,yy,xx=heapq.heappop(q)
            if du!=dist[yy][xx]: continue
            for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
                ny,nx=yy+dy,xx+dx
                if 0<=ny<N and 0<=nx<N and g[ny][nx]=='.' and du+1<dist[ny][nx]:
                    dist[ny][nx]=du+1
                    heapq.heappush(q,(du+1,ny,nx))
        for r in range(N):
            if g[r][0]=='.': d[src][lid(r)]=dist[r][0]
            if g[r][18]=='.': d[src][rid(r)]=dist[r][18]
        for col in range(N):
            if g[0][col]=='.': d[src][tid(col)]=dist[0][col]
            if g[18][col]=='.': d[src][bid(col)]=dist[18][col]
    leaf[c]=d

summaries={0:leaf}

def build(depth):
    prev=summaries[depth-1]
    out={}
    for c,(g,_) in rooms.items():
        d=[[INF]*B for _ in range(B)]
        for src in range(B):
            if src<N: by,bx,local=src,0,src
            elif src<38: by,bx,local=src-19,18,src
            elif src<57: by,bx,local=0,src-38,src
            else: by,bx,local=18,src-57,src

            child=prev[g[by][bx]]
            if all(child[local][k]==INF for k in range(B)):
                continue

            dist=[INF]*(N*N*B)
            def idx(y,x,k): return (y*N+x)*B+k
            st=idx(by,bx,local)
            dist[st]=0
            q=[(0,st)]
            while q:
                du,u=heapq.heappop(q)
                if du!=dist[u]: continue
                k=u%B
                pos=u//B
                yy,xx=divmod(pos,N)
                cs=prev[g[yy][xx]]
                base=du
                for kk in range(B):
                    w=cs[k][kk]
                    if w<INF:
                        v=idx(yy,xx,kk)
                        if base+w<dist[v]:
                            dist[v]=base+w
                            heapq.heappush(q,(base+w,v))

                if k<N:
                    ny,nx=yy,xx-1
                    nk=rid(k)
                elif k<38:
                    ny,nx=yy,xx+1
                    nk=lid(k-19)
                elif k<57:
                    ny,nx=yy-1,xx
                    nk=bid(k-38)
                else:
                    ny,nx=yy+1,xx
                    nk=tid(k-57)
                target_open=False
                if 0<=ny<N and 0<=nx<N:
                    ts=prev[g[ny][nx]]
                    target_open=(any(ts[nk][kk]<INF for kk in range(B)) or
                                 any(ts[kk][nk]<INF for kk in range(B)))
                # The current block also needs an open current boundary cell.
                current_open=(any(cs[k][kk]<INF for kk in range(B)) or
                              any(cs[kk][k]<INF for kk in range(B)))
                if target_open and current_open:
                    v=idx(ny,nx,nk)
                    if du+1<dist[v]:
                        dist[v]=du+1
                        heapq.heappush(q,(du+1,v))

            for r in range(N): d[src][lid(r)]=dist[idx(r,0,lid(r))]
            for r in range(N): d[src][rid(r)]=dist[idx(r,18,rid(r))]
            for c0 in range(N): d[src][tid(c0)]=dist[idx(0,c0,tid(c0))]
            for c0 in range(N): d[src][bid(c0)]=dist[idx(18,c0,bid(c0))]
        out[c]=d
    summaries[depth]=out
    print('depth',depth)

for depth in range(1,9):
    build(depth)
    if depth == 1:
        tt=summaries[1]['T']
        aa=min(tt[l][19+r] for l in range(N) for r in range(N))
        print('depth1 answer',aa)
    if depth == 2:
        tt=summaries[2]['T']
        aa=min(tt[l][19+r] for l in range(N) for r in range(N))
        print('depth2 answer',aa)
    if depth >= 1:
        tt=summaries[depth]['T']
        aa=min(tt[l][19+r] for l in range(N) for r in range(N))
        print('depth7 answer',aa)

top=summaries[8]['T']
ans=min(top[l][19+r] for l in range(N) for r in range(N))
print(ans)
