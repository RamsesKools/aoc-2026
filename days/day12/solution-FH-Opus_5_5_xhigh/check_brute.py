"""Brute-force BFS on the fully expanded map (small expansion counts only), to validate solution.py."""
import sys
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from solution import parse, solve  # noqa: E402


def brute(text, exp, start="T"):
    rooms = parse(text)
    grid = list(rooms[start][0])
    g = len(grid)
    for _ in range(exp):
        grid = ["".join(rooms[ch][0][rr] for ch in row) for row in grid for rr in range(g)]
    n = len(rooms[start][1])
    H = len(grid) * n
    rows = []
    for row in grid:
        for rr in range(n):
            rows.append("".join(rooms[ch][1][rr] for ch in row))
    flat = bytearray("".join(rows), "ascii")
    W = H
    dist = array("i", [-1]) * (H * W)
    cur = [r * W for r in range(H) if flat[r * W] == 46]
    for p in cur:
        dist[p] = 0
    d = 0
    while cur:
        for p in cur:
            if p % W == W - 1:
                return d
        nxt = []
        for p in cur:
            c = p % W
            for q in (p - W, p + W, p - 1 if c > 0 else -1, p + 1 if c < W - 1 else -1):
                if 0 <= q < H * W and flat[q] == 46 and dist[q] < 0:
                    dist[q] = d + 1
                    nxt.append(q)
        cur = nxt
        d += 1
    return None


if __name__ == "__main__":
    here = Path(__file__).parent
    ex = (here / "example.txt").read_text()
    inp = (here.parents[2] / "inputs" / "day12" / "puzzle_input.txt").read_text()
    for exp in (0, 1, 2, 3):
        print("example", exp, brute(ex, exp), solve(ex, exp), flush=True)
    for exp in (0, 1):
        print("input", exp, brute(inp, exp), solve(inp, exp), flush=True)
