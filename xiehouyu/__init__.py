"""歇后语工具包：内置题库查询与练习，不做自由文本语义判断。"""

from .core import (
    Question,
    QuizItem,
    find,
    make_questions,
    make_quiz,
    normalize,
    search,
)
from .data import ENTRIES, Xiehouyu, validate_entries
from .render import render_cards, render_demo, render_sheet

__version__ = "0.1.0"

__all__ = [
    "ENTRIES",
    "Question",
    "QuizItem",
    "Xiehouyu",
    "find",
    "make_questions",
    "make_quiz",
    "normalize",
    "render_cards",
    "render_demo",
    "render_sheet",
    "search",
    "validate_entries",
    "__version__",
]
