import sys
from fractions import Fraction as F
from collections import defaultdict, deque
def solve(text,P,target):
    g=defaultdict(set)
    for l in text.split():
        a,b=l.split('-')
        for x in b.split(','): g[a].add(x); g[x].add(a)
    def bfs(s):
        d={s:0};q=deque([s])
        while q:
            u=q.popleft()
            for v in g[u]:
                if v not in d: d[v]=d[u]+1;q.append(v)
        return d
    cs=[n for n in g if len(g[n])==2]
    d0=bfs(cs[0]); L=max(d0.values())//2
    a,b=[c for c in cs if d0[c]==L]
    dA,dB=bfs(a),bfs(b)
    pos={n:((d0[n]-dA[n]+L)//2,(d0[n]-dB[n]+L)//2) for n in g}
    p1,p2,p3=[pos[k] for k in '123']; q1,q2,q3=P
    u=(p2[0]-p1[0],p2[1]-p1[1]); v=(p3[0]-p1[0],p3[1]-p1[1])
    U=(q2[0]-q1[0],q2[1]-q1[1]); V=(q3[0]-q1[0],q3[1]-q1[1])
    det=F(u[0]*v[1]-u[1]*v[0])
    # M = [U V] * inv([u v])
    inv=[[v[1]/det,-v[0]/det],[-u[1]/det,u[0]/det]]
    M=[[U[i]*inv[0][j]+V[i]*inv[1][j] for j in range(2)] for i in range(2)]
    p=pos[target]; r=(p[0]-p1[0],p[1]-p1[1])
    return tuple(q1[i]+M[i][0]*r[0]+M[i][1]*r[1] for i in range(2)), M
ex="7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
print(solve(ex,[(11,20),(10,22),(12,20)],'7'))
print(solve(open('../../../inputs/day06/puzzle_input.txt').read(),[(47,30),(29,59),(56,35)],'2026'))
