import report as R

TOTAL = 48


def ranking():
    """Contestants ordered by parts solved (most first), then by the cost of all days (cheapest first)."""
    rows = []
    for key, days in R.contestants().items():
        s = R.sums(days)
        strip = []
        for d in range(1, R.DAYS + 1):
            r = days.get(d)
            state = "none" if r is None else "ok" if R.day_done(r, d) else "fail"
            strip.append((state, f"Day {d}: " + ("not run" if r is None else R.cell(d, r)[2])))
        rows.append({"key": key, "solved": int(s["solved"]), "possible": int(s["possible"]), "cost": s["cost"], "tokens": s["total"],
                     "flawless": R.spotless(days), "strip": strip})
    rows.sort(key=lambda r: (-r["solved"], r["cost"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows
