"""Lesson registry: all chapters in the order they appear in the app."""
from . import bigo, searching, sorting, structures, trees_graphs

CHAPTERS = [bigo.CHAPTER, structures.CHAPTER, searching.CHAPTER, sorting.CHAPTER, trees_graphs.TREES, trees_graphs.GRAPHS_CH]


def all_lessons():
    """Flat list of (chapter, lesson_number_1_based, lesson)."""
    out = []
    for ch in CHAPTERS:
        for i, ls in enumerate(ch.lessons, 1):
            out.append((ch, i, ls))
    return out
