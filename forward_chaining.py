CODE = """def forward_chaining(facts, rules):
    known = set(facts)
    changed = True
    while changed:
        changed = False
        for rule in rules:
            if all(p in known for p in rule["if"]) and rule["then"] not in known:
                known.add(rule["then"])
                changed = True
    return known"""


def run_forward_chaining(facts, rules):
    known = set(facts)
    steps = [{
        "line": 2,
        "current": None,
        "known": sorted(known),
        "edges": [],
        "vars": {"known_count": len(known), "changed": True},
        "why": f"Start with {len(known)} user facts gathered from your questionnaire."
    }]
    edges = []
    changed = True
    while changed:
        changed = False
        for rule in rules:
            if all(p in known for p in rule["if"]) and rule["then"] not in known:
                known.add(rule["then"])
                changed = True
                for p in rule["if"]:
                    edges.append((p, rule["then"]))
                steps.append({
                    "line": 8,
                    "current": rule["then"],
                    "known": sorted(known),
                    "edges": list(edges),
                    "vars": {"fired_rule": rule["id"], "new_fact": rule["then"]},
                    "why": f"Rule {rule['id']} matched ({' + '.join(rule['if'])}), so '{rule['then']}' is inferred."
                })
    steps.append({
        "line": 10,
        "current": None,
        "known": sorted(known),
        "edges": list(edges),
        "vars": {"total_inferred": len(known) - len(set(facts))},
        "why": "No more rules match the current facts. Forward deduction complete."
    })
    return {
        "name": "Forward Chaining",
        "code": CODE,
        "known": sorted(known),
        "inferred": [x for x in sorted(known) if x not in facts],
        "steps": steps,
    }
