import sys
from collections import deque,defaultdict
def solve(t):
    g=defaultdict(set)
    for l in t.split():
        a,b=l.split('-')
        for x in b.split(','):
            g[int(a)].add(int(x));g[int(x)].add(int(a))
    def ecc(s):
        d={s:0};q=deque([s])
        while q:
            u=q.popleft()
            for v in g[u]:
                if v not in d:d[v]=d[u]+1;q.append(v)
        return max(d.values())
    e={n:ecc(n) for n in g}
    m=min(e.values())
    return [n for n in e if e[n]==m],len(g)
ex="7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
print(solve(ex))
print(solve(open('inputs/day06/puzzle_input.txt').read()))
