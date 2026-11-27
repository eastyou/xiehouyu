"""HTML 输出：练习纸、卡片、讲解页。全部使用字符串拼接与 html.escape。"""

import html
from typing import Dict, List, Sequence, Tuple

from .core import Question, answer_pairs, shuffled_backs
from .data import ENTRIES, Xiehouyu

_BASE_CSS = """
@page { size: A4; margin: 18mm; }
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 24px 16px 48px;
  background: #f3efe6;
  color: #23201b;
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
    "Noto Sans CJK SC", sans-serif;
  line-height: 1.7;
}
.page {
  max-width: 820px;
  margin: 0 auto;
  padding: 34px 38px 46px;
  background: #fffdf8;
  border: 1px solid #e2d8c6;
}
h1 { margin: 0 0 4px; font-size: 24px; letter-spacing: 2px; color: #7a3b18; }
h2 {
  margin: 28px 0 10px;
  padding-bottom: 6px;
  font-size: 18px;
  color: #7a3b18;
  border-bottom: 2px solid #e8dcc8;
}
.subtitle { margin: 0 0 8px; color: #7a6a55; font-size: 13px; }
.meta { color: #8a7a64; font-size: 12px; }
.questions { margin: 14px 0 0; padding: 0; list-style: none; }
.questions > li {
  margin: 0 0 18px;
  padding: 12px 14px;
  border: 1px solid #ece1cd;
  background: #fffcf5;
  page-break-inside: avoid;
}
.num { font-weight: 700; color: #b0572b; margin-right: 8px; }
.q-text { font-size: 16px; }
.choices { margin: 8px 0 0; padding: 0 0 0 26px; list-style: none; }
.choices li { margin: 2px 0; }
.choices .tag { font-weight: 700; color: #8a6a3a; margin-right: 6px; }
.match { display: flex; gap: 24px; margin-top: 10px; }
.match .col { flex: 1; }
.match ol { margin: 0; padding-left: 24px; }
.match li { margin: 4px 0; }
.blank { display: inline-block; min-width: 130px; border-bottom: 1px solid #b9a888; }
.answers { page-break-before: always; }
.answers ol { margin: 10px 0 0; padding-left: 24px; }
.answers li { margin: 6px 0; }
.cards { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.card {
  border: 1px solid #dccfb6;
  background: #fffdf8;
  page-break-inside: avoid;
}
.card .face { padding: 12px 14px; }
.card .front { background: #fdf1e3; border-bottom: 1px dashed #cdbb9a; }
.card .label { display: block; font-size: 11px; letter-spacing: 1px; color: #a08a6c; }
.front-text { margin: 6px 0 2px; font-size: 19px; font-weight: 700; color: #7a3b18; }
.back-text { margin: 6px 0; font-size: 16px; font-weight: 700; color: #2f5d50; }
.meaning, .example { margin: 4px 0; font-size: 13px; color: #5c5348; }
.diagram { width: 100%; height: auto; margin: 6px 0 4px; }
.note { margin: 6px 0; padding: 10px 12px; background: #f7f1e4; border-left: 4px solid #c98c4f; font-size: 14px; }
.demo-card { border: 1px solid #e3d6bf; padding: 12px 14px; margin: 10px 0; background: #fffcf5; }
.demo-card h3 { margin: 0 0 6px; font-size: 16px; color: #2f5d50; }
footer { margin-top: 30px; color: #a1917a; font-size: 12px; text-align: center; }
@media print {
  body { background: #fff; padding: 0; }
  .page { border: none; max-width: none; padding: 0; }
  .card { break-inside: avoid; }
}
"""

_CATEGORIES: List[Tuple[str, List[str]]] = [
    ("历史故事", ["孔夫子搬家", "刘备借荆州", "司马昭之心"]),
    ("神话传说", ["八仙过海", "狗咬吕洞宾", "姜太公钓鱼"]),
    ("生活常识", ["芝麻开花", "小葱拌豆腐", "竹篮打水"]),
    ("动物形象", ["老鼠过街", "热锅上的蚂蚁", "猫哭老鼠"]),
]


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _page(title: str, body: str) -> str:
    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>%s</title>\n"
        "<style>%s</style>\n"
        "</head>\n"
        "<body>\n"
        '<main class="page">\n'
        "%s\n"
        "<footer>歇后语 · 小学语文 · 内置题库练习</footer>\n"
        "</main>\n"
        "</body>\n"
        "</html>\n" % (_esc(title), _BASE_CSS, body)
    )


def _render_question(question: Question, number: int) -> str:
    parts: List[str] = ['<li>', '<span class="num">%d.</span>' % number]
    if question.kind == "fill":
        parts.append('<span class="q-text">补全后语：%s</span>' % _esc(question.prompt))
    elif question.kind == "meaning":
        parts.append(
            '<div class="q-text">选择释义：%s</div>' % _esc(question.prompt)
        )
        parts.append('<ul class="choices">')
        for index, choice in enumerate(question.choices):
            parts.append(
                "<li><span class=\"tag\">%s.</span>%s</li>"
                % (chr(ord("A") + index), _esc(choice))
            )
        parts.append("</ul>")
    else:
        parts.append('<div class="q-text">%s</div>' % _esc(question.prompt))
        backs = shuffled_backs(question)
        parts.append('<div class="match">')
        parts.append('<div class="col left"><ol>')
        for front, _back in question.pairs:
            parts.append("<li>%s</li>" % _esc(front))
        parts.append("</ol></div>")
        parts.append('<div class="col right"><ol type="A">')
        for back in backs:
            parts.append("<li>%s</li>" % _esc(back))
        parts.append("</ol></div>")
        parts.append("</div>")
    parts.append("</li>")
    return "".join(parts)


def _render_answer(question: Question, number: int) -> str:
    if question.kind == "match":
        backs = shuffled_backs(question)
        mapping = "，".join(
            "第%d行—%s" % (index + 1, letter)
            for index, (_, letter) in enumerate(answer_pairs(question))
        )
        right = "，".join(
            "%s. %s" % (chr(ord("A") + index), back)
            for index, back in enumerate(backs)
        )
        detail = "%s；右栏：%s" % (mapping, right)
        return "<li>%d. %s</li>" % (number, _esc(detail))
    return "<li>%d. %s</li>" % (number, _esc(question.answer))


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸；answers 为真时追加参考答案页。"""

    if not isinstance(questions, (list, tuple)) or not questions:
        raise ValueError("练习纸至少需要 1 道题目")
    if not isinstance(answers, bool):
        raise TypeError("answers 必须是布尔值")
    body_parts: List[str] = [
        "<h1>歇后语练习</h1>",
        '<p class="subtitle">读前语，想后语；连一连，选一选。</p>',
        '<p class="meta">共 %d 题　姓名：__________　日期：__________</p>'
        % len(questions),
        '<ol class="questions">',
    ]
    for index, question in enumerate(questions, 1):
        body_parts.append(_render_question(question, index))
    body_parts.append("</ol>")
    if answers:
        body_parts.append('<section class="answers">')
        body_parts.append("<h2>参考答案</h2>")
        body_parts.append("<ol>")
        for index, question in enumerate(questions, 1):
            body_parts.append(_render_answer(question, index))
        body_parts.append("</ol>")
        body_parts.append("</section>")
    return _page("歇后语练习", "\n".join(body_parts))


def render_cards() -> str:
    """生成可打印卡片页：正面前语，背面后语、释义与例句。"""

    cards: List[str] = []
    for item in ENTRIES:
        cards.append(
            '<article class="card">'
            '<div class="face front"><span class="label">正面</span>'
            '<p class="front-text">%s</p></div>'
            '<div class="face back"><span class="label">背面</span>'
            '<p class="back-text">%s</p>'
            '<p class="meaning">释义：%s</p>'
            '<p class="example">例句：%s</p></div>'
            "</article>"
            % (
                _esc(item.front),
                _esc(item.back),
                _esc(item.meaning),
                _esc(item.example),
            )
        )
    body = "\n".join(
        [
            "<h1>歇后语卡片</h1>",
            '<p class="subtitle">沿虚线对折，正面看前语，背面看答案。</p>',
            '<p class="meta">共 %d 张</p>' % len(ENTRIES),
            '<section class="cards">',
            "\n".join(cards),
            "</section>",
        ]
    )
    return _page("歇后语卡片", body)


def _structure_svg() -> str:
    boxes: List[Tuple[int, str, str]] = [
        (20, "前语", "泥菩萨过江"),
        (240, "后语", "自身难保"),
        (460, "释义", "比喻自顾不暇"),
    ]
    parts: List[str] = [
        '<svg class="diagram" viewBox="0 0 640 220" '
        'xmlns="http://www.w3.org/2000/svg" role="img" '
        'aria-label="歇后语结构示意图：前语、后语、释义">',
        '<rect x="0" y="0" width="640" height="220" fill="#fffcf5"/>',
    ]
    for x, label, sample in boxes:
        parts.append(
            '<rect x="%d" y="60" width="160" height="86" rx="12" '
            'fill="#fdf1e3" stroke="#c98c4f" stroke-width="2"/>' % x
        )
        parts.append(
            '<text x="%d" y="92" text-anchor="middle" font-size="18" '
            'fill="#7a3b18">%s</text>' % (x + 80, _esc(label))
        )
        parts.append(
            '<text x="%d" y="122" text-anchor="middle" font-size="14" '
            'fill="#5c5348">%s</text>' % (x + 80, _esc(sample))
        )
    for start in (180, 400):
        parts.append(
            '<line x1="%d" y1="103" x2="%d" y2="103" stroke="#b0572b" '
            'stroke-width="2"/>' % (start, start + 48)
        )
        parts.append(
            '<polygon points="%d,97 %d,103 %d,109" fill="#b0572b"/>'
            % (start + 48, start + 58, start + 48)
        )
    parts.append(
        '<text x="320" y="188" text-anchor="middle" font-size="13" '
        'fill="#8a7a64">前语像谜面，后语像谜底，释义说明比喻义</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def render_demo() -> str:
    """生成歇后语结构讲解、来源分类与示例页。"""

    by_front: Dict[str, Xiehouyu] = {item.front: item for item in ENTRIES}
    body_parts: List[str] = [
        "<h1>歇后语的结构与来源</h1>",
        '<p class="subtitle">前语——后语——释义，三步读懂一条歇后语。</p>',
        "<h2>一、结构示意</h2>",
        _structure_svg(),
        '<p class="note">歇后语由两部分组成：前语先打一个比方，'
        "后语点出真正的意思。很多后语还借助谐音，如"
        "「外甥打灯笼——照旧（舅）」「孔夫子搬家——净是书（输）」。</p>",
        "<h2>二、三要素说明</h2>",
        "<ul>",
        "<li><strong>前语</strong>：形象的引子，像谜面，常取生活现象、"
        "历史故事或动物形象。</li>",
        "<li><strong>后语</strong>：真正的意思，像谜底，可以停顿后再说，"
        "所以叫“歇后”。</li>",
        "<li><strong>释义与例句</strong>：说明比喻义，并示范在句子里怎么用。</li>",
        "</ul>",
        "<h2>三、来源分类与示例</h2>",
    ]
    for category, fronts in _CATEGORIES:
        body_parts.append('<div class="demo-card">')
        body_parts.append("<h3>%s</h3>" % _esc(category))
        body_parts.append("<ul>")
        for front in fronts:
            item = by_front.get(front)
            if item is None:
                continue
            body_parts.append(
                "<li>%s——%s：%s</li>"
                % (_esc(item.front), _esc(item.back), _esc(item.meaning))
            )
        body_parts.append("</ul>")
        body_parts.append("</div>")
    body_parts.append("<h2>四、完整示例</h2>")
    for front in ("泥菩萨过江", "芝麻开花", "哑巴吃黄连"):
        item = by_front.get(front)
        if item is None:
            continue
        body_parts.append('<div class="demo-card">')
        body_parts.append(
            "<h3>%s——%s</h3>" % (_esc(item.front), _esc(item.back))
        )
        body_parts.append("<p>释义：%s</p>" % _esc(item.meaning))
        body_parts.append("<p>例句：%s</p>" % _esc(item.example))
        body_parts.append("</div>")
    return _page("歇后语结构与来源", "\n".join(body_parts))
