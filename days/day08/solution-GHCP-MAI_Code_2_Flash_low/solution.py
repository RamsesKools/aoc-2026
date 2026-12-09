from pathlib import Path


def char_at(seed: str, position: int) -> str:
    """Return the 1-based character in the fully extended string."""
    i = position - 1

    def length(n: int) -> int:
        return len(seed) + n * (n + 1) // 2

    lo = 1
    hi = 1
    while length(hi) <= i:
        hi *= 2

    n = hi
    while True:
        if i < len(seed):
            return seed[i]
        if i < length(n - 1):
            lo, hi = 1, n
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if i >= length(mid - 1):
                    lo = mid
                else:
                    hi = mid - 1
            n = lo

        previous_length = length(n - 1)
        if i < previous_length:
            continue

        j = i - previous_length
        i = 2 * n - 2 - j
        n -= 1

        if n == 0:
            return seed[i]


def generate_password(seed: str, password_start: int, password_length: int) -> str:
    return "".join(char_at(seed, password_start + offset)
                   for offset in range(password_length))


def solve(input_path: Path) -> str:
    lines = input_path.read_text().strip().splitlines()
    seed = lines[0].split(":", 1)[1].strip()
    password_start = int(lines[1].split(":", 1)[1].strip())
    password_length = int(lines[2].split(":", 1)[1].strip())
    return generate_password(seed, password_start + 100_000_000_000_000,
                             password_length)


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[3]
    puzzle_input = repo / "inputs" / "day08" / "puzzle_input.txt"
    print(solve(puzzle_input))
