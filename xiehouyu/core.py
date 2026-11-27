"""歇后语查询、检索与出题逻辑（仅针对内置题库）。"""

import random
from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Set, Tuple

from .data import ENTRIES, Xiehouyu

SEPARATOR = "——"
DASH_CHARS = "—―–─━-－﹣"
MAX_COUNT = 30
MAX_SEED = 2 ** 31 - 1


@dataclass(frozen=True)
class QuizItem:
    """四选一测验题：给出前语，从四个后语中选出正确项。"""

    front: str
    options: List[str]
    answer: str
    answer_index: int


@dataclass(frozen=True)
class Question:
    """练习纸题目，kind 取 fill / match / meaning。"""

    kind: str
    prompt: str
    answer: str
    choices: List[str] = field(default_factory=list)
    pairs: List[Tuple[str, str]] = field(default_factory=list)
    seed: int = 0


def normalize(text: str) -> str:
    """去空白并把各种破折号统一成「——」。"""

    if not isinstance(text, str):
        raise TypeError("文本必须是字符串")
    chars = [ch for ch in text if not ch.isspace()]
    result: List[str] = []
    index = 0
    length = len(chars)
    while index < length:
        ch = chars[index]
        if ch in DASH_CHARS:
            result.append(SEPARATOR)
            index += 1
            while index < length and chars[index] in DASH_CHARS:
                index += 1
            continue
        result.append(ch)
        index += 1
    return "".join(result)


def _front_map() -> Dict[str, Xiehouyu]:
    mapping: Dict[str, Xiehouyu] = {}
    for item in ENTRIES:
        mapping[normalize(item.front)] = item
    return mapping


def _back_map() -> Dict[str, Xiehouyu]:
    mapping: Dict[str, Xiehouyu] = {}
    for item in ENTRIES:
        mapping[normalize(item.back)] = item
    return mapping


def _common_prefix_length(left: str, right: str) -> int:
    limit = min(len(left), len(right))
    count = 0
    while count < limit and left[count] == right[count]:
        count += 1
    return count


def _similarity(key: str, target: str) -> int:
    if not key or not target:
        return 0
    shared = len(set(key) & set(target))
    prefix = _common_prefix_length(key, target)
    contained = 1 if (key in target or target in key) else 0
    return shared * 2 + prefix * 3 + contained * 5


def suggest(text: str, limit: int = 3) -> List[str]:
    """按字符重合度给出候选前语，至少返回 limit 条（题库足够时）。"""

    key = normalize(text)
    scored: List[Tuple[int, int, str]] = []
    for index, item in enumerate(ENTRIES):
        score = _similarity(key, normalize(item.front))
        score += _similarity(key, normalize(item.back))
        scored.append((-score, index, item.front))
    scored.sort()
    picked: List[str] = []
    for _, _, front in scored:
        if len(picked) >= limit:
            break
        picked.append(front)
    return picked


def find(text: str) -> Xiehouyu:
    """按前语、完整写法（含破折号）或后语查找条目。"""

    if not isinstance(text, str):
        raise TypeError("查询内容必须是字符串")
    key = normalize(text)
    if not key:
        raise ValueError("前语不能为空")
    fronts = _front_map()
    backs = _back_map()
    if key in fronts:
        return fronts[key]
    if key in backs:
        return backs[key]
    if SEPARATOR in key:
        parts = key.split(SEPARATOR, 1)
        for candidate in (parts[0], parts[1]):
            if not candidate:
                continue
            if candidate in fronts:
                return fronts[candidate]
            if candidate in backs:
                return backs[candidate]
    options = suggest(text, 3)
    raise ValueError(
        "没有找到「%s」这条歇后语，可选：%s" % (text.strip(), "；".join(options))
    )


def search(keyword: str) -> List[Xiehouyu]:
    """按前语、后语、释义做包含匹配；空关键字返回全部。"""

    if not isinstance(keyword, str):
        raise TypeError("关键字必须是字符串")
    key = normalize(keyword)
    if not key:
        return list(ENTRIES)
    result: List[Xiehouyu] = []
    for item in ENTRIES:
        if (
            key in normalize(item.front)
            or key in normalize(item.back)
            or key in normalize(item.meaning)
        ):
            result.append(item)
    return result


def _check_count(count: int) -> int:
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count 必须是整数")
    if count < 1 or count > MAX_COUNT:
        raise ValueError("count 必须在 1 到 %d 之间" % MAX_COUNT)
    return count


def _check_seed(seed: int) -> int:
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed 必须是整数")
    if seed < 0 or seed > MAX_SEED:
        raise ValueError("seed 必须在 0 到 %d 之间" % MAX_SEED)
    return seed


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """生成四选一测验题，选项互不相同且包含正确答案。"""

    count = _check_count(count)
    seed = _check_seed(seed)
    rng = random.Random(seed)
    picked = rng.sample(ENTRIES, count)
    items: List[QuizItem] = []
    for entry in picked:
        pool = [other.back for other in ENTRIES if other.front != entry.front]
        distractors = rng.sample(pool, 3)
        options = [entry.back] + distractors
        rng.shuffle(options)
        items.append(
            QuizItem(
                front=entry.front,
                options=options,
                answer=entry.back,
                answer_index=options.index(entry.back),
            )
        )
    return items


def _pick_entries(
    rng: random.Random, size: int, used: Set[str]
) -> List[Xiehouyu]:
    pool = [item for item in ENTRIES if item.front not in used]
    if len(pool) < size:
        used.clear()
        pool = list(ENTRIES)
    picked = rng.sample(pool, size)
    for item in picked:
        used.add(item.front)
    return picked


def make_questions(count: int, seed: int) -> List[Question]:
    """生成练习纸题目，按「补全后语 / 连线配对 / 选择释义」轮换。"""

    count = _check_count(count)
    seed = _check_seed(seed)
    rng = random.Random(seed)
    kinds = ("fill", "match", "meaning")
    used: Set[str] = set()
    questions: List[Question] = []
    for index in range(count):
        kind = kinds[index % 3]
        question_seed = rng.randrange(0, MAX_SEED + 1)
        if kind == "fill":
            entry = _pick_entries(rng, 1, used)[0]
            questions.append(
                Question(
                    kind="fill",
                    prompt="%s——（　　　　）" % entry.front,
                    answer=entry.back,
                    seed=question_seed,
                )
            )
        elif kind == "meaning":
            entry = _pick_entries(rng, 1, used)[0]
            pool = [
                other.meaning for other in ENTRIES if other.front != entry.front
            ]
            choices = [entry.meaning] + rng.sample(pool, 3)
            rng.shuffle(choices)
            questions.append(
                Question(
                    kind="meaning",
                    prompt="%s——%s" % (entry.front, entry.back),
                    answer=entry.meaning,
                    choices=choices,
                    seed=question_seed,
                )
            )
        else:
            picked = _pick_entries(rng, 4, used)
            pairs: List[Tuple[str, str]] = [
                (item.front, item.back) for item in picked
            ]
            questions.append(
                Question(
                    kind="match",
                    prompt="把下列歇后语的前语与后语用线连起来",
                    answer="；".join("%s——%s" % pair for pair in pairs),
                    pairs=pairs,
                    seed=question_seed,
                )
            )
    return questions


def shuffled_backs(question: Question) -> List[str]:
    """按题目种子打乱后语列，用于连线题的右栏。"""

    backs = [back for _, back in question.pairs]
    rng = random.Random(question.seed)
    rng.shuffle(backs)
    return backs


def answer_pairs(question: Question) -> List[Tuple[str, str]]:
    """连线题答案：前语与右侧字母编号。"""

    backs = shuffled_backs(question)
    result: List[Tuple[str, str]] = []
    for front, back in question.pairs:
        letter = chr(ord("A") + backs.index(back))
        result.append((front, letter))
    return result
