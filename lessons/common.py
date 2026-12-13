"""Shared helpers for lessons."""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable

import streamlit as st

from engine import iso
from engine.player import Step

# pointer colours
C_I = "#6366f1"
C_J = "#f59e0b"
C_K = "#ec4899"
C_P = "#8b5cf6"
C_OK = "#10b981"


@dataclass
class Lesson:
    title: str
    view: Callable[[], None]
    blurb: str = ""
    complexity: dict = field(default_factory=dict)


@dataclass
class Chapter:
    slug: str
    title: str
    icon: str
    intro: str
    lessons: list[Lesson]


def arr(values, states=None, pointers=None, lift=None, heights=True, labels=None):
    """Package an array state for the default array renderer."""
    return {"values": list(values), "states": dict(states or {}), "pointers": dict(pointers or {}),
            "lift": dict(lift or {}), "heights": heights, "labels": labels}


def render_array(sc: dict) -> str:
    return iso.render(iso.array_scene(**sc))


def step(values, msg, line=None, states=None, pointers=None, lift=None, vars=None, heights=True, labels=None):
    return Step(arr(values, states, pointers, lift, heights, labels), msg, line, vars or {})


def parse_ints(text: str, lo=1, hi=99, max_len=14) -> list[int]:
    vals = []
    for tok in text.replace(";", ",").replace(" ", ",").split(","):
        tok = tok.strip()
        if tok.lstrip("-").isdigit():
            vals.append(max(lo, min(hi, int(tok))))
    return vals[:max_len]


def array_input(key: str, default: list[int], label="Array (comma separated)", sort=False, max_len=12) -> list[int]:
    c1, c2 = st.columns([4, 1])
    if c2.button("🎲 Random", key=f"{key}_rnd", width="stretch"):
        n = random.randint(6, min(10, max_len))
        st.session_state[f"{key}_txt"] = ", ".join(map(str, random.sample(range(1, 60), n)))
    txt = c1.text_input(label, value=", ".join(map(str, default)), key=f"{key}_txt")
    vals = parse_ints(txt, max_len=max_len) or default
    return sorted(vals) if sort else vals


def complexity_badges(cx: dict):
    if not cx:
        return
    cols = st.columns(len(cx))
    for c, (k, v) in zip(cols, cx.items()):
        c.markdown(f"<div style='background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 12px'>"
                   f"<div style='font-size:11px;color:#64748b;font-weight:600;text-transform:uppercase'>{k}</div>"
                   f"<div style='font-size:18px;font-weight:700;color:#4338ca;font-family:Consolas,monospace'>{v}</div></div>",
                   unsafe_allow_html=True)


def legend(items: dict[str, str]):
    chips = "".join(f"<span style='display:inline-flex;align-items:center;margin-right:14px;font-size:13px;color:#475569'>"
                    f"<span style='width:12px;height:12px;border-radius:3px;background:{iso.color_of(s)};margin-right:5px'></span>"
                    f"{label}</span>" for s, label in items.items())
    st.markdown(f"<div style='margin:4px 0 8px'>{chips}</div>", unsafe_allow_html=True)
