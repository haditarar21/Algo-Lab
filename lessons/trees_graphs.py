"""Trees (binary search tree, traversals) and graphs (BFS, DFS, Dijkstra)."""
from __future__ import annotations

import heapq

import streamlit as st

from engine import graph2d
from engine.player import Step, play

from .common import Chapter, Lesson, array_input, legend


# ================================================================== BST
class Node:
    def __init__(self, v):
        self.v, self.left, self.right = v, None, None


def bst_insert(root, v):
    if root is None:
        return Node(v)
    cur = root
    while True:
        if v < cur.v:
            if cur.left is None:
                cur.left = Node(v)
                break
            cur = cur.left
        elif v > cur.v:
            if cur.right is None:
                cur.right = Node(v)
                break
            cur = cur.right
        else:
            break
    return root


def tree_layout(root):
    """Return {value: (x, y)} using in-order position for x and depth for y."""
    order, depth = [], {}

    def walk(n, d):
        if n is None:
            return
        walk(n.left, d + 1)
        order.append(n.v)
        depth[n.v] = d
        walk(n.right, d + 1)

    walk(root, 0)
    md = max(depth.values()) if depth else 0
    return {v: ((i + 0.5) / len(order), depth[v] / max(md, 1)) for i, v in enumerate(order)}, md


def tree_edges(root):
    out = []

    def walk(n):
        if n is None:
            return
        for c in (n.left, n.right):
            if c is not None:
                out.append((n.v, c.v))
                walk(c)

    walk(root)
    return out


def tree_scene(root, states=None, edge_states=None, labels=None):
    states, edge_states = states or {}, edge_states or {}
    pos, md = tree_layout(root)
    nodes = {v: (x, y, v, states.get(v, "default")) for v, (x, y) in pos.items()}
    edges = [(a, b, edge_states.get((a, b), "default")) for a, b in tree_edges(root)]
    return {"nodes": nodes, "edges": edges, "labels": labels or {}, "height": 120 + 80 * md}


def render_tree(sc):
    return graph2d.render(sc["nodes"], sc["edges"], directed=True, node_labels=sc["labels"], height=sc["height"])


BST_CODE = ["insert(v):", "    cur = root", "    while True:", "        if v < cur.value: go left (create if empty)",
            "        else:           go right (create if empty)", "search(v): same walk; stop when cur.value == v"]


def bst_steps(values, search=None):
    root = None
    S = []
    for v in values:
        if root is None:
            root = Node(v)
            S.append(Step(tree_scene(root, {v: "new"}), f"Insert **{v}**: the tree is empty, so {v} becomes the **root**. "
                                                        "Rule: smaller values go left, larger go right.", 0))
            continue
        cur, path = root, []
        while cur is not None:
            path.append(cur.v)
            es = {(path[k], path[k + 1]): "active" for k in range(len(path) - 1)}
            if v == cur.v:
                S.append(Step(tree_scene(root, {cur.v: "compare"}, es), f"{v} is already in the tree - skip duplicates.", 2))
                break
            go = "left" if v < cur.v else "right"
            S.append(Step(tree_scene(root, {p: "visited" for p in path[:-1]} | {cur.v: "compare"}, es),
                          f"Insert **{v}**: {v} {'<' if v < cur.v else '>'} {cur.v} → go **{go}**.", 3 if go == "left" else 4))
            nxt = cur.left if v < cur.v else cur.right
            if nxt is None:
                bst_insert(root, v)
                es[(cur.v, v)] = "active"
                S.append(Step(tree_scene(root, {p: "visited" for p in path} | {v: "new"}, es),
                              f"The {go} child of {cur.v} is empty → place **{v}** there (depth {len(path)}).", 3 if go == "left" else 4))
                break
            cur = nxt
    if search is not None and root is not None:
        cur, path = root, []
        while cur is not None:
            path.append(cur.v)
            es = {(path[k], path[k + 1]): "path" for k in range(len(path) - 1)}
            if cur.v == search:
                S.append(Step(tree_scene(root, {p: "visited" for p in path[:-1]} | {cur.v: "found"}, es),
                              f"**Search {search}: found** after {len(path)} comparisons - one per level, O(h).", 5))
                break
            S.append(Step(tree_scene(root, {p: "visited" for p in path[:-1]} | {cur.v: "compare"}, es),
                          f"Search {search}: compare with {cur.v} → go {'left' if search < cur.v else 'right'}.", 5))
            cur = cur.left if search < cur.v else cur.right
        else:
            S.append(Step(tree_scene(root, {p: "visited" for p in path}), f"Reached an empty child: **{search} not found**.", 5))
    _, md = tree_layout(root)
    S.append(Step(tree_scene(root), f"The tree has height {md}. Balanced trees keep height ≈ log₂n, so operations are "
                                    "O(log n); inserting sorted data makes a 'stick' with height n → O(n).", None))
    return S


def bst_view():
    vals = array_input("bst", [50, 30, 70, 20, 40, 60, 80, 35], label="Values to insert (in order)", max_len=12)
    s = st.number_input("Then search for", value=35, step=1, key="bst_s")
    legend({"compare": "comparing", "visited": "path", "new": "inserted", "found": "found"})
    play(f"bst_{vals}_{s}", bst_steps(vals, int(s)), render_tree, BST_CODE)


TRAV_CODE = {
    "In-order (L, root, R)": ["def inorder(n):", "    if n is None: return", "    inorder(n.left)", "    visit(n)", "    inorder(n.right)"],
    "Pre-order (root, L, R)": ["def preorder(n):", "    if n is None: return", "    visit(n)", "    preorder(n.left)", "    preorder(n.right)"],
    "Post-order (L, R, root)": ["def postorder(n):", "    if n is None: return", "    postorder(n.left)", "    postorder(n.right)", "    visit(n)"],
    "Level-order (BFS)": ["queue = [root]", "while queue:", "    n = queue.pop(0)", "    visit(n)", "    queue += [n.left, n.right]"],
}


def traversal_steps(values, kind):
    root = None
    for v in values:
        root = bst_insert(root, v)
    out = []
    S = [Step(tree_scene(root), f"**{kind}** traversal visits every node exactly once - O(n).", 0)]

    def snap(cur, line, msg):
        lab = {v: f"#{i + 1}" for i, v in enumerate(out)}
        S.append(Step(tree_scene(root, {v: "sorted" for v in out} | ({cur: "active"} if cur is not None else {}), labels=lab),
                      msg, line, {"output": out.copy()}))

    def rec(n):
        if n is None:
            return
        if kind.startswith("Pre"):
            out.append(n.v)
            snap(n.v, 2, f"Visit **{n.v}** before its children.")
        snap(n.v, 2 if not kind.startswith("Pre") else 3, f"At {n.v}: go left.")
        rec(n.left)
        if kind.startswith("In"):
            out.append(n.v)
            snap(n.v, 3, f"Left subtree done → visit **{n.v}**.")
        rec(n.right)
        if kind.startswith("Post"):
            out.append(n.v)
            snap(n.v, 4, f"Both subtrees done → visit **{n.v}**.")

    if kind.startswith("Level"):
        q = [root]
        while q:
            n = q.pop(0)
            out.append(n.v)
            snap(n.v, 3, f"Dequeue and visit **{n.v}**; enqueue its children.")
            q += [c for c in (n.left, n.right) if c]
    else:
        rec(root)
    note = " In-order on a BST always gives **sorted** order!" if kind.startswith("In") else ""
    snap(None, None, f"Result: {out}.{note}")
    return S


def traversal_view():
    vals = array_input("trav", [50, 30, 70, 20, 40, 60, 80], label="Tree values", max_len=10)
    kind = st.radio("Traversal", list(TRAV_CODE), horizontal=True, key="trav_k")
    legend({"active": "current node", "sorted": "visited (with visit order)"})
    play(f"trav_{vals}_{kind}", traversal_steps(vals, kind), render_tree, TRAV_CODE[kind])


# ================================================================== graphs
GRAPHS = {
    "City map": {
        "pos": {"A": (0.03, 0.5), "B": (0.28, 0.08), "C": (0.28, 0.92), "D": (0.52, 0.35), "E": (0.52, 0.75),
                "F": (0.76, 0.08), "G": (0.76, 0.92), "H": (0.97, 0.5)},
        "edges": [("A", "B", 4), ("A", "C", 2), ("B", "D", 5), ("C", "D", 8), ("C", "E", 10), ("D", "E", 2),
                  ("D", "F", 6), ("E", "G", 3), ("F", "H", 1), ("G", "H", 4), ("B", "F", 12)],
    },
    "Small network": {
        "pos": {"1": (0.05, 0.3), "2": (0.35, 0.05), "3": (0.35, 0.6), "4": (0.65, 0.3), "5": (0.65, 0.95), "6": (0.95, 0.55)},
        "edges": [("1", "2", 7), ("1", "3", 9), ("1", "6", 14), ("2", "3", 10), ("2", "4", 15), ("3", "4", 11),
                  ("3", "6", 2), ("4", "5", 6), ("5", "6", 9)],
    },
}


def adj(g):
    a = {k: [] for k in g["pos"]}
    for u, v, w in g["edges"]:
        a[u].append((v, w))
        a[v].append((u, w))
    for k in a:
        a[k].sort()
    return a


def graph_scene(g, states=None, edge_states=None, labels=None, weights=False):
    states, edge_states = states or {}, edge_states or {}
    nodes = {k: (x, y, k, states.get(k, "default")) for k, (x, y) in g["pos"].items()}
    edges = []
    for u, v, w in g["edges"]:
        es = edge_states.get((u, v)) or edge_states.get((v, u)) or "default"
        edges.append((u, v, es, w if weights else ""))
    return {"nodes": nodes, "edges": edges, "labels": labels or {}}


def render_graph(sc):
    return graph2d.render(sc["nodes"], sc["edges"], node_labels=sc["labels"], height=360)


BFS_CODE = ["queue = [start];  visited = {start}", "while queue:", "    u = queue.pop(0)", "    for v in neighbours(u):",
            "        if v not in visited:", "            visited.add(v);  queue.append(v)"]
DFS_CODE = ["def dfs(u):", "    visited.add(u)", "    for v in neighbours(u):", "        if v not in visited:",
            "            dfs(v)   # go deep first", "    # backtrack"]
DIJ_CODE = ["dist = {all: ∞};  dist[start] = 0", "pq = [(0, start)]", "while pq:", "    d, u = pop_min(pq)   # settle u",
            "    for v, w in neighbours(u):", "        if d + w < dist[v]:", "            dist[v] = d + w;  push(pq, (dist[v], v))"]


def bfs_steps(g, start):
    a = adj(g)
    visited, order, tree = {start}, [], {}
    q = [start]
    S = [Step(graph_scene(g, {start: "compare"}), f"**Breadth-first search** explores the graph in rings: all neighbours "
                                                   f"of {start} first, then their neighbours, and so on. It uses a **queue**.", 0,
              {"queue": q.copy()})]
    while q:
        u = q.pop(0)
        order.append(u)
        st_ = {k: "visited" for k in order} | {k: "compare" for k in q} | {u: "active"}
        S.append(Step(graph_scene(g, st_, tree, {k: f"#{i + 1}" for i, k in enumerate(order)}), f"Dequeue **{u}** and explore its neighbours.",
                      2, {"queue": q.copy(), "order": order.copy()}))
        for v, _ in a[u]:
            if v not in visited:
                visited.add(v)
                q.append(v)
                tree[(u, v)] = "tree"
                st_ = {k: "visited" for k in order} | {k: "compare" for k in q} | {u: "active", v: "new"}
                S.append(Step(graph_scene(g, st_, tree | {(u, v): "active"}, {k: f"#{i + 1}" for i, k in enumerate(order)}),
                              f"{v} is new → mark visited and **enqueue** it.", 5, {"queue": q.copy(), "order": order.copy()}))
    S.append(Step(graph_scene(g, {k: "sorted" for k in order}, tree, {k: f"#{i + 1}" for i, k in enumerate(order)}),
                  f"BFS order: **{' → '.join(order)}**. The blue edges form a BFS tree, which gives the fewest-hops path "
                  "from the start to every node. Time O(V + E).", None))
    return S


def dfs_steps(g, start):
    a = adj(g)
    visited, order, tree, stack = set(), [], {}, []
    S = [Step(graph_scene(g, {start: "compare"}), "**Depth-first search** goes as deep as possible along one path before "
                                                  "backtracking. It uses recursion (a **stack**).", 0)]

    def lab():
        return {k: f"#{i + 1}" for i, k in enumerate(order)}

    def dfs(u, parent=None):
        visited.add(u)
        order.append(u)
        stack.append(u)
        if parent:
            tree[(parent, u)] = "tree"
        S.append(Step(graph_scene(g, {k: "visited" for k in order} | {k: "pivot" for k in stack} | {u: "active"}, tree, lab()),
                      f"Visit **{u}**" + (f" (came from {parent})." if parent else "."), 1, {"stack": stack.copy(), "order": order.copy()}))
        for v, _ in a[u]:
            if v not in visited:
                S.append(Step(graph_scene(g, {k: "visited" for k in order} | {k: "pivot" for k in stack} | {u: "active", v: "compare"},
                                          tree | {(u, v): "active"}, lab()), f"{v} is unvisited → go deeper.", 4, {"stack": stack.copy()}))
                dfs(v, u)
        stack.pop()
        if stack:
            S.append(Step(graph_scene(g, {k: "visited" for k in order} | {k: "pivot" for k in stack} | {stack[-1]: "active"}, tree, lab()),
                          f"All neighbours of {u} done → **backtrack** to {stack[-1]}.", 5, {"stack": stack.copy()}))

    dfs(start)
    S.append(Step(graph_scene(g, {k: "sorted" for k in order}, tree, lab()),
                  f"DFS order: **{' → '.join(order)}**. Used for cycle detection, topological sort, maze solving. O(V + E).", None))
    return S


def dijkstra_steps(g, start, target):
    a = adj(g)
    INF = float("inf")
    dist = {k: INF for k in g["pos"]}
    prev = {}
    dist[start] = 0
    pq = [(0, start)]
    done = set()

    def lab():
        return {k: ("∞" if d == INF else str(d)) for k, d in dist.items()}

    def path_edges():
        return {(prev[k], k): "tree" for k in prev}

    S = [Step(graph_scene(g, {start: "compare"}, labels=lab(), weights=True),
              f"**Dijkstra's algorithm** finds the cheapest path from {start} to every node (non-negative weights). "
              "Labels under nodes show the best known distance.", 0)]
    while pq:
        d, u = heapq.heappop(pq)
        if u in done:
            continue
        done.add(u)
        S.append(Step(graph_scene(g, {k: "sorted" for k in done} | {u: "active"}, path_edges(), lab(), True),
                      f"Pick the unsettled node with the smallest distance: **{u} ({d})**. Its distance is now final.", 3,
                      {"settled": sorted(done)}))
        for v, w in a[u]:
            if v in done:
                continue
            nd = d + w
            better = nd < dist[v]
            msg = (f"{u}→{v}: {d} + {w} = {nd} < {'∞' if dist[v] == INF else dist[v]} → **update** dist[{v}] = {nd}."
                   if better else f"{u}→{v}: {d} + {w} = {nd} ≥ {dist[v]} → no improvement.")
            if better:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
            S.append(Step(graph_scene(g, {k: "sorted" for k in done} | {u: "active", v: "new" if better else "compare"},
                                      path_edges() | {(u, v): "relax"}, lab(), True), msg, 6 if better else 5))
    path = [target]
    while path[-1] != start and path[-1] in prev:
        path.append(prev[path[-1]])
    path = path[::-1]
    pe = {(path[i], path[i + 1]): "path" for i in range(len(path) - 1)}
    S.append(Step(graph_scene(g, {k: "found" for k in path}, path_edges() | pe, lab(), True),
                  f"Shortest path {start} → {target}: **{' → '.join(path)}** with total cost **{dist[target]}**. "
                  "With a binary heap Dijkstra runs in O((V + E) log V).", None))
    return S


def _graph_pick(key):
    c1, c2 = st.columns(2)
    gname = c1.selectbox("Graph", list(GRAPHS), key=f"{key}_g")
    g = GRAPHS[gname]
    start = c2.selectbox("Start node", list(g["pos"]), key=f"{key}_s")
    return gname, g, start


def bfs_view():
    gname, g, s = _graph_pick("bfs")
    legend({"active": "current", "compare": "in queue", "visited": "visited", "new": "just discovered"})
    play(f"bfs_{gname}_{s}", bfs_steps(g, s), render_graph, BFS_CODE)


def dfs_view():
    gname, g, s = _graph_pick("dfs")
    legend({"active": "current", "pivot": "on the recursion stack", "visited": "finished"})
    play(f"dfs_{gname}_{s}", dfs_steps(g, s), render_graph, DFS_CODE)


def dijkstra_view():
    gname, g, s = _graph_pick("dij")
    nodes = list(g["pos"])
    t = st.selectbox("Destination", nodes, index=len(nodes) - 1, key="dij_t")
    legend({"active": "settling", "sorted": "settled", "new": "distance improved", "found": "shortest path"})
    play(f"dij_{gname}_{s}_{t}", dijkstra_steps(g, s, t), render_graph, DIJ_CODE)


TREES = Chapter("trees", "Trees", "🌳", "Hierarchies where every search halves the work.", [
    Lesson("Binary search tree", bst_view, "Insert and search by comparing at each level.",
           {"search (avg)": "O(log n)", "insert (avg)": "O(log n)", "worst": "O(n)", "space": "O(n)"}),
    Lesson("Tree traversals", traversal_view, "In-order, pre-order, post-order, level-order.", {"time": "O(n)", "space": "O(h)"}),
])

GRAPHS_CH = Chapter("graphs", "Graphs", "🕸️", "Networks of nodes and edges: maps, social networks, the internet.", [
    Lesson("Breadth-first search", bfs_view, "Explore level by level with a queue.", {"time": "O(V + E)", "space": "O(V)"}),
    Lesson("Depth-first search", dfs_view, "Go deep, then backtrack.", {"time": "O(V + E)", "space": "O(V)"}),
    Lesson("Dijkstra's shortest path", dijkstra_view, "Cheapest route with a priority queue.",
           {"time": "O((V+E) log V)", "space": "O(V)"}),
])
