"""Offset-preserving Markdown and weak-cue handling, ADR-0062."""
import re

if __package__:
    from .document_passages import lines, CORE
    from .precision_context import technical
else:
    from document_passages import lines, CORE
    from precision_context import technical

ROW = re.compile(r"[^\r\n]+")
DIVIDER = re.compile(r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*(?::?-{2,}:?)?\s*$")
NUMBER = re.compile(r"^(\s*)(\d{1,3}[.)、])\s+\*{0,2}([^:：\n]{1,34})[:：]\s*\S")
DECIMAL = re.compile(r"(?<=\d)\.(?=\d)")
SECONDARY = re.compile(r"(?i)\b(?:optional mini[- ]?game|side activity|bonus stage|"
                       r"event[- ]only|event minigame|secondary gameplay|side game)\b|作为副玩法|副玩法|次要玩法|事件玩法|支线小游戏|"
                       r"事件小游戏|解锁的小游戏|仅在.{0,16}活动期间")
PRIMARY = re.compile(r"(?i)\b(?:main mechanic|primary loop|primary gameplay)\b|主玩法|主机制")
EXTRA = re.compile(r"(?i)\b(?:monetization|marketing|naming|product name|store page)\b"
                   r"|商业化|变现方式|买量素材|命名方案|市场推广")
CUES = (
    ("pacing", re.compile(r"(?i)(?:一局|游戏|关卡|叙事|成长|推进|战斗|探索|局内|体验|"
                         r"剧情|教学|难度|紧张|放慢|加快|整体|快|慢|转场|操作|玩法|"
                         r"游玩|阅读|反馈|一天|流程|对局)(?:的)?节奏(?!游戏|玩法)|节奏(?:随|越来越|爆点|调节|控制|规划|设计|安排|感|曲线)"
                         r"|\brhythm of (?:play|progression|combat|a match)\b")),
    ("label", re.compile(r"记忆点|(?:硬件|技术|设计|开发|系统|性能|资源|功率|内存|"
                        r"设备|数值|功耗|温度|容量|电力|散热|接口|平台|工程|美术|成本|项目|时间)约束|(?:耗时|内存|性能|帧率)预算")),
    ("table", re.compile(r"(?i)\b(?:min(?:imum)? )?hit[- ]?box(?:es)?\b")),
)
MUSIC = re.compile(r"(?i)\b(?:rhythm game|beats?|beatmap|soundtrack|music(?:al)?|"
                   r"metronome|on[- ]tempo|audio clock|hit notes?|notes? (?:on|to))\b"
                   r"|音游|节奏游戏|音乐|节拍|音符|拍点|判定线|击鼓|谱面|鼓点")
PULSE = re.compile(r"(?i)\brhythm\b|节奏")
NON_MUSIC = re.compile(r"(?i)\b(?:breathing|reeling|reel|pacing|work cycle|day/night|"
                       r"sleep|harvesting|fish|fishing|angling)\b|收线|呼吸|起居|作息")
AMBIENT = re.compile(r"(?i)\b(?:fish|salmon|dolphin|shark)\b.{0,36}\bjump(?:s|ing)?\b"
                     r"|\bjump(?:s|ing)? (?:out of|above) (?:the )?water\b")


def adjacent(a,b,text):
    return text[a:b].strip()=="" and text[a:b].count("\n")<=1


def normalize(raw):
    source,tech = technical(raw)
    chars = list(source)
    edits = []
    def mute(start,end,reason):
        if not source[start:end].strip():
            return
        chars[start:end] = " "*(end-start)
        edits.append(dict(start=start,end=end,reason=reason))
    previous = None
    for row in ROW.finditer(source):
        a,b = row.span()
        s = row[0]
        if previous and "|" in previous[0] and DIVIDER.fullmatch(s) and adjacent(previous.end(),a,source):
            mute(previous.start(),previous.end(),"column_headings")
        previous = row
        bullet = NUMBER.match(s)
        # A labelled list item must not change the enclosing Markdown hierarchy.
        if bullet:
            start = a+bullet.start(2)
            chars[start] = "-"
        for point in DECIMAL.finditer(s):
            chars[a+point.start()] = "·"
        for name,pattern in CUES:
            for m in pattern.finditer(s):
                mute(a+m.start(),a+m.end(),name)
        if NON_MUSIC.search(s) and not MUSIC.search(s):
            for m in PULSE.finditer(s):
                mute(a+m.start(),a+m.end(),"pace")
        if not re.search(r"(?i)\b(?:player|you|control|press|jump between|platforms?)\b",s):
            for m in AMBIENT.finditer(s):
                mute(a+m.start(),a+m.end(),"non_player")
    return "".join(chars),tech,edits


def scoped(text):
    # Demote explicit side content in a document containing a declared primary activity.
    body = list(text)
    removed = []
    if not (CORE.search(text) or PRIMARY.search(text)):
        return text,removed
    stack = []
    for a,b,grade,head in lines(text):
        row = text[a:b]
        if head:
            depth = len(row.lstrip())-len(row.lstrip().lstrip("#")) or 2
            while stack and stack[-1][0]>=depth:
                stack.pop()
            stack.append((depth, bool(EXTRA.search(row) or SECONDARY.search(row))))
        aux = any(x[1] for x in stack) or SECONDARY.search(row)
        if aux and not (PRIMARY.search(row) or CORE.search(row)) and grade>=0:
            body[a:b] = " "*(b-a)
            removed.append(dict(start=a,end=b,reason="secondary"))
    return "".join(body),removed


class GuardedIndex:
    """Do not infer audio timing from a generic lexical fragment."""
    def __init__(self,index):
        self.index = index

    def search(self,text,expanded):
        for key,item in self.index.search(text,expanded):
            if key in ("items/beat_window","guides/rhythm") and not MUSIC.search(text):
                continue
            yield key,item
