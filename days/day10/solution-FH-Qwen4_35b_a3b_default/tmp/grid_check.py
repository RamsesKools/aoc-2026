txt = open('days/day10/part2.md').read()
lines = txt.split('\n')

# Section 0 (initial) and section 9 grids, by line ranges
def show(name, start, end):
    print(name)
    for i in range(start, end):
        print(i, repr(lines[i]))

show('initial', 78, 88)
show('after 9', 98, 106)
