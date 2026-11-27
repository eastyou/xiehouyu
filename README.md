# xiehouyu

[![CI](https://github.com/eastyou/xiehouyu/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/xiehouyu/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

## 简介

小学语文歇后语工具。内置 52 条常用歇后语，每条含前语、后语、释义与例句，可用于课堂讲解、词语积累和课后练习。提供查询、四选一测验、A4 练习纸、可打印卡片与结构讲解页。

本工具只做内置题库的查询与练习，不做自由文本语义判断：所有答案都来自内置数据，输入不在题库中的内容会直接提示未找到，不会猜测或生成新的歇后语。

## 特性

- 内置 52 条歇后语，前语唯一、后语唯一，模块导入时自动校验数据非空、字段完整、无重复。
- `show` 同时接受前语（`泥菩萨过江`）、完整写法（`泥菩萨过江——自身难保`）与后语（`自身难保`），并自动归一空格与各种破折号。
- 未收录条目抛出中文错误，并给出至少 3 条相近候选，方便课堂上继续查找。
- `quiz` 生成四选一题，四个选项互不相同且一定包含正确答案，同一 `--seed` 结果可复现。
- `sheet` 生成 A4 练习纸，混合「补全后语」「连线配对」「选择释义」三类题型，可附加参考答案页。
- `cards` 生成对折卡片，正面前语、背面后语与释义例句；`demo` 用示意图讲解前语、后语、释义三要素与来源分类。
- 零第三方依赖，仅使用 Python 标准库，兼容 Python 3.9 及以上；所有 HTML/SVG 文本经 `html.escape` 转义。

## 安装

```bash
git clone https://github.com/eastyou/xiehouyu.git
cd xiehouyu
python3 -m pip install -e .
```

也可以不安装，直接在仓库根目录用 `python3 -m xiehouyu` 运行。

## 使用

查看帮助：

```text
$ python3 -m xiehouyu --help
usage: xiehouyu [-h] {list,show,quiz,sheet,cards,demo} ...

小学语文歇后语工具：内置题库查询、四选一测验、练习纸与卡片。

positional arguments:
  {list,show,quiz,sheet,cards,demo}
    list                列出歇后语，可按关键字筛选
    show                查看一条歇后语的完整信息
    quiz                四选一测验
    sheet               生成 A4 练习纸
    cards               生成可打印卡片页
    demo                生成结构讲解页

options:
  -h, --help            show this help message and exit
```

按关键字列出：

```text
$ python3 -m xiehouyu list --keyword 泥
1. 泥菩萨过江——自身难保
共 1 条
```

查看一条歇后语：

```text
$ python3 -m xiehouyu show --front "泥菩萨过江"
前语：泥菩萨过江
后语：自身难保
释义：泥做的菩萨过江会被水泡坏，比喻自顾不暇，没有能力再帮助别人。
例句：他连自己的作业都写不完，还答应帮同学补习，真是泥菩萨过江——自身难保。
```

四选一测验：

```text
$ python3 -m xiehouyu quiz --count 3 --seed 1
第 1 题：姜太公钓鱼——（　　　　）
  A. 各显神通
  B. 有苦说不出
  C. 明摆着
  D. 愿者上钩

第 2 题：快刀切豆腐——（　　　　）
  A. 小菜一碟
  B. 有借无还
  C. 两面光
  D. 头重脚轻根底浅

第 3 题：猴子爬树——（　　　　）
  A. 多多益善
  B. 七上八下
  C. 有借无还
  D. 拿手好戏

答案：
1. D. 愿者上钩
2. C. 两面光
3. D. 拿手好戏
```

生成练习纸、卡片与讲解页：

```text
$ python3 -m xiehouyu sheet --count 8 --seed 1 -o sheet.html --answers
已生成练习纸：sheet.html
$ python3 -m xiehouyu cards -o cards.html
已生成卡片页：cards.html
$ python3 -m xiehouyu demo -o demo.html
已生成讲解页：demo.html
```

### 参数

| 子命令 | 参数 | 说明 |
| --- | --- | --- |
| `list` | `--keyword TEXT` | 按前语、后语、释义做包含匹配；省略时列出全部 |
| `show` | `--front TEXT` | 必填；前语、完整写法（含 `——`）或后语 |
| `quiz` | `--count N` | 题目数量，1 到 30，默认 10 |
| `quiz` | `--seed N` | 随机种子，0 到 2147483647，默认 1 |
| `sheet` | `--count N` | 题目数量，1 到 30，默认 8 |
| `sheet` | `--seed N` | 随机种子，0 到 2147483647，默认 1 |
| `sheet` | `-o, --output PATH` | 必填；输出 HTML 文件路径 |
| `sheet` | `--answers` | 追加参考答案页 |
| `cards` | `-o, --output PATH` | 必填；输出 HTML 文件路径 |
| `demo` | `-o, --output PATH` | 必填；输出 HTML 文件路径 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 成功，包括 `list` 关键字无匹配时输出「没有找到」 |
| 2 | 参数错误、条目未找到、数量或种子越界、文件写入失败；错误信息输出到 stderr，以「错误：」开头 |

## 作为库使用

```python
from xiehouyu import ENTRIES, find, make_questions, make_quiz, render_sheet, search

# 查询：支持前语、完整写法与后语
item = find("泥菩萨过江——自身难保")
print(item.back)          # 自身难保

# 检索：按前语、后语、释义包含匹配
for entry in search("蚂蚁"):
    print(entry.front, entry.back)

# 四选一题目：选项互不相同且包含正确答案
for quiz in make_quiz(3, seed=1):
    print(quiz.front, quiz.options, quiz.answer)

# 练习纸：questions 为 Question 列表，answers 控制是否附答案页
html_text = render_sheet(make_questions(8, seed=1), answers=True)
print(ENTRIES[0].front, len(html_text))
```

`find` 在未收录时抛出中文 `ValueError`，`make_quiz` / `make_questions` 在 `count` 或 `seed` 越界时抛出中文 `ValueError`，参数类型不对时抛出 `TypeError`。

## 开发与测试

```bash
python3 -m unittest discover -s tests -v
```

当前共 99 个测试方法，覆盖题库校验、文本归一、查询与检索、出题、三种 HTML 输出、命令行各子命令与错误分支。测试产物全部写入临时目录，不留在仓库中。

## License

[MIT](LICENSE) © 2026 eastyou
