CODE = """def backward_chaining(goal, facts, rules, seen=None):
    seen = seen or set()
    if goal in facts:
        return True
    if goal in seen:
        return False
    seen.add(goal)
    for r in rules:
        if r["then"] == goal:
            if all(backward_chaining(sub, facts, rules, seen) for sub in r["if"]):
                return True
    return False"""


def run_backward_chaining(goal, facts, rules):
    fact_set = set(facts)
    steps, proved, missing, edges = [], set(), [], []

    def prove(target, seen):
        steps.append({
            "line": 1,
            "current": target,
            "proved": sorted(proved),
            "missing": list(missing),
            "edges": list(edges),
            "vars": {"checking_goal": target},
            "why": f"Check if '{target}' holds to satisfy your chosen target plan."
        })
        if target in fact_set:
            proved.add(target)
            steps.append({
                "line": 4,
                "current": target,
                "proved": sorted(proved),
                "missing": list(missing),
                "edges": list(edges),
                "vars": {"checking_goal": target, "status": "TRUE (Fact)"},
                "why": f"'{target}' is already true from your answers -> condition satisfied."
            })
            return True
        if target in seen:
            return False
        seen.add(target)
        matching = [r for r in rules if r["then"] == target]
        for r in matching:
            for sub in r["if"]:
                edges.append((sub, target))
            steps.append({
                "line": 10,
                "current": target,
                "proved": sorted(proved),
                "missing": list(missing),
                "edges": list(edges),
                "vars": {"rule": r["id"], "subgoals": r["if"]},
                "why": f"Rule {r['id']} proves '{target}' if all sub-conditions {r['if']} hold."
            })
            if all(prove(sub, seen) for sub in r["if"]):
                proved.add(target)
                steps.append({
                    "line": 11,
                    "current": target,
                    "proved": sorted(proved),
                    "missing": list(missing),
                    "edges": list(edges),
                    "vars": {"proved_goal": target},
                    "why": f"All sub-conditions for '{target}' passed -> '{target}' is PROVED."
                })
                return True
        if not matching and target not in missing:
            missing.append(target)
        steps.append({
            "line": 12,
            "current": target,
            "proved": sorted(proved),
            "missing": list(missing),
            "edges": list(edges),
            "vars": {"failed_goal": target},
            "why": f"'{target}' is neither a known fact nor derivable -> flagged as missing requirement."
        })
        return False

    ok = prove(goal, set())
    return {
        "name": "Backward Chaining",
        "code": CODE,
        "proved": ok,
        "missing": missing,
        "steps": steps,
    }
