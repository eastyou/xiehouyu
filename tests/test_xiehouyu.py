"""xiehouyu 单元测试。仅使用标准库 unittest。"""

import contextlib
import io
import os
import tempfile
import unittest
from html.parser import HTMLParser
from typing import List, Optional, Tuple

from xiehouyu import (
    ENTRIES,
    Question,
    Xiehouyu,
    find,
    make_questions,
    make_quiz,
    normalize,
    render_cards,
    render_demo,
    render_sheet,
    search,
    validate_entries,
)
from xiehouyu.cli import main
from xiehouyu.core import answer_pairs, shuffled_backs


class _TagCollector(HTMLParser):
    """收集标签名，用于验证 HTML 能被标准解析器处理。"""

    def __init__(self) -> None:
        HTMLParser.__init__(self)
        self.tags: List[str] = []
        self.text_parts: List[str] = []

    def handle_starttag(
        self, tag: str, attrs: List[Tuple[str, Optional[str]]]
    ) -> None:
        self.tags.append(tag)

    def handle_data(self, data: str) -> None:
        self.text_parts.append(data)


def _parse_html(source: str) -> _TagCollector:
    parser = _TagCollector()
    parser.feed(source)
    parser.close()
    return parser


def _run_cli(argv: List[str]) -> Tuple[int, str, str]:
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestData(unittest.TestCase):
    def test_entries_count_at_least_forty(self) -> None:
        self.assertGreaterEqual(len(ENTRIES), 40)

    def test_fronts_unique(self) -> None:
        fronts = [item.front for item in ENTRIES]
        self.assertEqual(len(fronts), len(set(fronts)))

    def test_backs_unique(self) -> None:
        backs = [item.back for item in ENTRIES]
        self.assertEqual(len(backs), len(set(backs)))

    def test_fields_not_blank(self) -> None:
        for item in ENTRIES:
            for value in (item.front, item.back, item.meaning, item.example):
                self.assertTrue(value.strip())

    def test_entries_are_xiehouyu_instances(self) -> None:
        self.assertTrue(all(isinstance(item, Xiehouyu) for item in ENTRIES))

    def test_validate_accepts_builtin(self) -> None:
        validate_entries(ENTRIES)

    def test_validate_rejects_empty(self) -> None:
        with self.assertRaises(ValueError):
            validate_entries([])

    def test_validate_rejects_duplicate_front(self) -> None:
        first = ENTRIES[0]
        duplicated = Xiehouyu("重复前语", "后语甲", "释义", "例句")
        with self.assertRaises(ValueError) as ctx:
            validate_entries([duplicated, duplicated])
        self.assertIn("前语重复", str(ctx.exception))

    def test_validate_rejects_duplicate_back(self) -> None:
        one = Xiehouyu("前语甲", "相同后语", "释义", "例句")
        two = Xiehouyu("前语乙", "相同后语", "释义", "例句")
        with self.assertRaises(ValueError) as ctx:
            validate_entries([one, two])
        self.assertIn("后语重复", str(ctx.exception))

    def test_validate_rejects_blank_field(self) -> None:
        bad = Xiehouyu("前语", "后语", "  ", "例句")
        with self.assertRaises(ValueError) as ctx:
            validate_entries([bad])
        self.assertIn("释义不能为空", str(ctx.exception))

    def test_validate_rejects_non_xiehouyu(self) -> None:
        with self.assertRaises(ValueError):
            validate_entries(["不是对象"])  # type: ignore[list-item]

    def test_validate_rejects_non_sequence(self) -> None:
        with self.assertRaises(TypeError):
            validate_entries("字符串")  # type: ignore[arg-type]


class TestNormalize(unittest.TestCase):
    def test_removes_spaces(self) -> None:
        self.assertEqual(normalize(" 泥菩萨 过江 "), "泥菩萨过江")

    def test_fullwidth_dash(self) -> None:
        self.assertEqual(normalize("泥菩萨过江——自身难保"), "泥菩萨过江——自身难保")

    def test_single_em_dash(self) -> None:
        self.assertEqual(normalize("泥菩萨过江—自身难保"), "泥菩萨过江——自身难保")

    def test_hyphen(self) -> None:
        self.assertEqual(normalize("泥菩萨过江-自身难保"), "泥菩萨过江——自身难保")

    def test_multiple_dashes_collapse(self) -> None:
        self.assertEqual(normalize("泥菩萨过江———自身难保"), "泥菩萨过江——自身难保")

    def test_empty_string(self) -> None:
        self.assertEqual(normalize(""), "")

    def test_non_string_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            normalize(None)  # type: ignore[arg-type]

    def test_keeps_commas(self) -> None:
        self.assertEqual(normalize("一个愿打，一个愿挨"), "一个愿打，一个愿挨")


class TestFind(unittest.TestCase):
    def test_by_front(self) -> None:
        item = find("泥菩萨过江")
        self.assertEqual(item.back, "自身难保")

    def test_by_full_form(self) -> None:
        item = find("泥菩萨过江——自身难保")
        self.assertEqual(item.front, "泥菩萨过江")

    def test_by_single_dash_full_form(self) -> None:
        item = find("泥菩萨过江—自身难保")
        self.assertEqual(item.front, "泥菩萨过江")

    def test_by_back(self) -> None:
        item = find("自身难保")
        self.assertEqual(item.front, "泥菩萨过江")

    def test_with_surrounding_spaces(self) -> None:
        item = find("  泥菩萨过江  ")
        self.assertEqual(item.back, "自身难保")

    def test_empty_raises_value_error(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            find("")
        self.assertIn("不能为空", str(ctx.exception))

    def test_blank_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            find("   ")

    def test_unknown_lists_three_options(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            find("张三李四")
        message = str(ctx.exception)
        self.assertIn("可选", message)
        self.assertGreaterEqual(message.count("；"), 2)

    def test_non_string_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            find(123)  # type: ignore[arg-type]

    def test_returns_same_object_from_entries(self) -> None:
        item = find("芝麻开花")
        self.assertIn(item, ENTRIES)


class TestSearch(unittest.TestCase):
    def test_keyword_in_front(self) -> None:
        results = search("泥菩萨")
        self.assertEqual([item.front for item in results], ["泥菩萨过江"])

    def test_keyword_in_back(self) -> None:
        results = search("七上八下")
        self.assertEqual([item.front for item in results], ["十五个吊桶打水"])

    def test_keyword_in_meaning(self) -> None:
        results = search("吝啬")
        self.assertEqual([item.front for item in results], ["铁公鸡"])

    def test_no_result_returns_empty(self) -> None:
        self.assertEqual(search("完全不存在的内容"), [])

    def test_empty_keyword_returns_all(self) -> None:
        self.assertEqual(len(search("")), len(ENTRIES))

    def test_non_string_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            search(None)  # type: ignore[arg-type]


class TestQuiz(unittest.TestCase):
    def test_count_length(self) -> None:
        self.assertEqual(len(make_quiz(5, 1)), 5)

    def test_options_length_four(self) -> None:
        for item in make_quiz(10, 2):
            self.assertEqual(len(item.options), 4)

    def test_options_contain_answer(self) -> None:
        for item in make_quiz(10, 3):
            self.assertIn(item.answer, item.options)

    def test_options_unique(self) -> None:
        for item in make_quiz(10, 4):
            self.assertEqual(len(set(item.options)), 4)

    def test_answer_index_matches(self) -> None:
        for item in make_quiz(10, 5):
            self.assertEqual(item.options[item.answer_index], item.answer)

    def test_same_seed_reproducible(self) -> None:
        self.assertEqual(make_quiz(8, 7), make_quiz(8, 7))

    def test_different_seed_differs(self) -> None:
        self.assertNotEqual(make_quiz(8, 1), make_quiz(8, 2))

    def test_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_count_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(31, 1)

    def test_count_bool_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            make_quiz(True, 1)  # type: ignore[arg-type]

    def test_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(3, -1)

    def test_seed_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(3, 2 ** 31)

    def test_seed_bool_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            make_quiz(3, False)  # type: ignore[arg-type]

    def test_single_question(self) -> None:
        self.assertEqual(len(make_quiz(1, 0)), 1)


class TestQuestions(unittest.TestCase):
    def test_count_length(self) -> None:
        self.assertEqual(len(make_questions(9, 1)), 9)

    def test_kinds_cover_all_three(self) -> None:
        kinds = {question.kind for question in make_questions(3, 1)}
        self.assertEqual(kinds, {"fill", "match", "meaning"})

    def test_match_has_four_pairs(self) -> None:
        for question in make_questions(3, 1):
            if question.kind == "match":
                self.assertEqual(len(question.pairs), 4)

    def test_meaning_choices_contain_answer(self) -> None:
        for question in make_questions(6, 2):
            if question.kind == "meaning":
                self.assertIn(question.answer, question.choices)
                self.assertEqual(len(question.choices), 4)
                self.assertEqual(len(set(question.choices)), 4)

    def test_fill_answer_not_empty(self) -> None:
        for question in make_questions(3, 3):
            if question.kind == "fill":
                self.assertTrue(question.answer.strip())

    def test_same_seed_reproducible(self) -> None:
        self.assertEqual(make_questions(8, 5), make_questions(8, 5))

    def test_different_seed_differs(self) -> None:
        self.assertNotEqual(make_questions(8, 5), make_questions(8, 6))

    def test_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_count_too_large_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(31, 1)

    def test_match_answer_contains_pairs(self) -> None:
        question = make_questions(2, 1)[1]
        self.assertEqual(question.kind, "match")
        for front, back in question.pairs:
            self.assertIn(front, question.answer)
            self.assertIn(back, question.answer)

    def test_shuffled_backs_reproducible(self) -> None:
        question = make_questions(2, 1)[1]
        self.assertEqual(shuffled_backs(question), shuffled_backs(question))

    def test_answer_pairs_use_letters(self) -> None:
        question = make_questions(2, 1)[1]
        letters = [letter for _, letter in answer_pairs(question)]
        self.assertEqual(len(letters), 4)
        self.assertTrue(all(letter in "ABCD" for letter in letters))


class TestSheet(unittest.TestCase):
    def test_contains_doctype(self) -> None:
        self.assertTrue(render_sheet(make_questions(3, 1), False).startswith("<!DOCTYPE html>"))

    def test_no_answers_by_default(self) -> None:
        source = render_sheet(make_questions(3, 1), False)
        self.assertNotIn("参考答案", source)

    def test_answers_section_when_requested(self) -> None:
        source = render_sheet(make_questions(3, 1), True)
        self.assertIn("参考答案", source)

    def test_parses_with_html_parser(self) -> None:
        parser = _parse_html(render_sheet(make_questions(6, 2), True))
        self.assertIn("html", parser.tags)
        self.assertIn("li", parser.tags)

    def test_empty_questions_raise(self) -> None:
        with self.assertRaises(ValueError):
            render_sheet([], False)

    def test_non_bool_answers_raise(self) -> None:
        with self.assertRaises(TypeError):
            render_sheet(make_questions(1, 1), 1)  # type: ignore[arg-type]

    def test_escapes_special_characters(self) -> None:
        question = Question(
            kind="fill",
            prompt="<b>前语</b>——（　）",
            answer="<后语>",
            seed=1,
        )
        source = render_sheet([question], True)
        self.assertNotIn("<b>前语</b>", source)
        self.assertIn("&lt;b&gt;", source)

    def test_answer_page_lists_answers(self) -> None:
        questions = make_questions(3, 4)
        source = render_sheet(questions, True)
        self.assertIn(questions[0].answer, source)


class TestCards(unittest.TestCase):
    def test_contains_doctype(self) -> None:
        self.assertTrue(render_cards().startswith("<!DOCTYPE html>"))

    def test_contains_all_fronts(self) -> None:
        source = render_cards()
        for item in ENTRIES:
            self.assertIn(item.front, source)

    def test_parses_with_html_parser(self) -> None:
        parser = _parse_html(render_cards())
        self.assertIn("article", parser.tags)

    def test_has_back_side_label(self) -> None:
        self.assertIn("背面", render_cards())


class TestDemo(unittest.TestCase):
    def test_contains_doctype(self) -> None:
        self.assertTrue(render_demo().startswith("<!DOCTYPE html>"))

    def test_contains_svg(self) -> None:
        parser = _parse_html(render_demo())
        self.assertIn("svg", parser.tags)
        self.assertIn("text", parser.tags)

    def test_parses_with_html_parser(self) -> None:
        parser = _parse_html(render_demo())
        self.assertIn("html", parser.tags)

    def test_contains_categories(self) -> None:
        source = render_demo()
        for name in ("历史故事", "神话传说", "生活常识", "动物形象"):
            self.assertIn(name, source)

    def test_contains_structure_words(self) -> None:
        source = render_demo()
        for word in ("前语", "后语", "释义"):
            self.assertIn(word, source)


class TestCli(unittest.TestCase):
    def test_help_exits_zero(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit) as ctx:
                main(["--help"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn("xiehouyu", out.getvalue())

    def test_no_args_exits_two(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                main([])
        self.assertEqual(ctx.exception.code, 2)

    def test_list_all(self) -> None:
        code, out, err = _run_cli(["list"])
        self.assertEqual(code, 0)
        self.assertIn("泥菩萨过江——自身难保", out)
        self.assertIn("共 %d 条" % len(ENTRIES), out)
        self.assertEqual(err, "")

    def test_list_keyword(self) -> None:
        code, out, _err = _run_cli(["list", "--keyword", "泥"])
        self.assertEqual(code, 0)
        self.assertIn("泥菩萨过江", out)

    def test_list_keyword_no_match_returns_zero(self) -> None:
        code, out, _err = _run_cli(["list", "--keyword", "不存在的关键词"])
        self.assertEqual(code, 0)
        self.assertIn("没有找到", out)

    def test_show_by_front(self) -> None:
        code, out, _err = _run_cli(["show", "--front", "泥菩萨过江"])
        self.assertEqual(code, 0)
        self.assertIn("前语：泥菩萨过江", out)
        self.assertIn("后语：自身难保", out)
        self.assertIn("释义：", out)
        self.assertIn("例句：", out)

    def test_show_by_full_form(self) -> None:
        code, out, _err = _run_cli(
            ["show", "--front", "泥菩萨过江——自身难保"]
        )
        self.assertEqual(code, 0)
        self.assertIn("后语：自身难保", out)

    def test_show_by_back(self) -> None:
        code, out, _err = _run_cli(["show", "--front", "自身难保"])
        self.assertEqual(code, 0)
        self.assertIn("前语：泥菩萨过江", out)

    def test_show_unknown_returns_two(self) -> None:
        code, _out, err = _run_cli(["show", "--front", "张三李四"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_show_empty_returns_two(self) -> None:
        code, _out, err = _run_cli(["show", "--front", ""])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_quiz_output(self) -> None:
        code, out, _err = _run_cli(["quiz", "--count", "5", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertIn("第 1 题：", out)
        self.assertIn("答案：", out)
        self.assertEqual(out.count("答案："), 1)

    def test_quiz_invalid_count_returns_two(self) -> None:
        code, _out, err = _run_cli(["quiz", "--count", "0", "--seed", "1"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_quiz_bad_int_exits_two(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                main(["quiz", "--count", "abc"])
        self.assertEqual(ctx.exception.code, 2)

    def test_sheet_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, out, _err = _run_cli(
                ["sheet", "--count", "4", "--seed", "1", "-o", path]
            )
            self.assertEqual(code, 0)
            self.assertIn("已生成", out)
            self.assertTrue(os.path.exists(path))
            with open(path, "r", encoding="utf-8") as handle:
                source = handle.read()
            self.assertIn("歇后语练习", source)

    def test_sheet_answers_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, _out, _err = _run_cli(
                ["sheet", "--count", "3", "--seed", "2", "-o", path, "--answers"]
            )
            self.assertEqual(code, 0)
            with open(path, "r", encoding="utf-8") as handle:
                self.assertIn("参考答案", handle.read())

    def test_sheet_unwritable_path_returns_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "不存在目录", "sheet.html")
            code, _out, err = _run_cli(
                ["sheet", "--count", "3", "-o", path]
            )
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_cards_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cards.html")
            code, out, _err = _run_cli(["cards", "-o", path])
            self.assertEqual(code, 0)
            self.assertIn("已生成", out)
            with open(path, "r", encoding="utf-8") as handle:
                self.assertIn("歇后语卡片", handle.read())

    def test_demo_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "demo.html")
            code, out, _err = _run_cli(["demo", "-o", path])
            self.assertEqual(code, 0)
            self.assertIn("已生成", out)
            with open(path, "r", encoding="utf-8") as handle:
                source = handle.read()
            self.assertIn("<svg", source)

    def test_sheet_bad_count_returns_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, _out, err = _run_cli(
                ["sheet", "--count", "99", "-o", path]
            )
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_cards_missing_output_exits_two(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                main(["cards"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
