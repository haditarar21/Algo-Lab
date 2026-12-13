"""Searching lessons: linear and binary search."""
from __future__ import annotations

import math

import streamlit as st

from engine.player import play

from .common import C_I, C_J, C_K, C_P, Chapter, Lesson, array_input, legend, render_array, step

LINEAR_CODE = ["for i in range(n):", "    if a[i] == target:", "        return i", "return -1   # not found"]


def linear_steps(a, target):
    S = [step(a, f"Linear search checks every element from left to right until it finds **{target}**.", 0)]
    for i, v in enumerate(a):
        visited = {k: "visited" for k in range(i)}
        S.append(step(a, f"Check a[{i}] = {v}. Is it {target}?", 1, visited | {i: "compare"}, {i: [("i", C_I)]},
                      vars={"target": target, "checks": i + 1}))
        if v == target:
            S.append(step(a, f"**Found {target} at index {i}** after {i + 1} checks.", 2, visited | {i: "found"},
                          {i: [("found", "#22c55e")]}, vars={"checks": i + 1}))
            return S
    S.append(step(a, f"Reached the end: **{target} is not in the array** ({len(a)} checks - the worst case, O(n)).", 3,
                  {k: "visited" for k in range(len(a))}, vars={"checks": len(a)}))
    return S


BINARY_CODE = ["lo, hi = 0, n - 1", "while lo <= hi:", "    mid = (lo + hi) // 2", "    if a[mid] == target: return mid",
               "    elif a[mid] < target: lo = mid + 1", "    else: hi = mid - 1", "return -1"]


def binary_steps(a, target):
    a = sorted(a)
    n = len(a)
    lo, hi = 0, n - 1
    S = [step(a, f"Binary search needs a **sorted** array. Each step looks at the middle and throws away half "
                 f"of the remaining range. At most ⌈log₂({n}+1)⌉ = {math.ceil(math.log2(n + 1))} checks.", 0,
              pointers={lo: [("lo", C_I)], hi: [("hi", C_J)]})]
    checks = 0

    def states(lo, hi, extra=None):
        d = {k: "dim" for k in range(n) if not (lo <= k <= hi)}
        return d | (extra or {})

    while lo <= hi:
        mid = (lo + hi) // 2
        checks += 1
        ptr = {}
        for idx, name, col in [(lo, "lo", C_I), (hi, "hi", C_J), (mid, "mid", C_K)]:
            ptr.setdefault(idx, []).append((name, col))
        S.append(step(a, f"Range [{lo}..{hi}] → mid = ({lo}+{hi})//2 = **{mid}**, a[mid] = {a[mid]}.", 2,
                      states(lo, hi, {mid: "compare"}), ptr, vars={"target": target, "lo": lo, "hi": hi, "mid": mid, "checks": checks}))
        if a[mid] == target:
            S.append(step(a, f"**Found {target} at index {mid}** in just {checks} checks!", 3, states(lo, hi, {mid: "found"}),
                          {mid: [("found", "#22c55e")]}, vars={"checks": checks}))
            return S
        if a[mid] < target:
            S.append(step(a, f"{a[mid]} < {target}, so the target must be on the **right**. Discard [{lo}..{mid}].", 4,
                          states(mid + 1, hi), {mid + 1: [("lo", C_I)]} if mid + 1 < n else {}, vars={"lo": mid + 1, "hi": hi}))
            lo = mid + 1
        else:
            S.append(step(a, f"{a[mid]} > {target}, so the target must be on the **left**. Discard [{mid}..{hi}].", 5,
                          states(lo, mid - 1), {mid - 1: [("hi", C_J)]} if mid - 1 >= 0 else {}, vars={"lo": lo, "hi": mid - 1}))
            hi = mid - 1
    S.append(step(a, f"lo > hi - the range is empty, so **{target} is not present** ({checks} checks).", 6,
                  {k: "dim" for k in range(n)}, vars={"checks": checks}))
    return S


def linear():
    a = array_input("linear", [7, 3, 9, 1, 12, 5, 8, 4])
    target = st.number_input("Target", value=12, step=1, key="lin_t")
    legend({"compare": "checking", "visited": "already checked", "found": "found"})
    play(f"lin_{a}_{target}", linear_steps(a, int(target)), render_array, LINEAR_CODE)


def binary():
    a = array_input("binary", [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], sort=True, label="Sorted array (it will be sorted for you)")
    target = st.number_input("Target", value=23, step=1, key="bin_t")
    legend({"compare": "middle element", "dim": "discarded", "found": "found"})
    play(f"bin_{a}_{target}", binary_steps(a, int(target)), render_array, BINARY_CODE)


def compare():
    import pandas as pd
    import plotly.express as px
    st.markdown("How many checks does each search need in the **worst case** as the array grows?")
    n = st.slider("Array size", 10, 100000, 1000, step=10, key="sc_n")
    c = st.columns(2)
    c[0].metric("Linear search (worst)", f"{n:,} checks")
    c[1].metric("Binary search (worst)", f"{math.ceil(math.log2(n + 1))} checks")
    xs = [10, 100, 1000, 10000, 100000, 1000000]
    df = pd.DataFrame({"n": xs * 2, "checks": xs + [math.ceil(math.log2(x + 1)) for x in xs],
                       "algorithm": ["linear O(n)"] * len(xs) + ["binary O(log n)"] * len(xs)})
    st.plotly_chart(px.line(df, x="n", y="checks", color="algorithm", markers=True, log_x=True, log_y=True,
                            title="Worst-case checks (log-log scale)"), width="stretch")
    st.info("Searching a phone book of 1,000,000 names takes at most **20** binary-search checks.")


CHAPTER = Chapter("searching", "Searching", "🔎", "Finding a value: check everything, or halve the problem.", [
    Lesson("Linear search", linear, "Walk through every element.", {"best": "O(1)", "average": "O(n)", "worst": "O(n)", "space": "O(1)"}),
    Lesson("Binary search", binary, "Halve the sorted range each step.",
           {"best": "O(1)", "average": "O(log n)", "worst": "O(log n)", "space": "O(1)"}),
    Lesson("Linear vs binary", compare, "See logarithmic growth in action."),
])
