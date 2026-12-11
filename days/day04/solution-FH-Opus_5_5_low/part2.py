import sys
def best(s):
    n=len(s)
    for p in range(1, n+1):
        ok=True
        for i in range(p):
            c={x for x in s[i::p] if x!='?'}
            if len(c)>1: ok=False;break
        if ok: return p
ex="rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r\n"
assert best("".join(ex.split()))==16
s="".join(open(sys.argv[1] if len(sys.argv)>1 else "../../../inputs/day04/puzzle_input.txt").read().split())
print(len(s), best(s))
