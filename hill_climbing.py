CODE = """def hill_climbing(buckets, budget, step=1000):
    alloc = equal_split(buckets, budget, step)
    best = score(alloc, buckets)
    while True:
        best_next = None
        for a in buckets:
            for b in buckets:
                if a != b and alloc[a] >= step and alloc[b] + step <= b["max"]:
                    cand = shift(alloc, a, b, step)
                    if score(cand, buckets) > best:
                        best, best_next = score(cand, buckets), cand
        if best_next is None:
            return alloc, best
        alloc = best_next"""


def score_plan(alloc, buckets):
    total = 0.0
    for b in buckets:
        amt = alloc[b["name"]]
        total += (amt / 1000.0) * b["weight"] - (0.15 * b["weight"] if amt < b["min"] else 0.0)
    return round(total, 2)


def run_hill_climbing(buckets, budget, step=1000):
    alloc = {b["name"]: 0 for b in buckets}
    rem = int(budget)
    while rem >= step:
        moved = False
        for b in buckets:
            if rem >= step and alloc[b["name"]] + step <= b["max"]:
                alloc[b["name"]] += step
                rem -= step
                moved = True
        if not moved:
            break

    best = score_plan(alloc, buckets)
    history = [best]
    steps = [{
        "line": 2,
        "alloc": dict(alloc),
        "score": best,
        "history": list(history),
        "vars": {"budget": budget, "initial_score": best},
        "why": f"Start with an even budget split across options (initial value score = {best})."
    }]

    bmap = {b["name"]: b for b in buckets}
    while True:
        best_next, move = None, None
        for a in buckets:
            for b in buckets:
                na, nb = a["name"], b["name"]
                if na != nb and alloc[na] >= step and alloc[nb] + step <= bmap[nb]["max"]:
                    cand = dict(alloc)
                    cand[na] -= step
                    cand[nb] += step
                    sc = score_plan(cand, buckets)
                    if sc > best:
                        best, best_next, move = sc, cand, (na, nb)
        if best_next is None:
            steps.append({
                "line": 13,
                "alloc": dict(alloc),
                "score": best,
                "history": list(history),
                "vars": {"optimal_score": best},
                "why": f"Peak reached! Shifting {step} between any two buckets no longer improves score ({best})."
            })
            break
        alloc = best_next
        history.append(best)
        steps.append({
            "line": 14,
            "alloc": dict(alloc),
            "score": best,
            "history": list(history),
            "vars": {"shifted": f"{step} from {move[0]} -> {move[1]}", "new_score": best},
            "why": f"Move {step} from '{move[0]}' to higher-utility '{move[1]}' -> score rises to {best}."
        })

    return {
        "name": "Hill Climbing Optimization",
        "code": CODE,
        "allocation": alloc,
        "best_score": best,
        "steps": steps,
    }
