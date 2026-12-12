import sys
import math

def solve(seed, password_start, password_length):
    s = list(seed)
    total_needed = password_start + password_length - 1
    step = 1
    while len(s) < total_needed:
        start_idx = step - 1
        chunk = s[start_idx:start_idx + step]
        s.extend(reversed(chunk))
        step += 1
    password = ''.join(s[password_start - 1:password_start - 1 + password_length])
    return password

def char_at(seed, pos):
    """Return the character at 1-indexed position `pos` in the extended string,
    without building the full string."""
    n = len(seed)
    while pos > n:
        # Find step N such that S_{N-1} < pos <= S_N
        # S_k = n + k*(k+1)/2
        # We need: n + (N-1)*N/2 < pos <= n + N*(N+1)/2
        # (N-1)*N/2 < pos - n <= N*(N+1)/2
        # N*(N+1)/2 >= pos - n  =>  N >= ceil((sqrt(8*(pos-n)+1)-1)/2)
        target = pos - n
        N = math.isqrt(8 * target + 1)
        if (N * N) % 2 == 0:
            N = (N + 1) // 2  # not right, let me just compute directly
        # Actually: N*(N+1)/2 >= target
        # N = ceil((-1 + sqrt(1 + 8*target)) / 2)
        N = math.ceil((math.isqrt(8 * target + 1) - 1) / 2)
        # Make sure N*(N+1)/2 >= target
        while N * (N + 1) // 2 < target:
            N += 1
        # Make sure S_{N-1} < pos, i.e., n + (N-1)*N/2 < pos
        while n + N * (N - 1) // 2 >= pos:
            N -= 1
        # off = pos - S_{N-1} (1-indexed within appended chunk)
        S_prev = n + N * (N - 1) // 2
        off = pos - S_prev
        # New position in string before step N
        pos = 2 * N - off
    # pos is now within the seed (1-indexed)
    return seed[pos - 1]

# Test with example
seed = "abcde"
# Test individual characters
for p in range(60, 68):
    c = char_at(seed, p)
    print(f"  pos {p}: {c}")
result = ''.join(char_at(seed, p) for p in range(60, 68))
assert result == "dceacbed", f"Expected 'dceacbed', got '{result}'"
print(f"Example test passed: {result}")

# Part 2 example: start = 100000000000060, length = 8
result2 = ''.join(char_at(seed, p) for p in range(100000000000060, 100000000000068))
assert result2 == "edebcaac", f"Expected 'edebcaac', got '{result2}'"
print(f"Part 2 example test passed: {result2}")

# Read actual input
import os
input_path = os.path.join(os.path.dirname(__file__), "../../../inputs/day08/puzzle_input.txt")
with open(input_path) as f:
    lines = f.read().strip().splitlines()

seed = lines[0].split(": ")[1]
password_start = int(lines[1].split(": ")[1])
password_length = int(lines[2].split(": ")[1])

# Part 1
result_p1 = solve(seed, password_start, password_length)
print(f"\nPart 1: start={password_start}, length={password_length}")
print(f"Password: {result_p1}")

# Part 2
new_start = password_start + 100000000000000
result_p2 = ''.join(char_at(seed, p) for p in range(new_start, new_start + password_length))
print(f"\nPart 2: start={new_start}, length={password_length}")
print(f"Password: {result_p2}")
