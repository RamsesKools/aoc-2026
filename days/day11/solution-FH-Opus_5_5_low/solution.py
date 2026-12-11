import re, sys
from pathlib import Path

PAT = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$")

def parse(text):
    out = []
    for line in text.strip().splitlines():
        m = PAT.match(line.strip())
        assert m, line
        a, b, op, y = m.groups()
        out.append((a is not None, int(a if a is not None else b), op, int(y) if y else None))
    return out

def run(prog, acc):
    for add, x, op, y in prog:
        if op == "<" and not acc < y: continue
        if op == ">" and not acc > y: continue
        acc = acc + x if add else x - acc
    return acc

EX = """acc = acc + 48 if acc < 460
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
acc = acc + -359"""

if __name__ == "__main__":
    assert run(parse(EX), 2026) == 3545
    p = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
    print(run(parse(p.read_text()), 2026))

def merge(iv):
    iv.sort(); out=[]
    for a,b in iv:
        if out and a<=out[-1][1]+1: out[-1][1]=max(out[-1][1],b)
        else: out.append([a,b])
    return out

def count_preimages(prog, target):
    S=[[target,target]]
    for add,x,op,y in reversed(prog):
        if op is None: lo,hi=None,None
        elif op=="<": lo,hi=None,y-1
        else: lo,hi=y+1,None
        new=[]
        for a,b in S:
            pa,pb=(a-x,b-x) if add else (x-b,x-a)
            # run part: preimage within cond
            ca=pa if lo is None else max(pa,lo); cb=pb if hi is None else min(pb,hi)
            if ca<=cb: new.append([ca,cb])
            if op is not None:  # not-run part: v in [a,b] and not cond
                if op=="<": na,nb=max(a,y),b
                else: na,nb=a,min(b,y)
                if na<=nb: new.append([na,nb])
        S=merge(new)
    return sum(b-a+1 for a,b in S)

def part2_main():
    assert count_preimages(parse(EX), 2026) == 40
    p = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
    print(count_preimages(parse(p.read_text()), 2026))

if __name__ == "__main__":
    part2_main()
