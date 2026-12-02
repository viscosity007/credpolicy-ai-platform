from collections import deque

CODE = """def bfs(graph, start, goal):
    queue = deque([[start]])
    visited = {start}
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node == goal:
            return path
        for nxt in graph.get(node, []):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(path + [nxt])
    return None"""


def run_bfs(graph, start, goal):
    queue = deque([[start]])
    visited = {start}
    steps = [{
        "line": 2,
        "current": start,
        "visited": [start],
        "frontier": [start],
        "path": [start],
        "vars": {"queue": [start], "visited": [start]},
        "why": f"Begin BFS at your baseline option '{start}' to find shortest valid path to '{goal}'."
    }]
    while queue:
        path = queue.popleft()
        node = path[-1]
        steps.append({
            "line": 5,
            "current": node,
            "visited": sorted(visited),
            "frontier": [p[-1] for p in queue],
            "path": list(path),
            "vars": {"popped": node, "depth": len(path) - 1},
            "why": f"Dequeue '{node}' (hop {len(path) - 1}) and check if it reaches '{goal}'."
        })
        if node == goal:
            steps.append({
                "line": 8,
                "current": node,
                "visited": sorted(visited),
                "frontier": [p[-1] for p in queue],
                "path": list(path),
                "vars": {"shortest_path": " -> ".join(path)},
                "why": f"Reached '{goal}' in {len(path) - 1} step(s): {' -> '.join(path)}."
            })
            return {"name": "BFS (Breadth-First Search)", "code": CODE, "found": True, "path": path, "steps": steps}
        for nxt in graph.get(node, []):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(path + [nxt])
                steps.append({
                    "line": 12,
                    "current": node,
                    "visited": sorted(visited),
                    "frontier": [p[-1] for p in queue],
                    "path": path + [nxt],
                    "vars": {"enqueued": nxt, "queue": [p[-1] for p in queue]},
                    "why": f"Explore compatible link '{node}' -> '{nxt}' and add '{nxt}' to FIFO queue."
                })
    steps.append({
        "line": 13,
        "current": None,
        "visited": sorted(visited),
        "frontier": [],
        "path": [],
        "vars": {"result": "No Path"},
        "why": f"All reachable options checked; no valid path connects '{start}' to '{goal}'."
    })
    return {"name": "BFS (Breadth-First Search)", "code": CODE, "found": False, "path": [], "steps": steps}
