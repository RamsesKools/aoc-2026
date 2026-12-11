import sys
from collections import defaultdict, deque
def solve(text):
    g=defaultdict(set)
    for l in text.split():
        a,b=l.split('-')
        for x in b.split(','): g[a].add(x); g[x].add(a)
    corners=[n for n in g if len(g[n])==2]
    def bfs(s):
        d={s:0};q=deque([s])
        while q:
            u=q.popleft()
            for v in g[u]:
                if v not in d: d[v]=d[u]+1;q.append(v)
        return d
    ds=[bfs(c) for c in corners]
    return [n for n in g if len({d[n] for d in ds})==1]
ex="7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
print(solve(ex))
print(solve(open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day06/puzzle_input.txt').read()))
