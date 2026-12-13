"""Checks that every step generator ends in a correct state. Run: python -m pytest tests"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lessons import sorting, searching, structures, trees_graphs as tg, bigo  # noqa: E402
from engine import iso, graph2d  # noqa: E402

rnd = random.Random(0)
CASES = [[5, 1, 4, 2, 8], [1], [2, 1], [3, 3, 1, 2], list(range(10, 0, -1)), list(range(1, 11))] + \
        [[rnd.randint(1, 50) for _ in range(rnd.randint(2, 12))] for _ in range(40)]


def test_sorts_end_sorted_and_render():
    for gen in (sorting.bubble_steps, sorting.selection_steps, sorting.insertion_steps, sorting.merge_steps, sorting.quick_steps):
        for a in CASES:
            steps = gen(a)
            assert steps[-1].scene["values"] == sorted(a), (gen.__name__, a)
            for s in steps[:3] + steps[-2:]:
                assert iso.render(iso.array_scene(**s.scene)).startswith("<svg")


def test_searches():
    for a in CASES:
        t = rnd.choice(a)
        assert "Found" in searching.linear_steps(a, t)[-1].msg
        assert "Found" in searching.binary_steps(a, t)[-1].msg
        assert "not" in searching.binary_steps(a, 999)[-1].msg


def test_structures():
    ops = structures.parse_ops("push 1, push 2, pop, peek, pop, pop")
    assert len(structures.stack_steps(ops)) > 5
    assert "balanced** ✅" in structures.paren_steps("{[()()]}")[-1].msg
    assert "unbalanced" in structures.paren_steps("([)]")[-1].msg
    assert "[1, 9, 2, 3]" in structures.ll_insert_steps([1, 2, 3], 1, 9)[-1].msg
    assert "[1, 3]" in structures.ll_delete_steps([1, 2, 3], 2)[-1].msg
    assert structures.array_insert_steps([1, 2, 3], 0, 9)[-1].scene["values"] == [9, 1, 2, 3]
    assert structures.array_delete_steps([1, 2, 3], 0)[-1].scene["values"] == [2, 3, None]
    for s in structures.hash_steps([15, 22, 8, 29], 7, 29):
        assert iso.render(s.scene).startswith("<svg")


def test_trees_graphs():
    steps = tg.traversal_steps([50, 30, 70, 20, 40], "In-order (L, root, R)")
    assert steps[-1].vars["output"] == [20, 30, 40, 50, 70]
    assert "found" in tg.bst_steps([50, 30, 70], 30)[-2].msg
    g = tg.GRAPHS["City map"]
    assert "cost **16**" in tg.dijkstra_steps(g, "A", "H")[-1].msg  # A-B-D-F-H = 4+5+6+1
    for s in tg.bfs_steps(g, "A") + tg.dfs_steps(g, "A"):
        assert tg.render_graph(s.scene).startswith("<svg")


def test_bigo():
    for k in bigo.COUNT_CODE:
        assert iso.render(bigo.count_steps(k, 5)[-1].scene).startswith("<svg")
    r = bigo._counted_sorts(list(range(100, 0, -1)))
    assert r["Bubble sort  O(n²)"] == 4950
