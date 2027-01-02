"""Keep questions, exclusions and source positions local to the rule being retrieved. ADR-0071."""
from dataclasses import dataclass
import re


# Sentence boundaries do not include decimal points inside timings such as 0.12 s.
END = re.compile(r"[\r\n;!?\u3002\uff01\uff1f\uff1b]+|(?<!\d)\.|\.(?!\d)")
# Embedded conditions ("check whether ...") do not make the rule itself a question.
QUESTION = re.compile(r"[?\uff1f]|^(?:\u662f\u5426|\u80fd\u5426|\u53ef\u5426|\u5e94\u5426|\u8981\u4e0d\u8981)|[\u5417\u4e48]\s*$|"
                      r"^(?:should|could|would|can|does|do|is|are)\s+(?!not\b)", re.I)
# Match independent predicates before bare list items. A comma in an enumeration
# separates search terms without ending the governing prohibition (ADR-0071).
SPLIT = re.compile(
    r"\b(?:but|however)\b|\u4f46(?:\u662f)?|(?=\u800c\u975e|\u9664\u975e|\bexcept\b)|"
    r"[,\uff0c]\s*(?=\u4e0d|\u7981\u6b62|\u65e0\u6cd5|\u6ca1\u6709|\u5173\u95ed|\u53d6\u6d88|\u79fb\u9664|\u542f\u7528|\u5141\u8bb8|\u4ecd\u53ef|\u89e3\u9501|\u53ef\u4ee5|"
    r"\u89d2\u8272|\u4eba\u7269|\u82f1\u96c4|\u73a9\u5bb6|\u654c\u4eba|\u70ae\u5854|\u662f\u5426|\u80fd\u5426|\u8981\u4e0d\u8981|\u53d6\u5f97|\u83b7\u5f97|\u62ff\u5230|"
    r"(?:\u9ed8\u8ba4|\u521d\u59cb)(?:\u4e0d|\u7981\u6b62|\u5173\u95ed|\u7981\u7528|\u5141\u8bb8|\u5f00\u542f|\u542f\u7528)|"
    r"[^,\uff0c\u3002!?\uff01\uff1f\s]{1,12}(?:\u4e0d\u53ef\u7528|\u53ef\u7528|(?:\u9ed8\u8ba4|\u521d\u59cb|\u5df2)(?:\u5173\u95ed|\u5f00\u542f|\u7981\u7528|\u79fb\u9664|\u542f\u7528)|"
    r"(?:\u540e|\u65f6)\u624d?(?:\u53ef|\u80fd|\u5141\u8bb8|\u89e3\u9501|\u542f\u7528|\u5f00\u542f))|"
    r"(?:and\s+)?(?:never|no|not|remove|disable|allow|enable|after|should|can)\b|"
    r"(?:[a-z-]+ ){1,4}(?:is|are|was|were|can|cannot|has|have|will)\b|"
    r"(?P<item>(?:\u95ea\u907f|\u51b2\u523a|(?:dash|dodge)\b|(?:the|a|an) [\w-]+(?: [\w-]+)?)"
    r"(?=\s*(?:[,\uff0c\u3001\u548c\u6216\u53ca\u4e0e]|\b(?:and|or|nor)\b|$)))|"
    r"\u95ea\u907f|\u51b2\u523a|(?:dash|dodge|the|a|an)\b)|"
    r"(?P<join>(?:[,\uff0c]\s*|\s+)(?:and|or|nor)\s+|[\u548c\u6216\u53ca\u4e0e])", re.I)
EXCEPTION = re.compile(r"\u5982\u679c|\u53ef\u80fd|\u9664\u975e|\u4f8b\u5916|\u9664\u4e86|\u4f46|\u800c\u975e|\b(?:if|might|except|unless|but|however|instead)\b", re.I)
# Removal and cancellation can also be in-game actions on objects or queued orders.
NEGATIVE = re.compile(
    r"\b(?:never|cannot|can['\u2019]t|can not|not|no|disabled?|disallow\w*|forbid\w*|prevents?|"
    r"(?:doesn|don|won|isn|aren|shouldn|mustn|couldn|wouldn)['\u2019]t|unable to|unavailable|"
    r"prohibit(?:ed|s)?|denied|banned|(?:is|are|was|were|set to|turn(?:ed|s)?|switch(?:ed|es)?) off|"
    r"deactivated|except|(?<!until )remove(?:d|s)?(?!, (?:or|and)\b| (?:a |the )?"
    r"(?:debuffs?|status|obstacles?|items?|cards?|(?:surface |outer )?layers?)\b))\b|"
    r"\u7981\u6b62|\u4e0d\u80fd|\u65e0\u6cd5|\u4e0d\u5141\u8bb8|\u4e0d\u53ef|\u4e0d\u4f1a|\u4e0d\u518d|\u7981\u7528|\u6ca1\u6709|\u4e0d\u652f\u6301|\u4e0d\u5f97|\u800c\u975e|\u9664\u975e|"
    r"\u4e0d\u5177\u5907|\u4e0d\u5e94|\u4e0d\u51c6|\u672a\u89e3\u9501|\u5c1a\u672a\u5f00\u653e|\u672a\u5f00\u653e|\u4e0d\u5f00\u653e|\u672a(?:\u5f00\u542f|\u542f\u7528)|"
    r"(?<!\u91cd\u65b0)\u5173\u95ed(?!\u95e8|\u7a97\u53e3|\u9762\u677f|\u754c\u9762)|\u79fb\u9664(?!\u8d1f\u9762|\u51cf\u76ca|\u72b6\u6001|\u969c\u788d|\u5361\u724c|\u9053\u5177|\u961f\u9996|\u8868\u5c42|\u3001)|"
    r"(?<!\u80fd)(?<!\u53ef\u4ee5)\u53d6\u6d88(?!\u5728\u5efa|\u8ba2\u5355|\u751f\u4ea7|\u5efa\u9020|\u961f\u5217|\u4efb\u52a1|\u65bd\u6cd5|\u84c4\u529b|\u4ea4\u6613|\u64cd\u4f5c|\u653b\u51fb\u540e\u6447|\u5f53\u524d\u62db\u5f0f|\u89c4\u5219)|"
    r"\u4e0d(?:\u505a|\u542f\u7528|\u8fdb\u884c|\u81ea\u52a8|\u89e6\u53d1|\u4ea7\u751f|\u6d88\u8017|\u6263\u9664|\u9020\u6210|\u53d7|\u63d0\u4f9b|\u4f9d\u8d56|\u8981\u6c42|\u9700\u8981(?!\u6bcf\u6b21\u6309\u952e|\u624b\u52a8|\u9010\u6b21))|"
    r"\u4e0d(?:\u653b\u51fb|\u5c04\u51fb|\u5f00\u706b|\u79fb\u52a8|\u8df3\u8dc3|\u53ef\u7528|\u6263\u8840|\u6389\u8840)|\u65e0\u9700\u6d88\u8017", re.I)


@dataclass(frozen=True)
class Fragment:
    text: str
    span: tuple
    negated: bool
    question: bool
    qualified: bool


def fragment(text, start, end, question=False, qualified=False, inherited=False):
    raw = text[start:end]
    start += len(raw) - len(raw.lstrip())
    part = raw.strip()
    return Fragment(part, (start, start + len(part)), inherited or bool(NEGATIVE.search(part)),
                    question or bool(QUESTION.search(part)), qualified)


def sentences(text):
    start = 0
    for stop in END.finditer(text):
        yield start, stop.start(), '?' in stop.group() or '\uff1f' in stop.group()
        start = stop.end()
    if start < len(text):
        yield start, len(text), False


def split(text):
    parts = []
    for start, end, question in sentences(text):
        qualified = bool(EXCEPTION.search(text, start, end))
        inherited = False
        for boundary in SPLIT.finditer(text, start, end):
            # Within a negated list keep individual items searchable, including the last one.
            if boundary.lastgroup == 'join' and not inherited:
                continue
            part = fragment(text, start, boundary.start(), qualified=qualified, inherited=inherited)
            if part.text:
                parts.append(part)
            inherited = boundary.lastgroup in ('item', 'join') and part.negated
            start = boundary.end()
        if text[start:end].strip():
            parts.append(fragment(text, start, end, question, qualified, inherited))
    return parts
