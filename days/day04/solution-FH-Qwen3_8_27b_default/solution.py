import sys

def min_instructions_part1(barcode: str) -> int:
    """Find minimum period p such that repeating a string of length p matches the barcode.
    A '?' matches any character.
    """
    n = len(barcode)
    for p in range(1, n + 1):
        seen = {}
        valid = True
        for i in range(n):
            c = barcode[i]
            if c == '?':
                continue
            r = i % p
            if r in seen:
                if seen[r] != c:
                    valid = False
                    break
            else:
                seen[r] = c
        if valid:
            return p
    return n

def min_instructions_part2(barcode: str) -> int:
    """Same as part1 but for a very long barcode.
    Precompute known positions for efficiency.
    """
    n = len(barcode)
    # Precompute known (position, char) pairs
    known = [(i, c) for i, c in enumerate(barcode) if c != '?']
    
    for p in range(1, n + 1):
        seen = {}
        valid = True
        for i, c in known:
            r = i % p
            if r in seen:
                if seen[r] != c:
                    valid = False
                    break
            else:
                seen[r] = c
        if valid:
            return p
    return n

def main():
    with open('inputs/day04/puzzle_input.txt') as f:
        content = f.read()
    
    # Part 1: sum of min instructions per line
    total = 0
    for line in content.splitlines():
        barcode = line.strip()
        if not barcode:
            continue
        total += min_instructions_part1(barcode)
    
    # Part 2: concatenate all lines, find min period of the whole thing
    long_barcode = ''.join(content.split())
    result = min_instructions_part2(long_barcode)
    print(result)

if __name__ == '__main__':
    main()
