"""Big-O notation lessons."""
from __future__ import annotations

import math
import random

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from engine import iso
from engine.iso import Box, Scene, Text
from engine.player import Step, play

from .common import Chapter, Lesson

FUNCS = {
    "O(1)": lambda n: 1,
    "O(log n)": lambda n: math.log2(n) if n > 0 else 0,
    "O(n)": lambda n: n,
    "O(n log n)": lambda n: n * math.log2(n) if n > 0 else 0,
    "O(n²)": lambda n: n ** 2,
    "O(2ⁿ)": lambda n: 2 ** n,
    "O(n!)": lambda n: math.factorial(int(n)) if n <= 170 else float("inf"),
}
COLORS = ["#10b981", "#06b6d4", "#6366f1", "#8b5cf6", "#f59e0b", "#ef4444", "#991b1b"]
EXAMPLES = {
    "O(1)": "array access, push/pop on a stack, hash lookup",
    "O(log n)": "binary search, balanced-tree lookup",
    "O(n)": "linear search, summing a list",
    "O(n log n)": "merge sort, heap sort, efficient sorting",
    "O(n²)": "bubble/selection/insertion sort, comparing all pairs",
    "O(2ⁿ)": "all subsets, naive recursive Fibonacci",
    "O(n!)": "all permutations, brute-force travelling salesman",
}


def growth_view():
    st.markdown("**Big-O** describes how the number of operations grows as the input size **n** grows - "
                "ignoring constants and smaller terms. Drag the slider and watch the curves separate.")
    c1, c2 = st.columns([3, 1])
    n = c1.slider("Input size n", 1, 60, 20, key="g_n")
    log = c2.toggle("Log scale", value=False, key="g_log")
    chosen = st.multiselect("Complexities", list(FUNCS), default=list(FUNCS)[:6], key="g_sel")
    xs = list(range(1, n + 1))
    fig = go.Figure()
    for (name, f), col in zip(FUNCS.items(), COLORS):
        if name not in chosen:
            continue
        ys = [f(x) for x in xs]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=name, line=dict(width=3, color=col)))
    fig.update_layout(height=420, template="plotly_white", xaxis_title="n (input size)", yaxis_title="operations",
                      legend=dict(orientation="h", y=1.1), margin=dict(t=30))
    if log:
        fig.update_yaxes(type="log")
    else:
        fig.update_yaxes(range=[0, max(n * 4, n * math.log2(max(n, 2)) * 1.6)])
    st.plotly_chart(fig, width="stretch")
    rows = []
    for name, f in FUNCS.items():
        v = f(n)
        secs = v / 1e9
        rows.append({"complexity": name, f"operations at n = {n}": f"{v:,.0f}" if v < 1e15 else f"{v:.2e}",
                     "time @ 1 billion ops/s": ("instant" if secs < 1e-3 else f"{secs:.3g} s" if secs < 3600 else
                                               f"{secs / 3.15e7:.3g} years"),
                     "typical examples": EXAMPLES[name]})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.info("Rule of thumb: O(1), O(log n) and O(n) scale to billions of items; O(n²) gets slow around 10⁵; "
            "O(2ⁿ) and O(n!) are only usable for tiny n.")


# ------------------------------------------------------------------ counting operations
COUNT_CODE = {
    "O(1)": ["def first(a):", "    return a[0]          # 1 operation"],
    "O(log n)": ["i = n", "while i > 1:", "    i = i // 2           # halve each time", "    count += 1"],
    "O(n)": ["for i in range(n):", "    count += 1           # n operations"],
    "O(n²)": ["for i in range(n):", "    for j in range(n):", "        count += 1       # n × n operations"],
}


def grid_scene(n, lit, kind, current=None):
    sc = Scene(scale=40 if n <= 6 else 32)
    if kind == "O(n²)":
        for i in range(n):
            for j in range(n):
                k = i * n + j
                state = "active" if k == current else ("default" if k < lit else "dim")
                sc.boxes.append(Box(j * 1.05, i * 1.05, 0, 0.85, 0.85, 0.45 if k < lit else 0.12, state, ""))
        sc.texts.append(Text(n * 0.52, -0.5, 0, "j →", color="#64748b"))
        sc.texts.append(Text(-0.6, n * 0.52, 0, "i ↓", color="#64748b"))
        sc.floor = (-0.3, -0.3, n * 1.05 + 0.1, n * 1.05 + 0.1)
    else:
        total = n
        for k in range(total):
            if kind == "O(1)":
                state = "active" if (k == 0 and lit) else "dim"
                hgt = 0.45 if (k == 0 and lit) else 0.12
            elif kind == "O(log n)":
                hits = []
                i = n
                while i > 1:
                    i //= 2
                    hits.append(i)
                idx = hits[:lit]
                state = "active" if (idx and k == idx[-1]) else ("default" if k in idx else "dim")
                hgt = 0.45 if k in idx else 0.12
            else:
                state = "active" if k == current else ("default" if k < lit else "dim")
                hgt = 0.45 if k < lit else 0.12
            sc.boxes.append(Box(k * 1.05, 0, 0, 0.85, 0.85, hgt, state, ""))
        sc.floor = (-0.3, -0.3, n * 1.05 + 0.1, 1.15)
    return sc


def count_steps(kind, n):
    S = [Step(grid_scene(n, 0, kind), f"Each cube is one unit of work for an input of size **n = {n}**. "
                                      f"Let's count how many cubes light up for **{kind}**.", 0, {"n": n, "ops": 0})]
    if kind == "O(1)":
        S.append(Step(grid_scene(n, 1, kind), "Just **one** operation, whatever n is. Constant time.", 1, {"n": n, "ops": 1}))
    elif kind == "O(n)":
        for k in range(n):
            S.append(Step(grid_scene(n, k + 1, kind, k), f"Iteration i = {k}.", 1, {"n": n, "ops": k + 1}))
        S[-1].msg += f" Total **{n}** operations - it grows in a straight line with n."
    elif kind == "O(n²)":
        for k in range(n * n):
            i, j = divmod(k, n)
            S.append(Step(grid_scene(n, k + 1, kind, k), f"i = {i}, j = {j}.", 2, {"n": n, "i": i, "j": j, "ops": k + 1}))
        S[-1].msg += f" Total **{n}² = {n * n}** operations. Double n → 4× the work."
    else:
        i, c = n, 0
        while i > 1:
            i //= 2
            c += 1
            S.append(Step(grid_scene(n, c, kind), f"Halve: i = {i}.", 2, {"n": n, "i": i, "ops": c}))
        S.append(Step(grid_scene(n, c, kind), f"Only **{c}** steps (≈ log₂{n} = {math.log2(n):.1f}). "
                                              "Doubling n adds just one more step.", 3, {"n": n, "ops": c}))
    return S


def counting_view():
    c1, c2 = st.columns(2)
    kind = c1.radio("Code pattern", list(COUNT_CODE), horizontal=True, key="cnt_k")
    n = c2.slider("n", 2, 12 if kind != "O(n²)" else 7, 6, key="cnt_n")
    play(f"cnt_{kind}_{n}", count_steps(kind, n), iso.render, COUNT_CODE[kind])


# ------------------------------------------------------------------ algorithm race (empirical)
def _counted_sorts(a):
    res = {}
    b = a[:]
    c = 0
    for i in range(len(b)):
        for j in range(len(b) - 1 - i):
            c += 1
            if b[j] > b[j + 1]:
                b[j], b[j + 1] = b[j + 1], b[j]
    res["Bubble sort  O(n²)"] = c
    b, c = a[:], 0
    for i in range(1, len(b)):
        k, j = b[i], i - 1
        while j >= 0:
            c += 1
            if b[j] <= k:
                break
            b[j + 1] = b[j]
            j -= 1
        b[j + 1] = k
    res["Insertion sort  O(n²)"] = c
    cnt = [0]

    def ms(x):
        if len(x) <= 1:
            return x
        m = len(x) // 2
        L, R = ms(x[:m]), ms(x[m:])
        out, i, j = [], 0, 0
        while i < len(L) and j < len(R):
            cnt[0] += 1
            if L[i] <= R[j]:
                out.append(L[i]); i += 1
            else:
                out.append(R[j]); j += 1
        return out + L[i:] + R[j:]

    ms(a[:])
    res["Merge sort  O(n log n)"] = cnt[0]
    c = 0
    for x in a:
        c += 1
    res["Linear scan  O(n)"] = c
    lo, hi, c, s = 0, len(a) - 1, 0, sorted(a)
    t = s[-1]
    while lo <= hi:
        c += 1
        mid = (lo + hi) // 2
        if s[mid] == t:
            break
        if s[mid] < t:
            lo = mid + 1
        else:
            hi = mid - 1
    res["Binary search  O(log n)"] = c
    return res


def race_view():
    st.markdown("Theory meets practice: we **run real algorithms** and count their comparisons for growing n.")
    nmax = st.slider("Largest n", 50, 1000, 400, step=50, key="race_n")
    sizes = [int(nmax * f) for f in (0.1, 0.25, 0.5, 0.75, 1.0)]
    rnd = random.Random(42)
    rows = []
    for n in sizes:
        a = [rnd.randint(0, 10_000) for _ in range(n)]
        for k, v in _counted_sorts(a).items():
            rows.append({"n": n, "algorithm": k, "comparisons": v})
    df = pd.DataFrame(rows)
    fig = go.Figure()
    for (name, g), col in zip(df.groupby("algorithm", sort=False), COLORS[::-1]):
        fig.add_trace(go.Scatter(x=g.n, y=g.comparisons, mode="lines+markers", name=name, line=dict(width=3)))
    fig.update_layout(template="plotly_white", height=430, xaxis_title="n", yaxis_title="comparisons counted",
                      legend=dict(orientation="h", y=1.12), margin=dict(t=30))
    st.plotly_chart(fig, width="stretch")
    piv = df.pivot(index="algorithm", columns="n", values="comparisons")
    st.dataframe(piv, width="stretch")
    st.info(f"At n = {sizes[-1]}, bubble sort needed about "
            f"{piv.loc['Bubble sort  O(n²)', sizes[-1]] / max(piv.loc['Merge sort  O(n log n)', sizes[-1]], 1):.0f}× "
            "more comparisons than merge sort - and the gap keeps widening as n grows.")


CHAPTER = Chapter("big-o", "Big-O notation", "📈", "How to measure an algorithm's speed without a stopwatch.", [
    Lesson("Growth of functions", growth_view, "Compare O(1) to O(n!) on one chart."),
    Lesson("Counting operations", counting_view, "Watch loops light up cubes one operation at a time."),
    Lesson("Algorithm race", race_view, "Run real algorithms and measure their growth."),
])
