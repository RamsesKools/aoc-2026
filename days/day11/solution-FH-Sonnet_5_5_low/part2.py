import re,pathlib
INF=10**30
def inter(S,lo,hi):
    return [(max(a,lo),min(b,hi)) for a,b in S if max(a,lo)<=min(b,hi)]
def count(lines,target):
    S=[(target,target)]
    for l in reversed(lines):
        m=re.match(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$",l.strip())
        if not m: continue
        a,b,o,y=m.groups()
        if o:
            y=int(y)
            C=(-INF,y-1) if o=='<' else (y+1,INF)
            N=(y,INF) if o=='<' else (-INF,y)
        else: C=(-INF,INF);N=None
        if a is not None: T=[(s-int(a),t-int(a)) for s,t in S]
        else: T=[(int(b)-t,int(b)-s) for s,t in S]
        R=inter(T,*C)
        if N: R+=inter(S,*N)
        R.sort();M=[]
        for a,b in R:
            if M and a<=M[-1][1]+1: M[-1]=(M[-1][0],max(M[-1][1],b))
            else: M.append((a,b))
        S=M
    return sum(b-a+1 for a,b in S)
ex="""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""".splitlines()
assert count(ex,2026)==40
p=pathlib.Path(__file__).parents[3]/"inputs/day11/puzzle_input.txt"
print(count(p.read_text().splitlines(),2026))
