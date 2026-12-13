"""Step player: the shared UI that walks through a list of algorithm steps,
exactly like the original's 'next / previous' lesson walkthrough, plus autoplay."""
from __future__ import annotations

import html
import time
from dataclasses import dataclass, field
from typing import Callable

import streamlit as st


@dataclass
class Step:
    scene: object                 # anything the lesson's renderer understands
    msg: str                      # narration for this step (markdown allowed)
    line: int | None = None       # highlighted pseudocode line (0-based)
    vars: dict = field(default_factory=dict)  # variables panel


def code_block(lines: list[str], active: int | None) -> str:
    rows = []
    for i, ln in enumerate(lines):
        on = i == active
        style = ("background:rgba(99,102,241,.16);border-left:3px solid #6366f1;font-weight:600"
                 if on else "border-left:3px solid transparent")
        rows.append(f'<div style="padding:1px 10px;{style}"><span style="color:#94a3b8;display:inline-block;'
                    f'width:22px">{i + 1}</span>{html.escape(ln).replace(" ", "&nbsp;")}</div>')
    return ('<div style="font-family:JetBrains Mono,Consolas,monospace;font-size:13px;background:#f8fafc;'
            'border:1px solid #e2e8f0;border-radius:10px;padding:8px 0;line-height:1.65">' + "".join(rows) + "</div>")


def vars_block(v: dict) -> str:
    if not v:
        return ""
    chips = "".join(
        f'<span style="display:inline-block;margin:3px 6px 3px 0;padding:3px 10px;border-radius:999px;'
        f'background:#eef2ff;color:#3730a3;font-family:Consolas,monospace;font-size:13px">'
        f'{html.escape(str(k))} = <b>{html.escape(str(val))}</b></span>' for k, val in v.items())
    return f"<div style='margin-top:6px'>{chips}</div>"


def play(key: str, steps: list[Step], render: Callable[[object], str], code: list[str] | None = None):
    """Render the step-through UI for a lesson. `key` must be unique per lesson+input."""
    if not steps:
        st.warning("Nothing to show.")
        return
    sk = f"step_{key}"
    if sk not in st.session_state or st.session_state[sk] >= len(steps):
        st.session_state[sk] = 0
    n = len(steps)

    c = st.columns([1, 1, 1, 1, 3, 2])
    if c[0].button("⏮", key=f"{key}_first", help="Restart", width="stretch"):
        st.session_state[sk] = 0
    if c[1].button("◀", key=f"{key}_prev", help="Previous step", width="stretch"):
        st.session_state[sk] = max(0, st.session_state[sk] - 1)
    if c[2].button("▶", key=f"{key}_next", help="Next step", width="stretch", type="primary"):
        st.session_state[sk] = min(n - 1, st.session_state[sk] + 1)
    playing = c[3].button("⏯", key=f"{key}_play", help="Autoplay to the end", width="stretch")
    speed = c[5].select_slider("Speed", ["slow", "normal", "fast"], value="normal", key=f"{key}_speed",
                               label_visibility="collapsed")
    if n > 1:
        st.session_state[sk] = c[4].slider("step", 1, n, st.session_state[sk] + 1, key=f"{key}_slider_{st.session_state[sk]}",
                                           label_visibility="collapsed") - 1

    holder = st.empty()

    def draw(i: int):
        s = steps[i]
        with holder.container():
            left, right = st.columns([3, 2]) if code else (st.container(), None)
            with left:
                st.markdown(render(s.scene), unsafe_allow_html=True)
            target = right if right is not None else left
            with target:
                st.markdown(f"<div style='font-size:12px;color:#64748b;font-weight:600;letter-spacing:.05em'>"
                            f"STEP {i + 1} / {n}</div>", unsafe_allow_html=True)
                st.progress((i + 1) / n)
                st.markdown(s.msg)
                st.markdown(vars_block(s.vars), unsafe_allow_html=True)
                if code:
                    st.markdown(code_block(code, s.line), unsafe_allow_html=True)

    if playing:
        delay = {"slow": 1.3, "normal": 0.7, "fast": 0.3}[speed]
        start = st.session_state[sk] if st.session_state[sk] < n - 1 else 0
        for i in range(start, n):
            draw(i)
            st.session_state[sk] = i
            time.sleep(delay)
    else:
        draw(st.session_state[sk])
