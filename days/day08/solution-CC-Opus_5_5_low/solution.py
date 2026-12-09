import sys


def parse(text):
    d = {}
    for line in text.strip().splitlines():
        k, v = line.split(":", 1)
        d[k.strip()] = v.strip()
    return d["Seed"], int(d["Password start"]), int(d["Password length"])


def part1(text):
    seed, start, length = parse(text)
    s = list(seed)
    n = 1
    while len(s) < start - 1 + length:
        s.extend(reversed(s[n - 1:2 * n - 1]))
        n += 1
    return "".join(s[start - 1:start - 1 + length])


from math import isqrt


def char_at(seed, p):
    L0 = len(seed)
    while p >= L0:
        # find n with L0 + (n-1)n/2 <= p < L0 + n(n+1)/2
        m = p - L0
        n = (isqrt(8 * m + 1) - 1) // 2 + 1
        while L0 + (n - 1) * n // 2 > p:
            n -= 1
        while L0 + n * (n + 1) // 2 <= p:
            n += 1
        j = p - (L0 + (n - 1) * n // 2)
        p = 2 * n - 2 - j
    return seed[p]


def part2(text):
    seed, start, length = parse(text)
    start += 100000000000000
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


EXAMPLE = "Seed: abcde\nPassword start: 60\nPassword length: 8\n"

if __name__ == "__main__":
    assert part1(EXAMPLE) == "dceacbed", part1(EXAMPLE)
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day08/puzzle_input.txt"
    assert part2(EXAMPLE) == "edebcaac", part2(EXAMPLE)
    seed, st, ln = parse(EXAMPLE)
    assert "".join(char_at(seed, st - 1 + i) for i in range(ln)) == "dceacbed"
    text = open(path).read()
    print(part1(text))
    print(part2(text))
