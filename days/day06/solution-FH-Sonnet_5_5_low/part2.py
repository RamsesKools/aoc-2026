from collections import deque,defaultdict
def run(t,tg,q):
    g=defaultdict(set)
    for l in t.split():
        a,b=l.split('-')
        for x in b.split(','):
            g[int(a)].add(int(x));g[int(x)].add(int(a))
    def bfs(s):
        d={s:0};Q=deque([s])
        while Q:
            u=Q.popleft()
            for v in g[u]:
                if v not in d:d[v]=d[u]+1;Q.append(v)
        return d
    cs=[n for n in g if len(g[n])==2]
    A=cs[0];dA=bfs(A);L=max(dA.values())//2
    side=[c for c in cs if dA[c]==L]
    B,C=side;dB=bfs(B);dC=bfs(C)
    P={n:((dA[n]-dB[n]+L)//2,(dA[n]-dC[n]+L)//2) for n in g}
    for sw in(0,1):
     for sx in(1,-1):
      for sy in(1,-1):
        def T(p):
            x,y=p
            if sw:x,y=y,x
            return sx*x,sy*y
        o=[(tg[k][0]-T(P[k])[0],tg[k][1]-T(P[k])[1]) for k in tg]
        if len(set(o))==1:
            return [(T(P[n])[0]+o[0][0],T(P[n])[1]+o[0][1]) for n in q]
ex="7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
print(run(ex,{1:(11,20),2:(10,22),3:(12,20)},[7]))
print(run(open('inputs/day06/puzzle_input.txt').read(),{1:(47,30),2:(29,59),3:(56,35)},[2026]))
