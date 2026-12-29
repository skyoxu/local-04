"""Conservative block boundaries for D-profile body queries. ADR-0043/0044."""
_HEAD213 = re.compile(r"^(#{1,6})(?:[ \t]+|$)(.*)")
_LIST213 = re.compile(r"^(?:[-*+]|\d{1,3}[.)、])\s+")
_FENCE213 = re.compile(r"^(~{3,}|\x60{3,})")
_EXPLAIN213 = re.compile(
    r"(?:ui|ux|hud|user interface|screen|interface|menu|tooltip|help|tutorial|example|dialogue|"
    r"copy|placeholder|flavor|locali[sz]ation|mockup|qa|test|testing|acceptance|validation|"
    r"changelog|release notes|sound|audio|art|visual|animation|vfx|sfx|controls? display)"
    r"(?:s)?(?:\s+(?:text|copy|cases?|plans?|specs?|criteria|requirements?|tests?|scripts?|"
    r"notes?|effects?|examples?|feedback|strings?|labels?|design|assets?|instructions?))*"
    r"|(?:界面|页面|屏幕|菜单|按钮|提示|说明|教程|引导|示例|举例|旁白|对白|台词|文案|"
    r"占位|测试|验收|校验|更新|美术|音效|音频|动画|特效|视觉|UI|HUD|QA)"
    r"(?:文案|提示|信息|文本|文字|说明|示例|用例|计划|流程|场景|要求|标准|条件|效果|反馈|设计|素材|记录)*",
    re.I)
_RULES213 = re.compile(
    r"(?:core |game |combat )?(?:mechanics?|gameplay|rules?|combat|movement|abilities|effects?)"
    r"|(?:核心|战斗|游戏)?(?:玩法|机制|规则|技能|战斗|移动|效果)", re.I)


def _label213(text):
    value = text.strip(" \t*#[]【】_")
    value = re.sub(r"^(?:\d+(?:\.\d+)*[.)、]?|[一二三四五六七八九十]+、)\s*", "", value)
    labels = re.split(r"\s*(?:[/&、+与和及]|暨|\band\b)\s*", value, flags=re.I)
    if all(_EXPLAIN213.fullmatch(label) for label in labels):
        return "other"
    if _RULES213.fullmatch(value):
        return "rules"
    return ""


_SPEECH213 = re.compile(r'“[^”]*(?:”|$)|‘[^’]*(?:’|$)|「[^」]*(?:」|$)|『[^』]*(?:』|$)|"[^"]*(?:"|$)')


def _reported213(lines):
    """Identify multi-line speech before removing labels or splitting blocks."""
    masked, fence = list(lines), ""
    clean = []
    for raw in lines:
        line = raw.strip()
        mark = _FENCE213.match(line)
        if mark and not fence:
            fence = mark[1]
        elif fence and line.startswith(fence) and not line.strip(fence[0]):
            fence = ""
        clean.append("" if fence or mark else raw)
    text = "\n".join(clean)
    for match in _SPEECH213.finditer(text):
        if "\n" in match[0]:
            n = text.count("\n", 0, match.start()) + 1
            end = n + match[0].count("\n")
            for i in range(n - 1, end):
                masked[i] = ""
            before = text[:match.start()].rpartition("\n")[2]
            complete = re.match(r"^.*[。!?！？]|^.*\.(?=\s|$)", before)
            if complete:
                masked[n-1] = complete[0]
            suffix = text[match.end():].partition("\n")[0].strip().lstrip(".。!！?？").lstrip()
            if re.match(r"^[\w\u4e00-\u9fff]", suffix):
                masked[end-1] = suffix
    return masked


def _cells213(line):
    internal = re.sub(r"^[|｜]|[|｜]$", "", line.strip())
    return [cell.strip() for cell in re.split(r"(?<!\\)[|｜]", internal)]


def _table213(lines):
    """Mask explanatory columns, including tables without outer pipes."""
    hidden = ()
    for n, raw in enumerate(lines):
        if not re.search(r"[|｜]", raw):
            hidden = ()
            yield raw
            continue
        cells = _cells213(raw)
        if n + 1 < len(lines) and re.search(r"[|｜]", lines[n+1]):
            sep = _cells213(lines[n+1])
            if len(cells) == len(sep) and all(re.fullmatch(r":?-+:?", s) for s in sep):
                hidden = tuple(_label213(cell) == "other" for cell in cells)
        if any(hidden):
            cells = cells[:len(hidden)] + [""] * max(0, len(hidden) - len(cells))
            prefix = raw[:len(raw) - len(raw.lstrip())]
            yield prefix + " | ".join("" if skip else c for c, skip in zip(cells, hidden))
        else:
            yield raw


def _blocks213(text):
    """Return independent spans with original 1-based starting lines."""
    stack, block, start, fence = [], [], 1, ""
    lines = _reported213(text.splitlines())
    underline, parent = 0, None
    for n, raw in enumerate(_table213(lines), 1):
        line = raw.strip()
        mark = _FENCE213.match(line)
        head = _HEAD213.match(line)
        if (n != underline and not head and line and not fence and not mark and not _LIST213.match(line)
                and not line.startswith((">", "|"))
                and n < len(lines) and re.fullmatch(r"(?:=+|-+)", lines[n].strip())):
            underline = n + 1
            head = ("", "#" if "=" in lines[n] else "##", line)
        if line.startswith(("**", "__")) and line.endswith(line[:2]) and line[2:-2].endswith((":", "：")):
            line = line[2:-2]
        item = _LIST213.sub("", line)
        pieces = re.split(r"[:：|｜]", item.lstrip("|｜ "), maxsplit=1)
        label = _label213(pieces[0])
        skip = True
        indent = len(raw) - len(raw.lstrip())
        if line and parent is not None and indent <= parent:
            parent = None
        if n == underline or parent is not None:
            pass
        elif fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = ""
        elif mark:
            fence = mark[1]
        elif label == "other" and item != line:
            parent = indent
        elif head or (label and not indent and item == line and re.fullmatch(r"[^|｜:：]+[:：]\s*", line)):
            depth = len(head[1]) if head else 7
            while stack and stack[-1][0] >= depth:
                stack.pop()
            title = re.split(r"[:：]| +[-–—] +", head[2], 1)[0] if head else pieces[0]
            stack.append((depth, _label213(title) == "other"))
        else:
            if (label == "rules" and not indent and item == line and re.match(r"^[^|｜:：]+[:：]", line)
                    and stack and stack[-1][0] == 7):
                stack.pop()
            skip = (any(hidden for _, hidden in stack) or line.startswith(">")
                    or (label == "other" and len(pieces) == 2))
        if skip or not line:
            if block:
                yield start, block
                block = []
        else:
            if not block:
                start = n
            block.append(raw)
    if block:
        yield start, block
