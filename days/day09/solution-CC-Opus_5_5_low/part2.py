import sys
from pathlib import Path

sys.setrecursionlimit(100000)
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
SH = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
DEL = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


class Contradiction(Exception):
    pass


def solve(text):
    g = [l for l in text.splitlines() if l.strip()]
    H, W = len(g), len(g[0])
    cells = [(r, c) for r in range(H) for c in range(W) if g[r][c] != "#"]
    cid = {p: i for i, p in enumerate(cells)}
    N = len(cells)
    edges = []  # (a, b)
    eid = {}
    inc = [[] for _ in range(N)]
    for (r, c), i in cid.items():
        for d in "DR":
            q = (r + DEL[d][0], c + DEL[d][1])
            if q in cid:
                j = cid[q]
                eid[(i, j)] = eid[(j, i)] = len(edges)
                edges.append((i, j))
                inc[i].append(len(edges) - 1)
                inc[j].append(len(edges) - 1)
    E = len(edges)
    # state: es (0 unk,1 on,-1 off), end, non (count on)
    es = [0] * E
    end = list(range(N))
    st = {"on": 0}

    def setedge(S, e, v, q):
        es, end = S["es"], S["end"]
        if es[e] == v:
            return
        if es[e] != 0:
            raise Contradiction
        es[e] = v
        a, b = edges[e]
        q.append(a); q.append(b)
        if v == 1:
            S["on"] += 1
            ea, eb = end[a], end[b]
            if ea == b:
                if S["on"] != N:
                    raise Contradiction
                return
            end[ea] = eb; end[eb] = ea
            k = eid.get((ea, eb))
            if k is not None and es[k] == 0 and S["on"] != N - 1:
                setedge(S, k, -1, q)

    def prop(S, q):
        es = S["es"]
        while q:
            x = q.pop()
            on = unk = 0
            for e in inc[x]:
                if es[e] == 1: on += 1
                elif es[e] == 0: unk += 1
            if on > 2 or on + unk < 2:
                raise Contradiction
            if unk and on == 2:
                for e in inc[x]:
                    if es[e] == 0: setedge(S, e, -1, q)
            elif unk and on + unk == 2:
                for e in inc[x]:
                    if es[e] == 0: setedge(S, e, 1, q)

    S = {"es": es, "end": end, "on": 0}
    q = []
    for (r, c), i in cid.items():
        ch = g[r][c]
        if ch in SH:
            for d in "UDLR":
                p = (r + DEL[d][0], c + DEL[d][1])
                k = eid.get((i, cid[p])) if p in cid else None
                if d in SH[ch]:
                    if k is None: raise Contradiction
                    setedge(S, k, 1, q)
                elif k is not None:
                    setedge(S, k, -1, q)
        q.append(i)
    prop(S, q)

    def search(S):
        es = S["es"]
        try:
            e = es.index(0)
        except ValueError:
            return S if S["on"] == N else None
        for v in (1, -1):
            T = {"es": es[:], "end": S["end"][:], "on": S["on"]}
            try:
                q = []
                setedge(T, e, v, q)
                prop(T, q)
            except Contradiction:
                continue
            R = search(T)
            if R:
                return R
        return None

    S = search(S)
    es = S["es"]
    total = 0
    for (r, c), i in cid.items():
        ds = ""
        for d in "UDLR":
            p = (r + DEL[d][0], c + DEL[d][1])
            if p in cid and es[eid[(i, cid[p])]] == 1:
                ds += d
        s = next(k for k, v in SH.items() if set(v) == set(ds))
        total += COST[s] * (1 + r + 1000 * c)
    return total


if __name__ == "__main__":
    ex = [("...#..\n......\nF...F.\nL..7..\n......\n...#..", 662985),
          ("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........", 2663193)]
    for t, e in ex:
        print(solve(t), e)
    p = sys.argv[1] if len(sys.argv) > 1 else "inputs/day09/puzzle_input.txt"
    print(solve(Path(p).read_text()))
