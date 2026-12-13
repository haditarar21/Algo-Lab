"""Data-structure lessons: arrays, stacks, queues, linked lists and hash tables."""
from __future__ import annotations

import re

import streamlit as st

from engine import iso
from engine.iso import Arrow, Box, Scene, Text
from engine.player import Step, play

from .common import C_I, C_J, C_K, C_OK, Chapter, Lesson, array_input, legend, render_array, step


def _render_scene(sc: Scene) -> str:
    return iso.render(sc)


# ================================================================== arrays
ARRAY_INSERT_CODE = ["# insert value at index", "for k in range(n, index, -1):", "    a[k] = a[k - 1]   # shift right",
                     "a[index] = value", "n += 1"]
ARRAY_DELETE_CODE = ["# delete element at index", "for k in range(index, n - 1):", "    a[k] = a[k + 1]   # shift left",
                     "a[n - 1] = empty", "n -= 1"]
ARRAY_ACCESS_CODE = ["# random access", "address = base + index * element_size", "return memory[address]"]


def array_access_steps(a, idx):
    idx = max(0, min(idx, len(a) - 1))
    S = [step(a, "An array stores elements in **one contiguous block of memory**, so the address of any element "
                 "can be computed directly.", 0, heights=False)]
    S.append(step(a, f"Address of a[{idx}] = base + {idx} × 4 bytes = **base + {idx * 4}**. One calculation - no "
                     "matter how big the array is.", 1, {idx: "compare"}, {idx: [(f"a[{idx}]", C_K)]}, heights=False,
                  vars={"base": "0x1000", "address": hex(0x1000 + idx * 4)}))
    S.append(step(a, f"Read the value **{a[idx]}** directly. Access is **O(1)**.", 2, {idx: "found"},
                  {idx: [(f"a[{idx}]", "#22c55e")]}, heights=False))
    return S


def array_insert_steps(a, idx, value):
    a = list(a)
    n = len(a)
    idx = max(0, min(idx, n))
    cur = a + [None]
    S = [step(cur, f"Insert **{value}** at index {idx}. The array has a free slot at the end, but every element "
                   f"from index {idx} onward must **shift right** first.", 0, heights=False)]
    shifts = 0
    for k in range(n, idx, -1):
        cur[k] = cur[k - 1]
        shifts += 1
        S.append(step(cur, f"Move a[{k - 1}] = {cur[k]} to index {k}.", 2, {k: "compare", k - 1: "dim"},
                      {k: [("k", C_J)]}, heights=False, vars={"shifts": shifts}))
    cur[idx] = value
    S.append(step(cur, f"Write **{value}** into the gap at index {idx}. That took **{shifts} shifts** - inserting "
                       "near the front is O(n).", 3, {idx: "new"}, {idx: [("new", "#06b6d4")]}, heights=False,
                  vars={"shifts": shifts, "n": n + 1}))
    return S


def array_delete_steps(a, idx):
    a = list(a)
    n = len(a)
    idx = max(0, min(idx, n - 1))
    cur = list(a)
    S = [step(cur, f"Delete the element at index {idx} (value **{cur[idx]}**).", 0, {idx: "swap"}, {idx: [("del", "#ef4444")]},
              heights=False)]
    shifts = 0
    for k in range(idx, n - 1):
        cur[k] = cur[k + 1]
        shifts += 1
        S.append(step(cur, f"Move a[{k + 1}] = {cur[k]} left to index {k}.", 2, {k: "compare"}, {k: [("k", C_J)]},
                      heights=False, vars={"shifts": shifts}))
    cur[n - 1] = None
    S.append(step(cur, f"The last slot is now free. **{shifts} shifts** - deletion is O(n) in the worst case.", 3,
                  heights=False, vars={"shifts": shifts, "n": n - 1}))
    return S


def arrays_view():
    a = array_input("arr", [4, 8, 15, 16, 23, 42], max_len=10)
    op = st.radio("Operation", ["Access by index", "Insert", "Delete"], horizontal=True, key="arr_op")
    c1, c2 = st.columns(2)
    idx = c1.number_input("Index", 0, len(a), min(2, len(a) - 1), key="arr_idx")
    if op == "Access by index":
        play(f"arr_acc_{a}_{idx}", array_access_steps(a, int(idx)), render_array, ARRAY_ACCESS_CODE)
    elif op == "Insert":
        val = c2.number_input("Value to insert", 1, 99, 99, key="arr_val")
        play(f"arr_ins_{a}_{idx}_{val}", array_insert_steps(a, int(idx), int(val)), render_array, ARRAY_INSERT_CODE)
    else:
        play(f"arr_del_{a}_{idx}", array_delete_steps(a, int(idx)), render_array, ARRAY_DELETE_CODE)


# ================================================================== stack
STACK_CODE = ["push(x):  top += 1;  data[top] = x", "pop():    x = data[top];  top -= 1;  return x",
              "peek():   return data[top]", "is_empty(): return top == -1"]


def stack_scene(items, states=None, incoming=None, incoming_state="new", x0=0.0, y0=0.0, scale=40, label_top=True):
    states = states or {}
    sc = Scene(scale=scale)
    for k, v in enumerate(items):
        sc.boxes.append(Box(x0, y0, k * 0.62, 1.2, 1.2, 0.55, states.get(k, "default"), str(v), label_on="front"))
    if items and label_top:
        sc.texts.append(Text(x0 + 0.6, y0 + 0.6, len(items) * 0.62, "top", pill=C_K, dy=-26))
    if incoming is not None:
        sc.boxes.append(Box(x0 + 2.2, y0, (len(items)) * 0.62 + 0.4, 1.2, 1.2, 0.55, incoming_state, str(incoming), label_on="front"))
    sc.floor = (x0 - 0.4, y0 - 0.4, x0 + 1.6 + (2.6 if incoming is not None else 0), y0 + 1.6)
    if not items and incoming is None:
        sc.texts.append(Text(x0 + 0.6, y0 + 0.6, 0.2, "empty", color="#94a3b8"))
    return sc


def parse_ops(text):
    ops = []
    for part in re.split(r"[,;\n]+", text):
        p = part.strip().lower().split()
        if not p:
            continue
        if p[0] in ("push", "enqueue", "insert", "add") and len(p) > 1:
            ops.append((p[0], p[1]))
        elif p[0] in ("pop", "dequeue", "peek", "front"):
            ops.append((p[0], None))
    return ops[:14]


def stack_steps(ops):
    items = []
    S = [Step(stack_scene(items), "A **stack** is Last-In-First-Out (LIFO), like a pile of plates: you only add to "
                                  "and remove from the **top**. Every operation is O(1).", None)]
    for op, v in ops:
        if op in ("push", "insert", "add", "enqueue"):
            S.append(Step(stack_scene(items, incoming=v), f"**push({v})**: the new plate arrives...", 0, {"size": len(items)}))
            items.append(v)
            S.append(Step(stack_scene(items, {len(items) - 1: "new"}), f"...and lands on top. Size = {len(items)}.", 0,
                          {"size": len(items), "top": v}))
        elif op in ("pop", "dequeue"):
            if not items:
                S.append(Step(stack_scene(items), "**pop()** on an empty stack → *stack underflow* error!", 3, {"size": 0}))
                continue
            S.append(Step(stack_scene(items, {len(items) - 1: "swap"}), f"**pop()**: remove the top element {items[-1]}.", 1,
                          {"size": len(items)}))
            v2 = items.pop()
            S.append(Step(stack_scene(items, incoming=v2, incoming_state="dim"), f"Returned **{v2}**. Size = {len(items)}.", 1,
                          {"size": len(items), "returned": v2}))
        else:
            if items:
                S.append(Step(stack_scene(items, {len(items) - 1: "compare"}), f"**peek()** looks at the top without removing it: "
                                                                              f"**{items[-1]}**.", 2, {"size": len(items)}))
            else:
                S.append(Step(stack_scene(items), "**peek()** on an empty stack - nothing to see.", 3))
    S.append(Step(stack_scene(items), f"Final stack (bottom → top): {items}.", None, {"size": len(items)}))
    return S


def stack_view():
    txt = st.text_input("Operations", "push 4, push 7, push 1, pop, push 9, peek, pop, pop", key="stk_ops",
                        help="Use push X, pop and peek, separated by commas")
    legend({"new": "just pushed", "swap": "being popped", "compare": "peeked"})
    play(f"stk_{txt}", stack_steps(parse_ops(txt)), _render_scene, STACK_CODE)


PAREN_CODE = ["for ch in s:", "    if ch in '([{': stack.push(ch)", "    else:", "        if stack.empty() or not match(stack.pop(), ch):",
              "            return False", "return stack.empty()"]


def paren_scene(s, i, stack, st_states=None, char_state="compare"):
    sc = stack_scene(stack, st_states, x0=-3.2, y0=0.0, scale=36, label_top=bool(stack))
    for k, ch in enumerate(s):
        state = "visited" if k < i else (char_state if k == i else "default")
        sc.boxes.append(Box(k * 0.95, 0, 0, 0.8, 0.8, 0.5, state, ch))
    if 0 <= i < len(s):
        sc.texts.append(Text(i * 0.95 + 0.4, 0.4, 0.5, "i", pill=C_I, dy=-12))
    sc.texts.append(Text(-2.6, 1.2, 0, "stack", color="#64748b", dy=22))
    sc.floor = None
    return sc


def paren_steps(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    S = [Step(paren_scene(s, -1, stack), f"Check whether **{s}** has balanced brackets using a stack: push every opener, "
                                         "and every closer must match the most recent opener.", 0)]
    for i, ch in enumerate(s):
        if ch in "([{":
            stack.append(ch)
            S.append(Step(paren_scene(s, i, stack, {len(stack) - 1: "new"}), f"'{ch}' is an opener → **push** it.", 1))
        elif ch in ")]}":
            if not stack:
                S.append(Step(paren_scene(s, i, stack, char_state="swap"), f"'{ch}' has nothing to match - **unbalanced**.", 4))
                return S
            top = stack[-1]
            if top != pairs[ch]:
                S.append(Step(paren_scene(s, i, stack, {len(stack) - 1: "swap"}, "swap"),
                              f"'{ch}' does not match the top '{top}' - **unbalanced**.", 4))
                return S
            S.append(Step(paren_scene(s, i, stack, {len(stack) - 1: "found"}, "found"), f"'{ch}' matches top '{top}' → **pop**.", 3))
            stack.pop()
    ok = not stack
    S.append(Step(paren_scene(s, len(s), stack, {k: "swap" for k in range(len(stack))}),
                  "Stack is empty at the end → **balanced** ✅" if ok else f"Unclosed openers left on the stack → **unbalanced** ❌", 5))
    return S


def paren_view():
    s = st.text_input("Brackets", "{[()()]}", key="par_s", max_chars=14)
    s = "".join(ch for ch in s if ch in "()[]{}") or "()"
    play(f"par_{s}", paren_steps(s), _render_scene, PAREN_CODE)


# ================================================================== queue
QUEUE_CODE = ["enqueue(x): data[rear] = x;  rear += 1", "dequeue():  x = data[front];  front += 1;  return x",
              "peek():     return data[front]"]


def queue_scene(items, states=None, incoming=None, outgoing=None):
    states = states or {}
    sc = Scene(scale=44)
    off = 1 if outgoing is not None else 0
    if outgoing is not None:
        sc.boxes.append(Box(-1.4, 0, 0, 0.9, 0.9, 0.9, "dim", str(outgoing)))
    for k, v in enumerate(items):
        sc.boxes.append(Box(k * 1.05, 0, 0, 0.9, 0.9, 0.9, states.get(k, "default"), str(v)))
    if items:
        sc.texts.append(Text(0.45, 0.45, 0.9, "front", pill=C_I, dy=-30))
        sc.texts.append(Text((len(items) - 1) * 1.05 + 0.45, 0.45, 0.9, "rear", pill=C_J, dy=-30 - (26 if len(items) == 1 else 0)))
    if incoming is not None:
        sc.boxes.append(Box(len(items) * 1.05 + 0.8, 0, 0.6, 0.9, 0.9, 0.9, "new", str(incoming)))
    sc.floor = (-0.3 - 1.5 * off, -0.3, max(len(items), 1) * 1.05 + (2.0 if incoming is not None else 0.2), 1.2)
    if not items and incoming is None:
        sc.texts.append(Text(0.5, 0.5, 0.2, "empty", color="#94a3b8"))
    return sc


def queue_steps(ops):
    items = []
    S = [Step(queue_scene(items), "A **queue** is First-In-First-Out (FIFO), like a line at a ticket counter: join at the "
                                  "**rear**, leave from the **front**. All operations are O(1).", None)]
    for op, v in ops:
        if op in ("enqueue", "push", "insert", "add"):
            S.append(Step(queue_scene(items, incoming=v), f"**enqueue({v})**: {v} joins at the rear...", 0))
            items.append(v)
            S.append(Step(queue_scene(items, {len(items) - 1: "new"}), f"...now in line. Size = {len(items)}.", 0, {"size": len(items)}))
        elif op in ("dequeue", "pop"):
            if not items:
                S.append(Step(queue_scene(items), "**dequeue()** on an empty queue → *underflow*!", None))
                continue
            S.append(Step(queue_scene(items, {0: "swap"}), f"**dequeue()**: serve the front element {items[0]}.", 1))
            v2 = items.pop(0)
            S.append(Step(queue_scene(items, outgoing=v2), f"Returned **{v2}**; everyone moves up. Size = {len(items)}.", 1,
                          {"size": len(items), "returned": v2}))
        else:
            if items:
                S.append(Step(queue_scene(items, {0: "compare"}), f"**peek()** → {items[0]} (not removed).", 2))
    S.append(Step(queue_scene(items), f"Final queue (front → rear): {items}.", None, {"size": len(items)}))
    return S


def queue_view():
    txt = st.text_input("Operations", "enqueue 5, enqueue 2, enqueue 8, dequeue, enqueue 6, peek, dequeue", key="q_ops",
                        help="Use enqueue X, dequeue and peek")
    legend({"new": "just enqueued", "swap": "being served", "compare": "peeked"})
    play(f"q_{txt}", queue_steps(parse_ops(txt)), _render_scene, QUEUE_CODE)


# ================================================================== linked list
LL_SEARCH = ["curr = head", "while curr is not None:", "    if curr.value == target: return curr", "    curr = curr.next", "return None"]
LL_INSERT = ["new = Node(value)", "if index == 0: new.next = head; head = new; return", "prev = head",
             "repeat index-1 times: prev = prev.next", "new.next = prev.next", "prev.next = new"]
LL_DELETE = ["if head.value == target: head = head.next; return", "prev = head", "while prev.next and prev.next.value != target:",
             "    prev = prev.next", "prev.next = prev.next.next   # bypass the node"]

GAP = 1.9


def ll_scene(vals, states=None, ptrs=None, floating=None, extra_arrows=None, skip_arrow_from=None):
    """floating: (value, x_pos) of a new node drawn in front of the list."""
    states = states or {}
    ptrs = ptrs or {}
    sc = Scene(scale=40)
    for i, v in enumerate(vals):
        sc.boxes.append(Box(i * GAP, 0, 0, 1.0, 1.0, 0.7, states.get(i, "default"), str(v)))
        if i != skip_arrow_from:
            if i < len(vals) - 1:
                sc.arrows.append(Arrow((i * GAP + 1.0, 0.5, 0.35), ((i + 1) * GAP, 0.5, 0.35)))
            else:
                sc.arrows.append(Arrow((i * GAP + 1.0, 0.5, 0.35), (i * GAP + 1.7, 0.5, 0.35), "#94a3b8", dashed=True))
                sc.texts.append(Text(i * GAP + 2.1, 0.5, 0.35, "null", color="#94a3b8", dy=5))
    if vals:
        sc.texts.append(Text(0.5, 0.5, 0.7, "head", pill="#0f172a", dy=-12))
    for i, names in ptrs.items():
        for k, (n, col) in enumerate(names):
            sc.texts.append(Text(i * GAP + 0.5, 0.5, 0.7, n, pill=col, dy=-36 - 24 * k))
    if floating is not None:
        v, xpos = floating
        sc.boxes.append(Box(xpos, 2.2, 0, 1.0, 1.0, 0.7, "new", str(v)))
    for a in extra_arrows or []:
        sc.arrows.append(a)
    sc.floor = (-0.4, -0.4, max(len(vals), 1) * GAP + 1.4, 3.6 if floating is not None else 1.4)
    return sc


def ll_search_steps(vals, target):
    S = [Step(ll_scene(vals), "A **linked list** stores each value in a node that points to the next node. Nodes can "
                              "live anywhere in memory, so we can only reach a node by **following pointers** from the head.", 0)]
    for i, v in enumerate(vals):
        vis = {k: "visited" for k in range(i)}
        S.append(Step(ll_scene(vals, vis | {i: "compare"}, {i: [("curr", C_I)]}), f"curr → node {i} (value {v}). Is it {target}?", 2,
                      {"hops": i}))
        if v == target:
            S.append(Step(ll_scene(vals, vis | {i: "found"}, {i: [("curr", "#22c55e")]}), f"**Found {target}** after {i} hops. "
                                                                                       "Search is O(n): no random access!", 2))
            return S
    S.append(Step(ll_scene(vals, {k: "visited" for k in range(len(vals))}), f"curr became null - **{target} not found**.", 4))
    return S


def ll_insert_steps(vals, index, value):
    vals = list(vals)
    index = max(0, min(index, len(vals)))
    S = [Step(ll_scene(vals), f"Insert **{value}** at position {index}. No shifting needed - we only re-wire pointers.", 0)]
    if index == 0:
        S.append(Step(ll_scene(vals, floating=(value, -GAP * 0.2), extra_arrows=[Arrow((-GAP * 0.2 + 0.5, 2.2, 0.35), (0.5, 1.0, 0.35), C_K)]),
                      f"Create the node and point **new.next → head**.", 1))
        vals.insert(0, value)
        S.append(Step(ll_scene(vals, {0: "new"}), "Move **head** to the new node. Inserting at the head is **O(1)**!", 1))
        return S
    for i in range(index):
        S.append(Step(ll_scene(vals, {k: "visited" for k in range(i)} | {i: "compare"}, {i: [("prev", C_I)]}),
                      f"Walk to the node before position {index}: prev → node {i}.", 3, {"hops": i}))
    p = index - 1
    nx = (p + 1) * GAP if index < len(vals) else None
    fx = p * GAP + GAP / 2
    arrows = [Arrow((fx + 0.5, 2.2, 0.35), (nx + 0.5, 1.0, 0.35), C_K)] if nx is not None else []
    S.append(Step(ll_scene(vals, {p: "compare"}, {p: [("prev", C_I)]}, floating=(value, fx), extra_arrows=arrows),
                  f"Create node {value} and set **new.next = prev.next**" + (f" (node {vals[index]})." if nx is not None else " (null)."), 4))
    arrows2 = arrows + [Arrow((p * GAP + 0.5, 1.0, 0.35), (fx + 0.5, 2.2, 0.35), C_K)]
    S.append(Step(ll_scene(vals, {p: "compare"}, {p: [("prev", C_I)]}, floating=(value, fx), extra_arrows=arrows2, skip_arrow_from=p),
                  f"Set **prev.next = new**. The old link is replaced.", 5))
    vals.insert(index, value)
    S.append(Step(ll_scene(vals, {index: "new"}), f"Done: the list is now {vals}. Finding the spot was O(n); the re-wiring was O(1).", 5))
    return S


def ll_delete_steps(vals, target):
    vals = list(vals)
    S = [Step(ll_scene(vals), f"Delete the node with value **{target}**.", 0)]
    if not vals:
        return S
    if vals[0] == target:
        S.append(Step(ll_scene(vals, {0: "swap"}), f"The head holds {target}. Just move **head = head.next**.", 0))
        vals.pop(0)
        S.append(Step(ll_scene(vals), "Deleted in O(1).", 0))
        return S
    p = 0
    while p + 1 < len(vals) and vals[p + 1] != target:
        S.append(Step(ll_scene(vals, {p: "compare", p + 1: "visited"}, {p: [("prev", C_I)]}),
                      f"prev.next holds {vals[p + 1]} ≠ {target}, move on.", 3))
        p += 1
    if p + 1 >= len(vals):
        S.append(Step(ll_scene(vals, {k: "visited" for k in range(len(vals))}), f"{target} is not in the list.", 2))
        return S
    S.append(Step(ll_scene(vals, {p: "compare", p + 1: "swap"}, {p: [("prev", C_I)]}), f"Found {target} after prev (node {p}).", 2))
    bypass = Arrow((p * GAP + 0.5, 1.0, 0.0), ((p + 2) * GAP + 0.5, 1.0, 0.0), C_K) if p + 2 < len(vals) else None
    S.append(Step(ll_scene(vals, {p: "compare", p + 1: "dim"}, {p: [("prev", C_I)]}, extra_arrows=[bypass] if bypass else [],
                           skip_arrow_from=p),
                  "Set **prev.next = prev.next.next** to bypass the node; it is now unreachable (garbage).", 4))
    vals.pop(p + 1)
    S.append(Step(ll_scene(vals), f"Deleted. The list is now {vals}.", 4))
    return S


def linked_list_view():
    vals = array_input("ll", [3, 8, 1, 6, 4], label="List values", max_len=7)
    op = st.radio("Operation", ["Search", "Insert", "Delete"], horizontal=True, key="ll_op")
    c1, c2 = st.columns(2)
    if op == "Search":
        t = c1.number_input("Target", value=6, step=1, key="ll_t")
        play(f"lls_{vals}_{t}", ll_search_steps(vals, int(t)), _render_scene, LL_SEARCH)
    elif op == "Insert":
        idx = c1.number_input("Position", 0, len(vals), 2, key="ll_i")
        v = c2.number_input("Value", 1, 99, 7, key="ll_v")
        play(f"lli_{vals}_{idx}_{v}", ll_insert_steps(vals, int(idx), int(v)), _render_scene, LL_INSERT)
    else:
        t = c1.number_input("Value to delete", value=1, step=1, key="ll_d")
        play(f"lld_{vals}_{t}", ll_delete_steps(vals, int(t)), _render_scene, LL_DELETE)


# ================================================================== hash table
HASH_CODE = ["insert(key):", "    b = hash(key) % m", "    bucket[b].append(key)   # chaining", "search(key):",
             "    b = hash(key) % m", "    scan bucket[b] for key"]


def h(key, m):
    if isinstance(key, int) or str(key).lstrip("-").isdigit():
        return int(key) % m, f"{key} mod {m}"
    s = sum(ord(c) for c in str(key))
    return s % m, f"(sum of char codes {s}) mod {m}"


def hash_scene(buckets, hl_bucket=None, states=None, incoming=None):
    states = states or {}
    sc = Scene(scale=38)
    for b, items in enumerate(buckets):
        sc.boxes.append(Box(b * 1.3, 0, 0, 1.0, 1.0, 0.18, "compare" if b == hl_bucket else "dim", ""))
        sc.texts.append(Text(b * 1.3 + 0.5, 1.0, 0, str(b), size=12, color="#64748b", dy=18))
        for k, key in enumerate(items):
            sc.boxes.append(Box(b * 1.3 + 0.1, 0.1, 0.2 + k * 0.6, 0.8, 0.8, 0.52, states.get((b, k), "default"), str(key),
                                label_on="front"))
    if incoming is not None:
        key, b = incoming
        sc.boxes.append(Box(b * 1.3 + 0.1, 0.1, 0.4 + len(buckets[b]) * 0.6 + 1.3, 0.8, 0.8, 0.52, "new", str(key), label_on="front"))
    sc.floor = (-0.3, -0.3, len(buckets) * 1.3, 1.3)
    return sc


def hash_steps(keys, m, search=None):
    buckets = [[] for _ in range(m)]
    S = [Step(hash_scene(buckets), f"A **hash table** turns a key into a bucket number with a hash function, giving "
                                   f"O(1) average insert and lookup. We have **m = {m}** buckets; collisions are handled "
                                   "by **chaining** (stacking keys in the same bucket).", None)]
    for key in keys:
        b, expl = h(key, m)
        coll = bool(buckets[b])
        S.append(Step(hash_scene(buckets, b, incoming=(key, b)), f"hash({key}) = {expl} = **{b}**.", 1, {"key": key, "bucket": b}))
        buckets[b].append(key)
        msg = f"Bucket {b} already holds {buckets[b][:-1]} → **collision!** Chain the key on top." if coll else f"Store {key} in bucket {b}."
        S.append(Step(hash_scene(buckets, b, {(b, len(buckets[b]) - 1): "swap" if coll else "new"}), msg, 2,
                      {"load factor": f"{sum(map(len, buckets))}/{m} = {sum(map(len, buckets)) / m:.2f}"}))
    if search is not None:
        b, expl = h(search, m)
        S.append(Step(hash_scene(buckets, b), f"**Search {search}**: hash({search}) = {expl} = {b}. Only bucket {b} needs checking.", 4))
        for k, key in enumerate(buckets[b]):
            ok = str(key) == str(search)
            S.append(Step(hash_scene(buckets, b, {(b, k): "found" if ok else "compare"}),
                          f"Compare with {key}: " + ("**found!**" if ok else "no."), 5))
            if ok:
                break
        else:
            S.append(Step(hash_scene(buckets, b), f"{search} is not in the table.", 5))
    S.append(Step(hash_scene(buckets), "Keeping the load factor low (resizing when it grows) keeps chains short "
                                       "and operations O(1) on average. The worst case (everything in one bucket) is O(n).", None))
    return S


def hash_view():
    c1, c2, c3 = st.columns([3, 1, 1])
    txt = c1.text_input("Keys to insert", "15, 22, 10, 31, 4, 18, 26", key="hash_keys")
    m = c2.number_input("Buckets m", 3, 11, 7, key="hash_m")
    srch = c3.text_input("Then search", "31", key="hash_s")
    keys = [k.strip() for k in txt.split(",") if k.strip()][:12]
    keys = [int(k) if k.lstrip("-").isdigit() else k for k in keys]
    s = int(srch) if srch.strip().lstrip("-").isdigit() else (srch.strip() or None)
    legend({"new": "inserted", "swap": "collision", "compare": "target bucket / comparing", "found": "found"})
    play(f"hash_{keys}_{m}_{s}", hash_steps(keys, int(m), s), _render_scene, HASH_CODE)


CHAPTER = Chapter("structures", "Data structures", "🧱", "How data is laid out in memory decides how fast you can use it.", [
    Lesson("Arrays", arrays_view, "Contiguous memory: instant access, costly inserts.",
           {"access": "O(1)", "search": "O(n)", "insert": "O(n)", "delete": "O(n)"}),
    Lesson("Stack", stack_view, "Last in, first out.", {"push": "O(1)", "pop": "O(1)", "peek": "O(1)", "space": "O(n)"}),
    Lesson("Stack in action: balanced brackets", paren_view, "A classic stack application.", {"time": "O(n)", "space": "O(n)"}),
    Lesson("Queue", queue_view, "First in, first out.", {"enqueue": "O(1)", "dequeue": "O(1)", "peek": "O(1)", "space": "O(n)"}),
    Lesson("Linked list", linked_list_view, "Nodes connected by pointers.",
           {"access": "O(n)", "search": "O(n)", "insert at head": "O(1)", "delete (given prev)": "O(1)"}),
    Lesson("Hash table", hash_view, "Hash a key straight to its bucket.",
           {"insert (avg)": "O(1)", "search (avg)": "O(1)", "worst": "O(n)", "space": "O(n)"}),
])
