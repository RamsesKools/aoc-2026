import sys

def char_at(seed, p):  # 0-indexed
    L0 = len(seed)
    while p >= L0:
        # find step n with L0 + (n-1)n/2 <= p < L0 + n(n+1)/2
        lo, hi = 1, 1
        while L0 + hi * (hi + 1) // 2 <= p: hi *= 2
        while lo < hi:
            m = (lo + hi) // 2
            if L0 + m * (m + 1) // 2 > p: hi = m
            else: lo = m + 1
        n = lo
        j = p - (L0 + (n - 1) * n // 2)
        p = (n - 1) + (n - 1 - j)
    return seed[p]

def solve(seed, start, length):
    return "".join(char_at(seed, start - 1 + i) for i in range(length))

if __name__ == "__main__":
    assert solve("abcde", 60, 8) == "dceacbed"
    assert solve("abcde", 100000000000060, 8) == "edebcaac"
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day08/puzzle_input.txt"
    v = [l.split(":")[1].strip() for l in open(path) if l.strip()]
    print("Part 1:", solve(v[0], int(v[1]), int(v[2])))
    print("Part 2:", solve(v[0], int(v[1]) + 100000000000000, int(v[2])))
