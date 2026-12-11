import re,sys,pathlib
def solve(seed,start,length):
    s=list(seed);n=1
    while len(s)<start-1+length:
        s.extend(reversed(s[n-1:2*n-1]));n+=1
    return ''.join(s[start-1:start-1+length])
assert solve("abcde",60,8)=="dceacbed"
t=pathlib.Path(__file__).resolve().parents[3].joinpath("inputs/day08/puzzle_input.txt").read_text()
seed=re.search(r"Seed: (\w+)",t).group(1)
a,b=map(int,re.findall(r"(\d+)",t))
print(solve(seed,a,b))

from math import isqrt
def ch(seed,p):
    m=len(seed)
    while p>=m:
        n=max(1,isqrt(2*(p-m+1)))
        L=lambda n:m+n*(n+1)//2
        while L(n)<=p:n+=1
        while n>1 and L(n-1)>p:n-=1
        p=2*n-2-(p-L(n-1))
    return seed[p]
def solve2(seed,start,length):
    return ''.join(ch(seed,start-1+i) for i in range(length))
assert solve2("abcde",60,8)==solve("abcde",60,8)
assert solve2("abcde",100000000000060,8)=="edebcaac"
print(solve2(seed,a+100000000000000,b))
