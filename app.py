"""Algo Lab (Python clone) - data structures and algorithms, step by step.

Run with:  streamlit run app.py
Lessons are addressable by URL, e.g.  ?lesson=sorting/4  (like the original's #/sorting/4).
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from lessons import CHAPTERS, all_lessons
from lessons.common import complexity_badges
from lessons.quiz import quiz_view

st.set_page_config(page_title="Algo Lab - algorithms step by step", page_icon="🧊", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1.4rem;max-width:1250px}
.hero{background:radial-gradient(circle at 20% 20%,#818cf8,#4f46e5 45%,#312e81);color:#fff;border-radius:18px;padding:30px 34px;margin-bottom:18px}
.hero h1{color:#fff;font-size:2.4rem;margin:0}.hero p{opacity:.9;font-size:1.08rem;margin:.4rem 0 0}
.chcard{border:1px solid #e2e8f0;border-radius:14px;padding:16px 18px;height:100%;background:#fff}
.chcard h3{margin:0 0 4px;font-size:1.15rem}.chcard p{color:#64748b;font-size:.92rem;margin:0 0 8px}
.crumb{color:#6366f1;font-weight:600;font-size:.85rem;letter-spacing:.04em;text-transform:uppercase}
section[data-testid="stSidebar"] button{justify-content:flex-start;text-align:left}
</style>""", unsafe_allow_html=True)

LESSONS = all_lessons()
SLUGS = [f"{ch.slug}/{i}" for ch, i, _ in LESSONS]


def go_to(slug: str | None):
    if slug:
        st.query_params["lesson"] = slug
    else:
        st.query_params.clear()
    st.rerun()


current = st.query_params.get("lesson")

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    if st.button("🧊 **Algo Lab**", width="stretch", type="tertiary"):
        go_to(None)
    st.caption(f"{len(LESSONS)} interactive lessons · step by step")
    for ch in CHAPTERS:
        open_ = current is not None and current.startswith(ch.slug + "/")
        with st.expander(f"{ch.icon} {ch.title}", expanded=open_):
            for i, ls in enumerate(ch.lessons, 1):
                slug = f"{ch.slug}/{i}"
                label = f"{'▸ ' if slug == current else ''}{i}. {ls.title}"
                if st.button(label, key=f"nav_{slug}", width="stretch", type="secondary" if slug != current else "primary"):
                    go_to(slug)
    st.divider()
    if st.button("📝 Quiz", width="stretch"):
        go_to("quiz")
    if st.button("📋 Complexity cheat sheet", width="stretch"):
        go_to("cheatsheet")


# ------------------------------------------------------------------ pages
def home():
    st.markdown(f"<div class='hero'><h1>🧊 Algo Lab</h1><p>Data structures and algorithms, <b>step by step</b>. "
                f"{len(LESSONS)} short interactive lessons. Each one is a walkthrough with an isometric diagram that "
                "moves as you go. Change the input, press ▶, and watch the algorithm think.</p></div>", unsafe_allow_html=True)
    if st.button("▶ Start with lesson 1: Growth of functions", type="primary"):
        go_to(SLUGS[0])
    cols = st.columns(3)
    for k, ch in enumerate(CHAPTERS):
        with cols[k % 3]:
            items = "".join(f"<li>{ls.title}</li>" for ls in ch.lessons)
            st.markdown(f"<div class='chcard'><h3>{ch.icon} {ch.title}</h3><p>{ch.intro}</p>"
                        f"<ol style='margin:0 0 0 -8px;font-size:.92rem'>{items}</ol></div>", unsafe_allow_html=True)
            if st.button(f"Open {ch.title} →", key=f"home_{ch.slug}", width="stretch"):
                go_to(f"{ch.slug}/1")
            st.write("")
    st.markdown("#### How it works")
    c = st.columns(3)
    c[0].markdown("**1. Pick a lesson**  \nEvery chapter goes from the idea to a working algorithm.")
    c[1].markdown("**2. Step through**  \nUse ◀ ▶ or ⏯ autoplay. The diagram, the narration and the highlighted "
                  "line of code all move together.")
    c[2].markdown("**3. Experiment**  \nType your own array, graph start node or operations and see what changes.")


def lesson_page(slug: str):
    idx = SLUGS.index(slug)
    ch, num, ls = LESSONS[idx]
    st.markdown(f"<div class='crumb'>{ch.icon} {ch.title} · lesson {num} of {len(ch.lessons)}</div>", unsafe_allow_html=True)
    st.title(ls.title)
    if ls.blurb:
        st.markdown(f"<p style='color:#475569;font-size:1.05rem;margin-top:-10px'>{ls.blurb}</p>", unsafe_allow_html=True)
    complexity_badges(ls.complexity)
    st.write("")
    ls.view()
    st.divider()
    c1, _, c3 = st.columns([1, 2, 1])
    if idx > 0:
        pch, pn, pls = LESSONS[idx - 1]
        if c1.button(f"← {pls.title}", width="stretch"):
            go_to(SLUGS[idx - 1])
    if idx < len(LESSONS) - 1:
        nch, nn, nls = LESSONS[idx + 1]
        if c3.button(f"{nls.title} →", width="stretch", type="primary"):
            go_to(SLUGS[idx + 1])
    else:
        if c3.button("Take the quiz →", width="stretch", type="primary"):
            go_to("quiz")


def cheatsheet():
    st.title("📋 Complexity cheat sheet")
    rows = []
    for ch, _, ls in LESSONS:
        if ls.complexity:
            rows.append({"chapter": ch.title, "topic": ls.title, **ls.complexity})
    df = pd.DataFrame(rows).fillna("")
    for ch in df.chapter.unique():
        st.subheader(ch)
        sub = df[df.chapter == ch].drop(columns="chapter")
        sub = sub.loc[:, (sub != "").any()]
        st.dataframe(sub, hide_index=True, width="stretch")


if current == "quiz":
    st.title("📝 Quiz")
    quiz_view()
elif current == "cheatsheet":
    cheatsheet()
elif current in SLUGS:
    lesson_page(current)
else:
    home()
