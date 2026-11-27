"""命令行入口：查询、测验、练习纸、卡片与讲解页。"""

import argparse
import sys
from typing import List, Optional, Sequence

from .core import find, make_questions, make_quiz, search
from .render import render_cards, render_demo, render_sheet


def _ensure_utf8_console() -> None:
    """尽量把标准输出与标准错误切到 UTF-8，失败时忽略。"""

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            continue


def _write_file(path: str, content: str) -> None:
    try:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
    except OSError as exc:
        raise ValueError("无法写入文件「%s」：%s" % (path, exc))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="xiehouyu",
        description="小学语文歇后语工具：内置题库查询、四选一测验、练习纸与卡片。",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="列出歇后语，可按关键字筛选")
    list_parser.add_argument("--keyword", default="", help="按前语、后语、释义包含匹配")

    show_parser = subparsers.add_parser("show", help="查看一条歇后语的完整信息")
    show_parser.add_argument(
        "--front", required=True, help="前语、完整写法（含——）或后语"
    )

    quiz_parser = subparsers.add_parser("quiz", help="四选一测验")
    quiz_parser.add_argument("--count", type=int, default=10, help="题目数量 1-30")
    quiz_parser.add_argument("--seed", type=int, default=1, help="随机种子")

    sheet_parser = subparsers.add_parser("sheet", help="生成 A4 练习纸")
    sheet_parser.add_argument("--count", type=int, default=8, help="题目数量 1-30")
    sheet_parser.add_argument("--seed", type=int, default=1, help="随机种子")
    sheet_parser.add_argument("-o", "--output", required=True, help="输出 HTML 文件")
    sheet_parser.add_argument(
        "--answers", action="store_true", help="追加参考答案页"
    )

    cards_parser = subparsers.add_parser("cards", help="生成可打印卡片页")
    cards_parser.add_argument("-o", "--output", required=True, help="输出 HTML 文件")

    demo_parser = subparsers.add_parser("demo", help="生成结构讲解页")
    demo_parser.add_argument("-o", "--output", required=True, help="输出 HTML 文件")

    return parser


def _run_list(keyword: str) -> int:
    entries = search(keyword)
    if not entries:
        print("没有找到与「%s」相关的歇后语" % keyword.strip())
        return 0
    for index, item in enumerate(entries, 1):
        print("%d. %s——%s" % (index, item.front, item.back))
    print("共 %d 条" % len(entries))
    return 0


def _run_show(front: str) -> int:
    item = find(front)
    print("前语：%s" % item.front)
    print("后语：%s" % item.back)
    print("释义：%s" % item.meaning)
    print("例句：%s" % item.example)
    return 0


def _run_quiz(count: int, seed: int) -> int:
    items = make_quiz(count, seed)
    for index, item in enumerate(items, 1):
        print("第 %d 题：%s——（　　　　）" % (index, item.front))
        for option_index, option in enumerate(item.options):
            print("  %s. %s" % (chr(ord("A") + option_index), option))
        print("")
    print("答案：")
    for index, item in enumerate(items, 1):
        print(
            "%d. %s. %s"
            % (index, chr(ord("A") + item.answer_index), item.answer)
        )
    return 0


def _run(args: argparse.Namespace) -> int:
    if args.command == "list":
        return _run_list(args.keyword)
    if args.command == "show":
        return _run_show(args.front)
    if args.command == "quiz":
        return _run_quiz(args.count, args.seed)
    if args.command == "sheet":
        questions = make_questions(args.count, args.seed)
        _write_file(args.output, render_sheet(questions, args.answers))
        print("已生成练习纸：%s" % args.output)
        return 0
    if args.command == "cards":
        _write_file(args.output, render_cards())
        print("已生成卡片页：%s" % args.output)
        return 0
    if args.command == "demo":
        _write_file(args.output, render_demo())
        print("已生成讲解页：%s" % args.output)
        return 0
    raise ValueError("未知子命令：%s" % args.command)


def main(argv: Optional[Sequence[str]] = None) -> int:
    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
