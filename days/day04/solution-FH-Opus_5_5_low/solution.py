import sys
def best(s):
    for p in range(1, len(s)+1):
        if all(len({s[j] for j in range(i, len(s), p)} - {'?'}) <= 1 for i in range(p)):
            return p
def solve(t): return sum(best(l) for l in t.split())
ex = "rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???\n"
assert solve(ex) == 16
print(solve(open(sys.argv[1] if len(sys.argv)>1 else "inputs/day04/puzzle_input.txt").read()))
