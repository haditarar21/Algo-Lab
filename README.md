# 🧊 Algo Lab (Python clone): Algorithms, Step by Step

A functional **Python/Streamlit clone of [Byte-sized Algorithms – Algo Lab](https://byte-sized-algorithms.vercel.app/#/big-o/1)**, an interactive simulation site that teaches data structures and algorithms. It uses short **step-by-step walkthroughs**, each with an **isometric diagram that moves as you go**.

> Term Project, Option 3: Simulation Website Clone
> **Muhammad Hadeed Ullah** · Roll No. **MSCS26019**

| Home | Bubble sort |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Bubble sort](docs/screenshots/bubble_sort.png) |
| **Hash table** | **Dijkstra** |
| ![Hash table](docs/screenshots/hash_table.png) | ![Dijkstra](docs/screenshots/dijkstra.png) |

---

## ✨ What is replicated

| Original's core mechanic | How this clone implements it |
|---|---|
| Short lessons grouped into chapters, addressable by URL (`#/big-o/1`) | **23 lessons in 6 chapters**. Every lesson has its own URL (`?lesson=big-o/1`). There is sidebar navigation and previous/next lesson buttons |
| Isometric diagrams that animate per step | A custom **isometric SVG engine** (`engine/iso.py`): 30° projection, three shaded faces per cube, painter's-algorithm depth sorting, pointer tags, arrows |
| Step-by-step walkthrough | A shared **step player**: ⏮ restart, ◀ previous, ▶ next, ⏯ autoplay with speed control, a scrubber slider, and a progress bar |
| Explanation that follows the animation | Every step has **narration**, a **highlighted line of pseudocode** and a **live variables panel** (`i`, `j`, `pivot`, `comparisons`, ...) |
| Interactivity | Type your own arrays, operations (`push 4, pop, ...`), keys, targets, graph start nodes, or press 🎲 Random |

### Lessons

| Chapter | Lessons |
|---|---|
| 📈 **Big-O notation** | Growth of functions (interactive chart + time table) · Counting operations (cubes light up for O(1), O(log n), O(n), O(n²)) · Algorithm race (runs real algorithms and counts comparisons) |
| 🧱 **Data structures** | Arrays (access / insert / delete with shifting) · Stack · Balanced brackets with a stack · Queue · Linked list (search / insert / delete with pointer rewiring) · Hash table (hashing, collisions, chaining, load factor) |
| 🔎 **Searching** | Linear search · Binary search · Linear vs binary (log-scale comparison) |
| 📶 **Sorting** | Bubble · Selection · Insertion (key lifts out of the row) · Merge · Quick (Lomuto) · Sorting showdown (all five on sorted / reversed / random input) |
| 🌳 **Trees** | Binary search tree (insert + search) · Traversals (in-, pre-, post-, level-order) |
| 🕸️ **Graphs** | Breadth-first search · Depth-first search · Dijkstra's shortest path |

There is also a **15-question quiz** with explanations and a **complexity cheat sheet** generated from the lesson metadata.

---

## 🚀 Setup

Requires **Python 3.10+**.

```bash
# 1. Download this repository (green "Code" button -> Download ZIP) or clone it, then open the folder
cd algo-lab
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open **http://localhost:8501**. A lesson can be opened directly, e.g. `http://localhost:8501/?lesson=sorting/5`.

Run the tests (they check that every algorithm ends in a correct state on 46 inputs):

```bash
pip install pytest
python -m pytest tests
```

---

## 🏗️ Architecture

```
algo-lab/
├── app.py                 # routing (?lesson=chapter/n), home, sidebar, quiz, cheat sheet
├── engine/
│   ├── iso.py             # isometric 3-D → 2-D SVG renderer (Box, Text, Arrow, Scene)
│   ├── graph2d.py         # 2.5-D node/edge renderer for trees and graphs
│   └── player.py          # Step dataclass + shared step-through/autoplay UI
├── lessons/
│   ├── common.py          # Lesson/Chapter models, input widgets, badges, legend
│   ├── bigo.py            # Big-O chapter
│   ├── structures.py      # arrays, stack, brackets, queue, linked list, hash table
│   ├── searching.py       # linear & binary search
│   ├── sorting.py         # 5 sorting algorithms + showdown
│   ├── trees_graphs.py    # BST, traversals, BFS, DFS, Dijkstra
│   └── quiz.py            # quiz questions
├── tests/test_algorithms.py
└── docs/ (PROJECT_REPORT.md, VIDEO_SCRIPT.md)
```

**Design idea: algorithms as step generators.** Every algorithm is a pure function that runs the real algorithm and records a `Step(scene, msg, line, vars)` after each meaningful operation. The UI does not know anything about sorting or graphs. It only replays steps through a renderer. That makes adding a lesson a single function, and it makes every lesson unit-testable.

```
input ──► bubble_steps(a) ──► [Step, Step, ...] ──► player.play() ──► iso.render(scene) ──► SVG
```

**Isometric projection:** a world point `(x, y, z)` maps to the screen as `sx = (x − y)·cos30°·s`, `sy = (x + y)·sin30°·s − z·s`. Boxes are drawn back to front by their centre depth, with top/left/right faces shaded at 125% / 85% / 68% of the base colour.

## 🛠️ Tech stack

Python · Streamlit · Plotly · pandas · hand-written SVG (no JavaScript)

## 🙏 Credits

The idea, structure and visual style are inspired by *Algo Lab – Byte-sized Algorithms* (byte-sized-algorithms.vercel.app). It was rebuilt from scratch in Python for educational purposes. No code or assets were copied.

## 📜 License

MIT, see [LICENSE](LICENSE).
