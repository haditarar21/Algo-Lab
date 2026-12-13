"""Self-check quiz covering every chapter."""
from __future__ import annotations

import streamlit as st

QUESTIONS = [
    ("big-o", "Doubling the input size of an O(n²) algorithm makes it roughly...",
     ["2× slower", "4× slower", "log 2 slower", "no slower"], 1, "n² → (2n)² = 4n²."),
    ("big-o", "Which complexity grows the slowest?", ["O(n)", "O(n log n)", "O(log n)", "O(√n)"], 2,
     "Logarithms grow slower than any power of n."),
    ("big-o", "O(3n² + 5n + 100) simplifies to...", ["O(3n²)", "O(n²)", "O(n² + n)", "O(100)"], 1,
     "Drop constants and lower-order terms."),
    ("searching", "Binary search requires the data to be...", ["unique", "sorted", "numeric", "stored in a linked list"], 1,
     "It relies on discarding the half that cannot contain the target."),
    ("searching", "Worst-case checks for binary search on 1,024 items:", ["10", "11", "512", "1024"], 1,
     "⌈log₂(1025)⌉ = 11."),
    ("sorting", "Which sort has O(n log n) time in every case?", ["Quick sort", "Bubble sort", "Merge sort", "Insertion sort"], 2,
     "Merge sort always splits evenly; quick sort can degrade to O(n²)."),
    ("sorting", "Best algorithm for an almost-sorted array?", ["Selection sort", "Insertion sort", "Quick sort (last pivot)", "Merge sort"], 1,
     "Insertion sort does almost no shifts: close to O(n)."),
    ("sorting", "Selection sort's number of comparisons on n items is...", ["n", "n log n", "n(n-1)/2", "depends on the input"], 2,
     "It always scans the whole unsorted part."),
    ("structures", "A stack follows which order?", ["FIFO", "LIFO", "Sorted", "Random"], 1, "Last in, first out."),
    ("structures", "Inserting at the front of an array of n elements costs...", ["O(1)", "O(log n)", "O(n)", "O(n²)"], 2,
     "Every element must shift one place right."),
    ("structures", "Average lookup time in a hash table with a good hash function:", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 0,
     "The hash jumps straight to the bucket."),
    ("trees", "In-order traversal of a binary search tree outputs values...", ["in insertion order", "in sorted order",
                                                                              "level by level", "in reverse order"], 1,
     "Left subtree < root < right subtree."),
    ("trees", "Inserting 1, 2, 3, 4, 5 into an empty BST gives a tree of height...", ["2", "3", "4", "5"], 2,
     "It becomes a chain (a 'stick') - height n-1 = 4."),
    ("graphs", "Which algorithm finds the path with the fewest edges in an unweighted graph?", ["DFS", "BFS", "Binary search", "Merge sort"], 1,
     "BFS explores in rings of increasing distance."),
    ("graphs", "Dijkstra's algorithm fails with...", ["cycles", "negative edge weights", "more than 100 nodes", "undirected edges"], 1,
     "A settled distance could later be lowered by a negative edge."),
]


def quiz_view(chapter: str | None = None):
    qs = [q for q in QUESTIONS if chapter in (None, q[0])]
    st.markdown(f"**{len(qs)} questions.** Pick an answer for each, then check your score.")
    answers = {}
    for i, (ch, q, opts, _, _) in enumerate(qs):
        answers[i] = st.radio(f"**Q{i + 1}.** {q}", opts, index=None, key=f"quiz_{chapter}_{i}")
    if st.button("Check answers", type="primary", key=f"quiz_check_{chapter}"):
        score = 0
        for i, (ch, q, opts, correct, why) in enumerate(qs):
            if answers[i] == opts[correct]:
                score += 1
                st.success(f"Q{i + 1}: correct - {why}")
            else:
                st.error(f"Q{i + 1}: the answer is **{opts[correct]}** - {why}")
        st.metric("Score", f"{score} / {len(qs)}")
        if score == len(qs):
            st.balloons()
