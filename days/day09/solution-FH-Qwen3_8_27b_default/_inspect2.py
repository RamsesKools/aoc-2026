exec(open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read().split("if __name__")[0])
data = open('inputs/day09/puzzle_input.txt').read()
grid, rows, cols = solve_part1(data)
# Print rows that contain free dots, marking free as 'o'
for r in range(rows):
    row = grid[r]
    has = any(c=='.' for c in row)
    if has:
        print(r, ''.join('o' if c=='.' else ('#' if c=='#' else '.') for c in row))
