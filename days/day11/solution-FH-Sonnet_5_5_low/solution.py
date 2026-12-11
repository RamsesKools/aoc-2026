import re,sys,pathlib
def run(lines,acc):
    for l in lines:
        m=re.match(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$",l.strip())
        if not m: continue
        a,b,o,y=m.groups()
        if o and not (acc<int(y) if o=='<' else acc>int(y)): continue
        acc = acc+int(a) if a is not None else int(b)-acc
    return acc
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
assert run(ex,2026)==3545
p=pathlib.Path(__file__).parents[3]/"inputs/day11/puzzle_input.txt"
print(run(p.read_text().splitlines(),2026))
