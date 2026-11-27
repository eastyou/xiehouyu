"""歇后语内置题库与数据校验。"""

from dataclasses import dataclass
from typing import List, Sequence


@dataclass(frozen=True)
class Xiehouyu:
    """一条歇后语：前语、后语、释义、例句。"""

    front: str
    back: str
    meaning: str
    example: str


ENTRIES: List[Xiehouyu] = [
    Xiehouyu(
        front="泥菩萨过江",
        back="自身难保",
        meaning="泥做的菩萨过江会被水泡坏，比喻自顾不暇，没有能力再帮助别人。",
        example="他连自己的作业都写不完，还答应帮同学补习，真是泥菩萨过江——自身难保。",
    ),
    Xiehouyu(
        front="十五个吊桶打水",
        back="七上八下",
        meaning="吊桶一上一下地晃，形容心里慌乱，忐忑不安。",
        example="考试成绩还没公布，他心里像十五个吊桶打水——七上八下。",
    ),
    Xiehouyu(
        front="芝麻开花",
        back="节节高",
        meaning="芝麻每开一层花就长高一节，比喻生活或成绩越来越好。",
        example="自从养成了每天读书的习惯，他的作文水平芝麻开花——节节高。",
    ),
    Xiehouyu(
        front="竹篮打水",
        back="一场空",
        meaning="用竹篮盛水，水会全部漏掉，比喻白费力气，毫无收获。",
        example="复习不抓重点，考前熬夜突击，结果竹篮打水——一场空。",
    ),
    Xiehouyu(
        front="哑巴吃黄连",
        back="有苦说不出",
        meaning="黄连很苦，哑巴说不出来，比喻心里有委屈却无法诉说。",
        example="这件事明明不是他的错，却要他背黑锅，真是哑巴吃黄连——有苦说不出。",
    ),
    Xiehouyu(
        front="黄鼠狼给鸡拜年",
        back="没安好心",
        meaning="黄鼠狼爱吃鸡，却装作拜年，比喻假装友善而心怀坏意。",
        example="平时不联系的人突然送来大礼，恐怕是黄鼠狼给鸡拜年——没安好心。",
    ),
    Xiehouyu(
        front="小葱拌豆腐",
        back="一清二白",
        meaning="小葱青、豆腐白，青白分明，比喻清清楚楚或为人清白。",
        example="账目一笔笔记清楚，小葱拌豆腐——一清二白。",
    ),
    Xiehouyu(
        front="猪八戒照镜子",
        back="里外不是人",
        meaning="镜子里外都是猪的样子，比喻两方面都不讨好。",
        example="兄弟俩吵架他去劝，结果谁都不领情，弄得猪八戒照镜子——里外不是人。",
    ),
    Xiehouyu(
        front="姜太公钓鱼",
        back="愿者上钩",
        meaning="姜太公用直钩钓鱼，比喻心甘情愿地上当或自愿前来。",
        example="活动自愿报名，绝不强迫，姜太公钓鱼——愿者上钩。",
    ),
    Xiehouyu(
        front="周瑜打黄盖",
        back="一个愿打，一个愿挨",
        meaning="三国故事中二人合演苦肉计，比喻双方都出于自愿。",
        example="这条广告是他自己要求加的，周瑜打黄盖——一个愿打，一个愿挨。",
    ),
    Xiehouyu(
        front="外甥打灯笼",
        back="照旧（舅）",
        meaning="“旧”谐音“舅”，比喻一切照原样，没有改变。",
        example="说了半天，他还是外甥打灯笼——照旧，一点没改。",
    ),
    Xiehouyu(
        front="孔夫子搬家",
        back="净是书（输）",
        meaning="“书”谐音“输”，形容总是失败。",
        example="这场球赛我们队孔夫子搬家——净是输。",
    ),
    Xiehouyu(
        front="铁公鸡",
        back="一毛不拔",
        meaning="铁做的公鸡拔不下毛，比喻非常吝啬。",
        example="让他请客比登天还难，他可是铁公鸡——一毛不拔。",
    ),
    Xiehouyu(
        front="老鼠过街",
        back="人人喊打",
        meaning="老鼠糟蹋粮食，人人厌恶，比喻坏东西遭到众人反对。",
        example="那个乱贴小广告的人一出现，就像老鼠过街——人人喊打。",
    ),
    Xiehouyu(
        front="兔子尾巴",
        back="长不了",
        meaning="兔子的尾巴很短，比喻某种局面维持不了多久。",
        example="靠抄袭应付作业，这种办法是兔子尾巴——长不了。",
    ),
    Xiehouyu(
        front="猫哭老鼠",
        back="假慈悲",
        meaning="猫吃老鼠却装出伤心的样子，比喻假装的同情。",
        example="他刚把同学的书弄坏，又来安慰人家，分明是猫哭老鼠——假慈悲。",
    ),
    Xiehouyu(
        front="热锅上的蚂蚁",
        back="团团转",
        meaning="形容焦急慌乱，不知所措。",
        example="眼看要迟到了，他在门口找钥匙，急得像热锅上的蚂蚁——团团转。",
    ),
    Xiehouyu(
        front="八仙过海",
        back="各显神通",
        meaning="八位神仙过海各用自己的本领，比喻各有各的办法。",
        example="运动会上，同学们八仙过海——各显神通，都拿出了看家本领。",
    ),
    Xiehouyu(
        front="三个臭皮匠",
        back="顶个诸葛亮",
        meaning="三个普通人合起来能顶一个诸葛亮，比喻人多智慧多。",
        example="大家一起出主意，三个臭皮匠——顶个诸葛亮，难题很快就解决了。",
    ),
    Xiehouyu(
        front="鸡蛋碰石头",
        back="不自量力",
        meaning="用鸡蛋撞石头必然破碎，比喻高估自己，做力不能及的事。",
        example="新手非要挑战冠军，简直是鸡蛋碰石头——不自量力。",
    ),
    Xiehouyu(
        front="门缝里看人",
        back="把人看扁了",
        meaning="从门缝里看人只能看到扁扁的一条，比喻小看别人。",
        example="别以为他个子小就做不好，门缝里看人——把人看扁了。",
    ),
    Xiehouyu(
        front="擀面杖吹火",
        back="一窍不通",
        meaning="擀面杖是实心的，吹不出气，比喻完全不懂。",
        example="让我修电脑，我可是擀面杖吹火——一窍不通。",
    ),
    Xiehouyu(
        front="狗咬吕洞宾",
        back="不识好人心",
        meaning="传说狗咬了前来帮忙的吕洞宾，比喻错怪别人的好意。",
        example="同学好心提醒他带伞，他反倒生气，真是狗咬吕洞宾——不识好人心。",
    ),
    Xiehouyu(
        front="大水冲了龙王庙",
        back="一家人不认一家人",
        meaning="比喻自家人起了误会或冲突。",
        example="两个新同学争吵半天，最后发现是同班同组，真是大水冲了龙王庙——一家人不认一家人。",
    ),
    Xiehouyu(
        front="刘备借荆州",
        back="有借无还",
        meaning="三国故事中刘备借荆州后久不归还，比喻借了东西不还。",
        example="他的橡皮借出去就再也要不回来，真是刘备借荆州——有借无还。",
    ),
    Xiehouyu(
        front="张飞穿针",
        back="大眼瞪小眼",
        meaning="张飞眼睛大、针眼小，比喻彼此干瞪眼，毫无办法。",
        example="题目太难，兄弟俩张飞穿针——大眼瞪小眼，谁也不会做。",
    ),
    Xiehouyu(
        front="徐庶进曹营",
        back="一言不发",
        meaning="三国时徐庶进曹营后不肯献计，比喻一句话也不说。",
        example="老师问谁打碎了花盆，他低着头，徐庶进曹营——一言不发。",
    ),
    Xiehouyu(
        front="韩信点兵",
        back="多多益善",
        meaning="韩信带兵越多越能指挥，比喻越多越好。",
        example="班级捐书活动，大家说捐的书是韩信点兵——多多益善。",
    ),
    Xiehouyu(
        front="司马昭之心",
        back="路人皆知",
        meaning="司马昭想夺权的野心人人都知道，比喻坏心思藏不住。",
        example="他嘴上说帮忙，其实想抄答案，司马昭之心——路人皆知。",
    ),
    Xiehouyu(
        front="塞翁失马",
        back="焉知非福",
        meaning="边塞老人丢了马，谁知不是好事，比喻坏事可能变成好事。",
        example="这次没选上合唱队，却有了时间练字，真是塞翁失马——焉知非福。",
    ),
    Xiehouyu(
        front="墙上芦苇",
        back="头重脚轻根底浅",
        meaning="芦苇长在墙上，根浅头重，比喻基础不牢、摇摆不定。",
        example="学习不肯打基础，只背答案，就像墙上芦苇——头重脚轻根底浅。",
    ),
    Xiehouyu(
        front="井底之蛙",
        back="目光短浅",
        meaning="井底的青蛙只能看到井口大的天，比喻见识狭小。",
        example="多出去走走看看，别做井底之蛙——目光短浅。",
    ),
    Xiehouyu(
        front="骑驴看唱本",
        back="走着瞧",
        meaning="骑在驴上边走边看唱本，比喻事情结果以后再看。",
        example="你不信我能跑完三千米？那咱们骑驴看唱本——走着瞧。",
    ),
    Xiehouyu(
        front="断线的风筝",
        back="身不由己",
        meaning="风筝线断了就只能随风飘，比喻自己作不了主。",
        example="计划被天气打乱，我们的春游像断线的风筝——身不由己。",
    ),
    Xiehouyu(
        front="无头苍蝇",
        back="乱撞",
        meaning="没有头的苍蝇四处乱飞，比喻没有方向地乱来。",
        example="复习没有计划，只能像无头苍蝇——乱撞。",
    ),
    Xiehouyu(
        front="竹筒倒豆子",
        back="一干二净",
        meaning="竹筒里倒豆子全部倒出，比喻说得或做得干干净净，毫无保留。",
        example="他把事情经过竹筒倒豆子——一干二净地讲了出来。",
    ),
    Xiehouyu(
        front="快刀切豆腐",
        back="两面光",
        meaning="快刀切豆腐，两面都光滑，比喻两边都不得罪。",
        example="他说话总是快刀切豆腐——两面光，谁也不得罪。",
    ),
    Xiehouyu(
        front="老牛拉破车",
        back="慢慢腾腾",
        meaning="形容做事慢，效率低。",
        example="他写作业老牛拉破车——慢慢腾腾，一小时才写两行。",
    ),
    Xiehouyu(
        front="猴子捞月亮",
        back="空欢喜",
        meaning="猴子倒挂捞水中月影，结果什么也没捞到，比喻白高兴一场。",
        example="想靠运气中奖发财，最后只会猴子捞月亮——空欢喜。",
    ),
    Xiehouyu(
        front="麻雀虽小",
        back="五脏俱全",
        meaning="麻雀虽小，内脏齐全，比喻规模小而功能完整。",
        example="这间图书角麻雀虽小——五脏俱全，借书还书都很方便。",
    ),
    Xiehouyu(
        front="秋后的蚂蚱",
        back="蹦跶不了几天",
        meaning="秋天后的蚂蚱活不长，比喻坏势力维持不了多久。",
        example="这种投机取巧的做法，是秋后的蚂蚱——蹦跶不了几天。",
    ),
    Xiehouyu(
        front="鲁班门前弄大斧",
        back="献丑",
        meaning="在鲁班门前耍斧头，比喻在行家面前卖弄，只会出丑。",
        example="在书法家面前夸自己字写得好，真是鲁班门前弄大斧——献丑。",
    ),
    Xiehouyu(
        front="张飞吃豆芽",
        back="小菜一碟",
        meaning="形容事情很容易办。",
        example="这道口算题对他来说张飞吃豆芽——小菜一碟。",
    ),
    Xiehouyu(
        front="梁山泊的军师",
        back="无（吴）用",
        meaning="梁山军师吴用，“吴用”谐音“无用”，比喻起不了作用。",
        example="光着急不行动，再好的计划也成了梁山泊的军师——无（吴）用。",
    ),
    Xiehouyu(
        front="和尚打伞",
        back="无法无天",
        meaning="和尚本无头发，打伞又遮住天，“发”谐音“法”，比喻不受约束、胡作非为。",
        example="在教室里追跑打闹，简直是和尚打伞——无法无天。",
    ),
    Xiehouyu(
        front="大姑娘坐轿",
        back="头一回",
        meaning="比喻第一次做某事。",
        example="第一次上台演讲，我真是大姑娘坐轿——头一回，紧张得手心冒汗。",
    ),
    Xiehouyu(
        front="肉包子打狗",
        back="有去无回",
        meaning="用肉包子打狗，包子被吃掉，比喻东西拿出去就收不回来。",
        example="把钱借给不讲信用的人，多半是肉包子打狗——有去无回。",
    ),
    Xiehouyu(
        front="王八吃秤砣",
        back="铁了心",
        meaning="秤砣是铁做的，比喻下定决心，不再改变。",
        example="他王八吃秤砣——铁了心，每天坚持跑步。",
    ),
    Xiehouyu(
        front="瞎子点灯",
        back="白费蜡",
        meaning="瞎子点灯看不见，白白浪费蜡烛，比喻白费功夫。",
        example="事先不看题就乱写，等于瞎子点灯——白费蜡。",
    ),
    Xiehouyu(
        front="秃子头上的虱子",
        back="明摆着",
        meaning="秃子头上的虱子一眼可见，比喻事情非常明显。",
        example="他脸上的奶油还没擦，是谁干的秃子头上的虱子——明摆着。",
    ),
    Xiehouyu(
        front="哑巴吃饺子",
        back="心里有数",
        meaning="哑巴吃饺子虽然不说，心里清楚个数，比喻心里明白。",
        example="谁帮了他，他不说，但哑巴吃饺子——心里有数。",
    ),
    Xiehouyu(
        front="猴子爬树",
        back="拿手好戏",
        meaning="猴子爬树是它的本领，比喻最擅长的本事。",
        example="跳绳可是她的猴子爬树——拿手好戏。",
    ),
]

_FIELD_NAMES = {
    "front": "前语",
    "back": "后语",
    "meaning": "释义",
    "example": "例句",
}


def validate_entries(entries: Sequence[Xiehouyu]) -> None:
    """校验题库：非空、字段齐全、前语唯一、后语唯一。

    校验失败时抛出中文 ValueError。模块导入时会对 ENTRIES 调用本函数。
    """

    if not isinstance(entries, (list, tuple)):
        raise TypeError("题库必须是列表或元组")
    if not entries:
        raise ValueError("歇后语题库不能为空")
    seen_front = {}
    seen_back = {}
    for index, item in enumerate(entries, 1):
        if not isinstance(item, Xiehouyu):
            raise ValueError("第 %d 条数据不是 Xiehouyu 对象" % index)
        for field_name in ("front", "back", "meaning", "example"):
            value = getattr(item, field_name)
            if not isinstance(value, str):
                raise ValueError(
                    "第 %d 条歇后语的%s必须是字符串" % (index, _FIELD_NAMES[field_name])
                )
            if not value.strip():
                raise ValueError(
                    "第 %d 条歇后语的%s不能为空" % (index, _FIELD_NAMES[field_name])
                )
        if item.front in seen_front:
            raise ValueError(
                "前语重复：%s（第 %d 条与第 %d 条）"
                % (item.front, seen_front[item.front], index)
            )
        seen_front[item.front] = index
        if item.back in seen_back:
            raise ValueError(
                "后语重复：%s（第 %d 条与第 %d 条）"
                % (item.back, seen_back[item.back], index)
            )
        seen_back[item.back] = index


validate_entries(ENTRIES)
