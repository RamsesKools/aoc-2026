import sys, pathlib
def count(text):
    g=[l for l in text.split() if l]
    T={(r,c) for r,l in enumerate(g) for c,ch in enumerate(l) if ch=='#'}
    n=0
    for r,c in T:
        for c2 in range(c+1,len(g[0])):
            if (r,c2) in T:
                d=c2-c
                if (r+d,c) in T and (r+d,c2) in T: n+=1
    return n
if __name__=="__main__":
    ex=["#####\n"*5,"#.#.#\n.....\n#.#.#\n.....\n#.#.#","#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#"]
    print([count(e) for e in ex],"expected [30,5,2]")
    p=pathlib.Path(__file__).resolve().parents[3]/"inputs/day03/puzzle_input.txt"
    print(count(p.read_text()))

def count2(text):
    g=[l for l in text.split() if l]
    L=[(r,c) for r,l in enumerate(g) for c,ch in enumerate(l) if ch=='#']
    T=set(L); n=0
    for a,b in L:
        for c,d in L:
            if (a,b)==(c,d): continue
            dx,dy=c-a,d-b
            if (a-dy,b+dx) in T and (c-dy,d+dx) in T: n+=1
    return n//4
if __name__=="__main__":
    print([count2(e) for e in ["#######\n"*7,"#.###\n.##.#\n##.##\n.#.#.\n.##.#"]],"expected [196,5]")
    print("part2",count2(p.read_text()))
