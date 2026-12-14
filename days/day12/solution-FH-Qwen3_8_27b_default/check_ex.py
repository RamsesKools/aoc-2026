# Reuse functions from solution.py to verify example = 19472200
import importlib.util, sys
spec = importlib.util.spec_from_file_location("sol", "days/day12/solution-FH-Qwen3_8_27b_default/solution.py")
# solution.py runs main() on import; guard it
