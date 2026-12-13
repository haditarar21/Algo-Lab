# Algo Lab (Python clone): Interactive Algorithm Simulations
**Term Project, Option 3: Simulation Website Clone**
**Student:** Muhammad Hadeed Ullah · **Roll No.:** MSCS26019
**Reference:** Byte-sized Algorithms – *Algo Lab* (byte-sized-algorithms.vercel.app)

## 1. Goal
Rebuild the core of an interactive algorithm-simulation website: its **lesson structure**, **step-by-step walkthrough mechanic**, **isometric visualizations** and the **real algorithm logic** behind them, as a working Python application.

## 2. Analysis of the original
Algo Lab presents short data-structures-and-algorithms lessons. Each one is a walkthrough with an isometric diagram that changes as the learner steps forward. Lessons are grouped into chapters and addressed by URL (for example `#/big-o/1`). The core mechanics to replicate were:
1. chapter/lesson navigation with deep links,
2. a forward/backward step mechanic synchronized with explanations,
3. isometric 3-D style diagrams of the data structure's state,
4. faithful algorithm logic, so the visuals are a real execution and not pre-drawn frames.

## 3. Design
**Algorithms are step generators.** Each lesson runs the real algorithm on the user's input and records a `Step(scene, message, code_line, variables)` after every meaningful operation: compare, swap, shift, push, relax, and so on. The user interface only replays steps. This separation:
* keeps algorithm code readable and close to textbook pseudocode,
* makes every visualization **verifiable by unit tests** (the final step must be the correct result),
* lets one generic **step player** (⏮ ◀ ▶ ⏯, scrubber, speed) serve all 23 lessons.

**Isometric engine.** `engine/iso.py` projects world coordinates with
`sx = (x − y)·cos30°·s`, `sy = (x + y)·sin30°·s − z·s`.
Each box has three visible faces shaded at 125% / 85% / 68% brightness. Boxes are depth-sorted by their footprint centre (painter's algorithm), with height as a tie-breaker so stacked items (stacks, hash-table chains) draw correctly. Pointer tags, arrows (linked lists) and floor grids are separate scene primitives. Bar height encodes value in sorting lessons. A "lift" offset raises the key in insertion sort. Colour encodes state: comparing, swapping, sorted, pivot, visited, found.

**Routing.** Lessons map to `?lesson=<chapter>/<n>` query parameters, mirroring the original's hash routes. Sidebar, home cards and next/previous buttons all use the same router.

## 4. Content implemented (23 lessons)
* **Big-O:** growth chart with a run-time table; operation counting on an isometric grid; an empirical race that counts comparisons of real implementations.
* **Data structures:** array access/insert/delete with shifting; stack; balanced brackets; queue; linked list search/insert/delete with pointer rewiring; hash table with chaining, collisions and load factor.
* **Searching:** linear; binary (lo/mid/hi, discarded half dimmed); log-scale comparison.
* **Sorting:** bubble (early exit), selection, insertion, merge (split and merge steps), quick (Lomuto partition); a showdown on random, sorted, reversed and nearly sorted input.
* **Trees:** BST insert and search; in-, pre-, post- and level-order traversal with visit numbering.
* **Graphs:** BFS (queue), DFS (recursion stack, backtracking), Dijkstra (distance labels, relaxations, final shortest path).
* Extras: a 15-question quiz with explanations, and a complexity cheat sheet generated from lesson metadata.

## 5. Testing
`tests/test_algorithms.py` (pytest) checks that:
* all five sorts end with `sorted(input)` on 46 inputs, including edge cases: length 1, duplicates, sorted and reversed;
* linear and binary search find present targets and report absent ones;
* array insert/delete, linked-list insert/delete and bracket matching give correct results;
* the in-order traversal of a BST is sorted, and Dijkstra returns cost 16 for A→H on the sample map (A→B→D→F→H, checked by hand);
* every scene renders to valid SVG.

An automated browser run opened all 23 lessons plus the quiz, cheat sheet and home page, stepped through each one, and raised **no exceptions**.

## 6. Differences from the original and future work
* Built with Python and Streamlit, so each interaction is a server round-trip; autoplay redraws a placeholder instead of using client-side animation.
* Trees and graphs use a 2.5-D disc style for readability instead of full isometric layout.
* Future additions: AVL/red-black trees, heaps, dynamic programming, and drag-to-edit graphs.
