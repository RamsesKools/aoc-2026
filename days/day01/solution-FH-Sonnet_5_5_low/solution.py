from collections import Counter
import math,sys
def solve(t):
    c=Counter(t.split()).most_common()
    return math.prod(int(k) for k,_ in c[:3]), c[:5]
ex="57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76"
assert solve(ex)[0]==186276
print(solve(open("inputs/day01/puzzle_input.txt").read()))

def solve2(t):
    c=Counter(t.split()).most_common()[::-1]
    return math.prod(int(k) for k,_ in c[:3]), c[:5]
assert solve2(ex)[0]==193050
print(solve2(open("inputs/day01/puzzle_input.txt").read()))
