import re
from solution import solve
md=open("../part1.md").read()
blocks=re.findall(r"```\n(.*?)```",md,re.S)
print([solve(b) for b in blocks])
