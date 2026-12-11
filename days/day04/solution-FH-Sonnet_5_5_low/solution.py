import sys,pathlib
def cost(s):
    n=len(s)
    for p in range(1,n+1):
        d={}
        ok=True
        for i,c in enumerate(s):
            if c=='?':continue
            if d.setdefault(i%p,c)!=c:ok=False;break
        if ok:return p
    return 1
def solve(t):return sum(cost(l.strip()) for l in t.split('\n') if l.strip())
if __name__=="__main__":
    assert solve("rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???")==16
    print(solve(pathlib.Path(__file__).parents[3].joinpath("inputs/day04/puzzle_input.txt").read_text()))
    t=pathlib.Path(__file__).parents[3].joinpath("inputs/day04/puzzle_input.txt").read_text().replace("\n","")
    ex="rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
    assert cost(ex)==16
    print(cost(t))
