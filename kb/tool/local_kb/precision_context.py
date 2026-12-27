"""Technical spans and evidence roles for whole-document retrieval. ADR-0060."""
import re

if __package__:
    from .document_passages import CORE, HEADING, lines
else:
    from document_passages import CORE, HEADING, lines


INLINE = re.compile(r"(?<!`)(?P<q>`{1,2})(?!`)[^`\r\n]+(?P=q)(?!`)")
DESTINATION = re.compile(r"(?<=\])\((?:[^()\r\n]|\([^()\r\n]*\))*\)")
URL = re.compile(r"(?i)(?:https?|res|user|file)://[^\s`<>\"'）)，。；！？]+")
TOKEN = re.compile(r"[a-zA-Z0-9_~./\\:-]+")
SUFFIX = re.compile(r"(?i)\.(?:md|markdown|txt|rst|json|jsonl|ya?ml|toml|xml|csv|tsv|ini|cfg|"
                    r"tscn|tres|res|gd|gdshader|cs|py|js|jsx|tsx?|cpp|h|lua|rs|html?|css|"
                    r"prefab|unity|asset|svg|jpe?g|png|gif|webp|ttf|wav|mp3|ogg|mp4|zip|pdf)$")
LOCAL_FILE = re.compile(r"(?<![\w./\\-])(?:[\w~-]+[/\\])+[\w~-]+"
                        r"(?i:\.(?:md|gd|json|cs|toml|txt|png|tres|tscn|csv|yml|py|pdf))")
HAN_FIELD = re.compile(r"(?<!\w)[\u3400-\u9fff]{1,24}(?:_[\u3400-\u9fff]{1,24})+(?!\w)")
SNAKE = re.compile(r"[a-z0-9]_+[a-z0-9]",re.I)
MEMBER = re.compile(r"[a-z0-9](?:\.|::)[a-z]",re.I)
PATH_START = re.compile(r"(?i)^(?:[/\\]|\.\.?[/\\]|[a-z]:[/\\]|"
                        r"(?:docs?|src|assets?|scripts?|data|tests?|config|lib|resources|build)[/\\])")


def technical(text):
    """Retain Markdown link labels, ordinary emphasis, line breaks and original coordinates."""
    spans = []
    def erase(m):
        start,end = m.span()
        spans.append(dict(start=start,end=end,reason="technical"))
        return " "*(end-start)
    def token(m):
        item = m[0].strip(".")
        if not item or item in ("/","//"):
            return m[0]
        if (SUFFIX.search(item) or PATH_START.match(m[0]) or SNAKE.search(item)
                or MEMBER.search(item) or "\\" in item):
            end = m.end() - (len(m[0])-len(m[0].rstrip(".")))
            spans.append(dict(start=m.start(),end=end,reason="technical"))
            return " "*(end-m.start()) + m[0][end-m.start():]
        return m[0]
    for pattern in (INLINE,DESTINATION,URL,LOCAL_FILE,HAN_FIELD):
        text = pattern.sub(erase,text)
    text = TOKEN.sub(token,text)
    return text,spans


CONTROL = re.compile(r"(?i)\b(?:controls?|key ?bindings?|input mapping|buttons?|hotkeys?|"
                     r"keyboard|control scheme|optional actions?|side quests?|mini[- ]?games?)\b"
                     r"|操作映射|按键|键位|快捷键|输入绑定|操作方式|操作说明|可选操作|支线任务|小游戏")
OUTCOME = re.compile(r"(?i)\b(?:scoring|victory|win conditions?|objectives?|primary goal|"
                     r"success conditions?|game over)\b|结算|胜利条件|得分规则|核心目标|失败条件")
LOCAL = re.compile(r"(?i)\b(?:optional|cosmetic|bonus only|shortcut|hotkey|side quest|"
                   r"key binding|button mapping)\b|可选操作|可选动作|快捷键|支线任务|装饰效果")
DETAIL = re.compile(r"(?i)\b(?:skill list|skill tree|inventory|weapon stats|special effects|"
                    r"stat modifiers|equipment|sound effects)\b|技能系统|技能列表|装备系统|装备属性|武器数值|道具列表|特殊效果")
PITCH = re.compile(r"(?i)(?:一句话玩法|核心玩法|主要玩法|主循环|核心循环|main gameplay|core loop|"
                   r"(?:high )?concept|primary objective)\s*[*_:：.]+")
RESULT = re.compile(r"(?i)\b(?:to win|earn points?|to score|for points?|each delivery|"
                    r"to complete|to advance|to earn|sell for)\b"
                    r"|获得分数|获得奖励|完成交付|完成目标|通关|结算得分|获胜|自动售卖|一键售卖")


def section(title, parent):
    if OUTCOME.search(title):
        return "objective"
    if CORE.search(title):
        return "core"
    if CONTROL.search(title):
        return "control"
    if DETAIL.search(title):
        return "detail"
    return parent


def contexts(body, hits):
    """Classify the actual supporting window, including nested control sections."""
    starts = sorted((h["start"],k) for k,h in hits.items())
    roles, stack, current = {}, [], 0
    for start,end,_,head in lines(body):
        if current == len(starts):
            break
        if head:
            title = body[start:end].strip()
            match = HEADING.match(title)
            level = len(match[1]) if match else 2
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level,section(title,stack[-1][1] if stack else "other")))
            continue
        while current < len(starts) and start <= starts[current][0] < end:
            pos,key = starts[current]
            current += 1
            role = stack[-1][1] if stack else "other"
            phrase = body[pos:hits[key]["end"]]
            if PITCH.search(phrase):
                role = "core"
            elif LOCAL.search(phrase):
                role = "optional"
            elif RESULT.search(phrase):
                role = "outcome"
            elif "|" in phrase and (DETAIL.search(phrase) or body[start:end].lstrip().startswith("|")):
                role = "detail"
            roles[key] = role
    return roles


def prioritize(body, hits, prior):
    if not hits:
        return {}
    roles = contexts(body,hits)
    primary = any(r in ("objective","outcome","core") for r in roles.values())
    competing = any(r in ("optional","control","detail") for r in roles.values())
    changes = {}
    for key, hit in hits.items():
        role = roles.get(key,"other")
        before = hit["score"]
        if primary and role in ("control","optional","detail"):
            hit["score"] = min(hit["weight"],5 if role == "optional" else 7)
        elif competing and key in prior and role in ("objective","outcome","core"):
            hit["score"] += 3
        hit["role"] = role
        changes[key] = dict(role=role,before=before,after=hit["score"])
    return changes
