"""Sorting lessons: bubble, selection, insertion, merge and quick sort."""
from __future__ import annotations

import streamlit as st

from engine.player import play

from .common import C_I, C_J, C_K, C_OK, C_P, Chapter, Lesson, array_input, complexity_badges, legend, render_array, step

LEG = {"default": "unsorted", "compare": "comparing", "swap": "swapping", "sorted": "in final position", "pivot": "pivot / key"}

# ------------------------------------------------------------------ generators
BUBBLE_CODE = ["for i in range(n - 1):", "    for j in range(n - 1 - i):", "        if a[j] > a[j + 1]:",
               "            swap(a[j], a[j + 1])", "    # a[n-1-i] is now in place", "return a"]


def bubble_steps(a):
    a = list(a)
    n = len(a)
    done = set()
    S = [step(a, f"Bubble sort repeatedly swaps neighbours that are out of order. After each pass, the largest "
                 f"remaining value has **bubbled up** to the end. We have **{n}** values.", 0)]
    comps = swaps = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comps += 1
            st_ = {k: "sorted" for k in done} | {j: "compare", j + 1: "compare"}
            S.append(step(a, f"Compare **a[{j}] = {a[j]}** with **a[{j + 1}] = {a[j + 1]}**.", 2, st_,
                          {j: [("j", C_J)], j + 1: [("j+1", C_J)]}, vars={"pass": i + 1, "comparisons": comps, "swaps": swaps}))
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
                swapped = True
                st_ = {k: "sorted" for k in done} | {j: "swap", j + 1: "swap"}
                S.append(step(a, f"{a[j + 1]} > {a[j]}, so **swap** them.", 3, st_, {j: [("j", C_J)], j + 1: [("j+1", C_J)]},
                              vars={"pass": i + 1, "comparisons": comps, "swaps": swaps}))
        done.add(n - 1 - i)
        S.append(step(a, f"End of pass {i + 1}: **{a[n - 1 - i]}** is locked in at index {n - 1 - i}.", 4,
                      {k: "sorted" for k in done}, vars={"pass": i + 1, "comparisons": comps, "swaps": swaps}))
        if not swapped:
            done |= set(range(n))
            S.append(step(a, "No swaps in this pass, so the array is already sorted. We can **stop early** "
                             "(that's why bubble sort's best case is O(n)).", 5, {k: "sorted" for k in range(n)},
                          vars={"comparisons": comps, "swaps": swaps}))
            return S
    S.append(step(a, f"Sorted! **{comps} comparisons** and **{swaps} swaps**.", 5, {k: "sorted" for k in range(n)},
                  vars={"comparisons": comps, "swaps": swaps}))
    return S


SELECTION_CODE = ["for i in range(n - 1):", "    min_idx = i", "    for j in range(i + 1, n):",
                  "        if a[j] < a[min_idx]: min_idx = j", "    swap(a[i], a[min_idx])", "return a"]


def selection_steps(a):
    a = list(a)
    n = len(a)
    S = [step(a, "Selection sort finds the **smallest** remaining value and puts it at the front, one position at a time.", 0)]
    comps = 0
    for i in range(n - 1):
        m = i
        base = {k: "sorted" for k in range(i)}
        S.append(step(a, f"Position **{i}**: assume the minimum is a[{i}] = {a[i]}.", 1, base | {i: "pivot"},
                      {i: [("i", C_I), ("min", C_P)]}, vars={"i": i, "min": a[m]}))
        for j in range(i + 1, n):
            comps += 1
            ptr = {i: [("i", C_I)], j: [("j", C_J)]}
            ptr.setdefault(m, []).append(("min", C_P))
            S.append(step(a, f"Is a[{j}] = {a[j]} smaller than current min {a[m]}?", 3, base | {m: "pivot", j: "compare"},
                          ptr, vars={"i": i, "min": a[m], "comparisons": comps}))
            if a[j] < a[m]:
                m = j
                S.append(step(a, f"Yes, the new minimum is **{a[m]}** at index {m}.", 3, base | {m: "pivot"},
                              {i: [("i", C_I)], m: [("min", C_P)]} if m != i else {i: [("i", C_I), ("min", C_P)]},
                              vars={"i": i, "min": a[m], "comparisons": comps}))
        if m != i:
            a[i], a[m] = a[m], a[i]
            S.append(step(a, f"Swap the minimum **{a[i]}** into position {i}.", 4, base | {i: "swap", m: "swap"},
                          {i: [("i", C_I)], m: [("min", C_P)]}, vars={"comparisons": comps}))
        else:
            S.append(step(a, f"{a[i]} is already the minimum - no swap needed.", 4, base | {i: "sorted"}, vars={"comparisons": comps}))
    S.append(step(a, f"Sorted with **{comps} comparisons**. Selection sort always does n(n-1)/2 comparisons: O(n²) in every case.",
                  5, {k: "sorted" for k in range(n)}))
    return S


INSERTION_CODE = ["for i in range(1, n):", "    key = a[i]", "    j = i - 1", "    while j >= 0 and a[j] > key:",
                  "        a[j + 1] = a[j];  j -= 1", "    a[j + 1] = key", "return a"]


def insertion_steps(a):
    a = list(a)
    n = len(a)
    S = [step(a, "Insertion sort grows a sorted region on the left. Each new value is **lifted out** and slid left "
                 "until it fits - like sorting playing cards in your hand.", 0, {0: "sorted"})]
    shifts = 0
    for i in range(1, n):
        key = a[i]
        sorted_part = {k: "sorted" for k in range(i)}
        S.append(step(a, f"Lift out **key = {key}** (index {i}).", 1, sorted_part | {i: "pivot"}, {i: [("key", C_P)]},
                      lift={i: 0.9}, vars={"key": key}))
        j = i - 1
        pos = i  # where the key currently "hovers"
        while j >= 0 and a[j] > key:
            S.append(step(a, f"a[{j}] = {a[j]} > {key}, so shift it one place right.", 3,
                          sorted_part | {j: "compare", pos: "pivot"}, {j: [("j", C_J)], pos: [("key", C_P)]},
                          lift={pos: 0.9}, vars={"key": key, "shifts": shifts}))
            a[j + 1], a[j] = a[j], key
            shifts += 1
            pos = j
            S.append(step(a, f"Shifted {a[j + 1]} to index {j + 1}.", 4, {k: "sorted" for k in range(i + 1)} | {pos: "pivot"},
                          {pos: [("key", C_P)]}, lift={pos: 0.9}, vars={"key": key, "shifts": shifts}))
            j -= 1
        if j >= 0:
            S.append(step(a, f"a[{j}] = {a[j]} ≤ {key}, so the key belongs at index {j + 1}.", 3,
                          {k: "sorted" for k in range(i + 1)} | {j: "compare", pos: "pivot"}, {j: [("j", C_J)], pos: [("key", C_P)]},
                          lift={pos: 0.9}, vars={"key": key, "shifts": shifts}))
        S.append(step(a, f"Drop **{key}** into place. The first {i + 1} values are now sorted.", 5,
                      {k: "sorted" for k in range(i + 1)} | {pos: "found"}, vars={"shifts": shifts}))
    S.append(step(a, f"Sorted with **{shifts} shifts**. On nearly-sorted data insertion sort is very fast - O(n) best case.",
                  6, {k: "sorted" for k in range(n)}))
    return S


MERGE_CODE = ["def merge_sort(a, lo, hi):", "    if hi - lo <= 1: return", "    mid = (lo + hi) // 2",
              "    merge_sort(a, lo, mid); merge_sort(a, mid, hi)", "    merge the two sorted halves:",
              "        take the smaller front element", "        write it back into a[k]"]


def merge_steps(a):
    a = list(a)
    n = len(a)
    S = [step(a, "Merge sort is **divide and conquer**: split the array in half, sort each half recursively, "
                 "then **merge** the two sorted halves.", 0)]

    def rng(lo, hi, st_="default"):
        return {k: ("dim" if not (lo <= k < hi) else st_) for k in range(n)}

    def ms(lo, hi, depth):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        S.append(step(a, f"Split **[{lo}..{hi - 1}]** into [{lo}..{mid - 1}] and [{mid}..{hi - 1}] (depth {depth}).", 2,
                      rng(lo, hi) | {k: "compare" for k in range(mid, hi)}, {lo: [("lo", C_I)], mid: [("mid", C_P)], hi - 1: [("hi", C_J)]},
                      vars={"depth": depth}))
        ms(lo, mid, depth + 1)
        ms(mid, hi, depth + 1)
        left, right = a[lo:mid], a[mid:hi]
        i = j = 0
        k = lo
        S.append(step(a, f"Merge sorted halves {left} and {right}.", 4, rng(lo, hi), vars={"left": left, "right": right}))
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                a[k] = left[i]
                msg = f"{left[i]} ≤ {right[j]}: take **{left[i]}** from the left half."
                i += 1
            else:
                a[k] = right[j]
                msg = f"{right[j]} < {left[i]}: take **{right[j]}** from the right half."
                j += 1
            S.append(step(a, msg, 6, rng(lo, hi) | {x: "sorted" for x in range(lo, k)} | {k: "new"}, {k: [("k", C_K)]},
                          vars={"left": left[i:], "right": right[j:]}))
            k += 1
        for v in left[i:] + right[j:]:
            a[k] = v
            S.append(step(a, f"Copy the remaining **{v}**.", 6, rng(lo, hi) | {x: "sorted" for x in range(lo, k)} | {k: "new"},
                          {k: [("k", C_K)]}))
            k += 1
        S.append(step(a, f"Range [{lo}..{hi - 1}] is sorted.", 4, rng(lo, hi, "sorted")))

    ms(0, n, 0)
    S.append(step(a, f"Done! Merge sort does about n·log₂n ≈ {int(n * max(1, n.bit_length() - 1))} operations here - "
                     "O(n log n) in every case, at the cost of O(n) extra memory.", 0, {k: "sorted" for k in range(n)}))
    return S


QUICK_CODE = ["def quick_sort(a, lo, hi):", "    if lo >= hi: return", "    pivot = a[hi];  i = lo",
              "    for j in range(lo, hi):", "        if a[j] < pivot: swap(a[i], a[j]); i += 1",
              "    swap(a[i], a[hi])   # pivot in place", "    quick_sort(a, lo, i-1); quick_sort(a, i+1, hi)"]


def quick_steps(a):
    a = list(a)
    n = len(a)
    final = set()
    S = [step(a, "Quick sort picks a **pivot**, moves everything smaller to its left and larger to its right "
                 "(partitioning), then sorts each side recursively. Here the pivot is the last element (Lomuto scheme).", 0)]

    def base(lo, hi):
        return {k: ("sorted" if k in final else ("dim" if not (lo <= k <= hi) else "default")) for k in range(n)}

    def qs(lo, hi):
        if lo > hi:
            return
        if lo == hi:
            final.add(lo)
            S.append(step(a, f"Single element {a[lo]} is already in place.", 1, base(lo, hi) | {lo: "sorted"}))
            return
        pivot = a[hi]
        i = lo
        S.append(step(a, f"Partition [{lo}..{hi}] with **pivot = {pivot}**.", 2, base(lo, hi) | {hi: "pivot"},
                      {hi: [("pivot", C_P)], lo: [("i", C_I)]}, vars={"pivot": pivot, "i": i}))
        for j in range(lo, hi):
            ptr = {hi: [("pivot", C_P)]}
            ptr.setdefault(i, []).append(("i", C_I))
            ptr.setdefault(j, []).append(("j", C_J))
            S.append(step(a, f"Is a[{j}] = {a[j]} < {pivot}?", 4, base(lo, hi) | {hi: "pivot", j: "compare"}, ptr,
                          vars={"pivot": pivot, "i": i, "j": j}))
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                S.append(step(a, f"Yes - swap it into the 'smaller' zone at index {i}, then i = {i + 1}.", 4,
                              base(lo, hi) | {hi: "pivot", i: "swap", j: "swap"}, {i: [("i", C_I)], j: [("j", C_J)], hi: [("pivot", C_P)]},
                              vars={"pivot": pivot, "i": i + 1}))
                i += 1
        a[i], a[hi] = a[hi], a[i]
        final.add(i)
        S.append(step(a, f"Put the pivot **{pivot}** at index {i}. Everything left is smaller, everything right is larger.",
                      5, base(lo, hi) | {i: "sorted"}, {i: [("pivot", C_OK)]}))
        qs(lo, i - 1)
        qs(i + 1, hi)

    qs(0, n - 1)
    S.append(step(a, "Sorted! Average O(n log n); worst case O(n²) when the pivot is always the smallest/largest "
                     "(e.g. already-sorted input with this pivot choice).", 6, {k: "sorted" for k in range(n)}))
    return S


# ------------------------------------------------------------------ views
def _view(key, gen, code, default):
    a = array_input(key, default)
    legend(LEG)
    play(f"{key}_{a}", gen(a), render_array, code)


def bubble():
    _view("bubble", bubble_steps, BUBBLE_CODE, [5, 1, 4, 2, 8, 3])


def selection():
    _view("selection", selection_steps, SELECTION_CODE, [29, 10, 14, 37, 13, 5])


def insertion():
    _view("insertion", insertion_steps, INSERTION_CODE, [12, 11, 13, 5, 6, 9])


def merge():
    _view("merge", merge_steps, MERGE_CODE, [38, 27, 43, 3, 9, 82, 10, 15])


def quick():
    _view("quick", quick_steps, QUICK_CODE, [10, 80, 30, 90, 40, 50, 70])


def compare_view():
    """Run all algorithms on the same input and compare work done."""
    import pandas as pd
    import plotly.express as px
    from random import Random
    st.markdown("Run every algorithm on the **same random inputs** and count the steps each one needs.")
    c1, c2 = st.columns(2)
    n = c1.slider("Array size n", 5, 40, 16)
    kind = c2.selectbox("Input order", ["random", "already sorted", "reversed", "nearly sorted"])
    rnd = Random(1)
    a = rnd.sample(range(1, 100), n)
    if kind == "already sorted":
        a.sort()
    elif kind == "reversed":
        a.sort(reverse=True)
    elif kind == "nearly sorted":
        a.sort()
        for _ in range(max(1, n // 8)):
            i, j = rnd.randrange(n), rnd.randrange(n)
            a[i], a[j] = a[j], a[i]
    rows = []
    for name, g in [("Bubble", bubble_steps), ("Selection", selection_steps), ("Insertion", insertion_steps),
                    ("Merge", merge_steps), ("Quick", quick_steps)]:
        rows.append({"algorithm": name, "animation steps": len(g(a))})
    df = pd.DataFrame(rows)
    st.plotly_chart(px.bar(df, x="algorithm", y="animation steps", color="algorithm", text="animation steps",
                           title=f"Work needed to sort {n} {kind} values"), width="stretch")
    st.info("Try **already sorted**: bubble and insertion sort finish almost instantly (O(n) best case) while "
            "quick sort with a last-element pivot hits its O(n²) worst case.")


CHAPTER = Chapter("sorting", "Sorting", "📶", "Five classic ways to put things in order - and why their speeds differ.", [
    Lesson("Bubble sort", bubble, "Swap neighbours until nothing is out of order.",
           {"best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"}),
    Lesson("Selection sort", selection, "Repeatedly select the minimum and move it to the front.",
           {"best": "O(n²)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"}),
    Lesson("Insertion sort", insertion, "Insert each value into a growing sorted region.",
           {"best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"}),
    Lesson("Merge sort", merge, "Divide, sort the halves, merge.",
           {"best": "O(n log n)", "average": "O(n log n)", "worst": "O(n log n)", "space": "O(n)"}),
    Lesson("Quick sort", quick, "Partition around a pivot, recurse on each side.",
           {"best": "O(n log n)", "average": "O(n log n)", "worst": "O(n²)", "space": "O(log n)"}),
    Lesson("Sorting showdown", compare_view, "Compare all five algorithms on the same input."),
])
