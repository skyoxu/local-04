"""Extract version and mode boundaries without moving source offsets. ADR-0064."""
import re


ASCII = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ","abcdefghijklmnopqrstuvwxyz")
HEADER = re.compile(r"^ {0,3}(#{1,6})\s+(.+)")
PLAN = re.compile(r"(?i)\b(?:future (?:plans?|vision|features?|releases?|work|scope|expansion|updates?)|"
                  r"long[ -]term (?:vision|goals?)|out of scope|stretch goals?|post[ -]launch)\b|"
                  r"\u8fdc\u671f(?:\u529f\u80fd|\u89c4\u5212|\u76ee\u6807|\u8ba1\u5212)|\u540e\u7eed(?:\u5b9e\u73b0|\u89c4\u5212|\u7248\u672c)|\u672a\u6765(?:\u89c4\u5212|\u7248\u672c|\u5c55\u671b)|\u6682\u4e0d\u5b9e\u73b0")
OPT = re.compile(r"(?i)(?:\b(?:optional|future|planned|deferred|post[ -]launch|later|no|without|"
                 r"not (?:supporting|implementing|including)|out of scope)\b|\u8fdc\u671f|\u672a\u6765|\u6682\u4e0d|\u4e0d\u505a|"
                 r"\u4e0d\u542b|\u4e0d\u652f\u6301|\u4e0d\u8003\u8651|\u4e0d\u63d0\u4f9b|\u9884\u7559|\u6682\u7f13|\u672a\u8ba1\u5212|\u53ef\u9009|\u5c1a\u672a|\u4e0d\u5b9e\u73b0)"
                 r"[\s:*\uff08(/\uff1a-]*(?:\u652f\u6301|\u5b9e\u73b0|\u52a0\u5165|\u63d0\u4f9b|\u542f\u7528|\u589e\u52a0|\u529f\u80fd|\u7248\u672c|\u89c4\u5212|\u8ba1\u5212|\u62d3\u5c55|\u9884\u7559|"
                 r"support for|add|implement|feature|support)?[\s:*\uff08(/\uff1a-]*$")
AFTER = re.compile(r"(?i)^[\s:\uff08(*|\uff1a/-]*(?:[^()\uff08\uff09\n|]{1,18}[)\uff09][ *|]*)?"
                   r"(?:\u7ec6\u5316\u8bbe\u8ba1[\uff08(]|\u8bbe\u8ba1[\uff08(])?(?:(?:is|are) )?(?:optional\b|future\b|deferred\b|post[ -]launch\b|"
                   r"out of scope\b|not (?:implemented|planned|supported|required)\b|"
                   r"\u8fdc\u671f|\u672a\u6765|\u9884\u7559|\u6682\u7f13|\u672a\u5b9e\u73b0|\u53ef\u9009|\u6682\u4e0d|\u540e\u7eed\u7248\u672c)")
ACTIVE = re.compile(r"(?i)\b(?:currently (?:supports?|available)|now available|mandatory|"
                    r"required (?:now|today|for (?:play|launch))|current (?:release|version|scope))\b|"
                    r"\u5fc5\u987b|\u5f3a\u5236|\u5fc5\u9700|\u5f53\u524d(?:\u7248\u672c|\u5df2\u652f\u6301)|\u73b0\u5df2|\u672c\u7248\u5df2|\u9996\u53d1\u652f\u6301")
LOCAL = re.compile(r"(?i)\b(?:single[ -]player (?:mode|campaign|gameplay|practice|tactical|game)|"
                   r"offline (?:mode|campaign|play|battles?|ai|practice)|play offline)\b|"
                   r"\u5355\u673a(?:\u81ea\u7531|\u6e38\u73a9|\u6e38\u620f|\u73a9\u6cd5|\u6a21\u5f0f|\u6218\u5f79|\u7ec3\u4e60|\u7248\u53ef\u73a9)|\u79bb\u7ebf(?:\u6e38\u73a9|\u6a21\u5f0f|\u73a9\u6cd5)|"
                   r"(?:\u53ef|\u5141\u8bb8)(?:\u4ee5)?(?:\u8fdb\u884c|\u8fdb\u5165)?\u5355\u673a|\u72ec\u81ea(?:\u8fdb\u884c)?\u63a2\u7d22")
REMOTE = re.compile(r"(?i)\b(?:online|networked|multiplayer|co[- ]?op|pvp)(?:\b|_)|"
                    r"\u591a\u4eba\u8054\u673a|\u8054\u673a\u540c\u6b65|\u591a\u4eba\u5728\u7ebf|\u5728\u7ebf\u591a\u4eba|\u5171\u540c\u8054\u673a|\u5408\u4f5c\u6a21\u5f0f|\u4e71\u6597\u6a21\u5f0f|\u8054\u673a\u6a21\u5f0f|\u7ec4\u961f\u6a21\u5f0f")
NEGATIVE = re.compile(r"(?i)(?:\b(?:no|without|not supporting|(?:do|does|will) not support|"
                      r"(?:doesn't|won't) support|never supports?|exclude|not implementing)\b|"
                      r"\u4e0d\u652f\u6301|\u4e0d\u9700\u8981|\u4e0d\u5305\u542b|\u4e0d\u542b|\u4e0d\u63d0\u4f9b|\u4e0d\u5141\u8bb8|\u4e0d\u53ef|\u65e0\u6cd5|\u4e0d\u80fd|\u4e0d\u5b9e\u73b0|\u7981\u6b62|\u6ca1\u6709)"
                      r"[\s:\uff08(*\uff1a-]*(?:\u4f7f\u7528|\u8fdb\u884c|\u8fdb\u5165|\u5f00\u542f|\u652f\u6301|\u542f\u7528|any |an? )?[\s*]*$")
EXCLUDED = re.compile(r"(?i)^\W*(?:(?:is|are) )?(?:not (?:supported|implemented|required)|"
                      r"unavailable|disabled|\u4e0d\u53ef\u7528|\u4e0d\u652f\u6301|\u4e0d\u5f00\u653e|\u672a\u5b9e\u73b0)")
OPTIONAL = re.compile(r"(?i)optional|\u53ef\u9009")
RESERVED = re.compile(r"\u4fbf\u4e8e|\u4ee5\u4fbf|\u5229\u4e8e|\u9884\u7559|\u4e3a\u5c06\u6765|\u4e3a\u540e\u7eed")
STOP = re.compile(r"[\uff0c\u3002\uff01\uff1f\uff1b,\n;!?]|\.(?:\s|$)")


def vocabulary(data):
    terms = {s:key for key,words in data["rules"]["missing"].items() for s in words}
    choices = [r"(?<![a-z0-9_])"+re.escape(s)+r"(?![a-z0-9_])" if s.isascii()
               else re.escape(s) for s in terms]
    return re.compile("|".join(choices),re.I|re.ASCII),terms


LIST = re.compile(r"(?i)(?:^|[.;\u3002\uff1b])\s*[-*> ]*(?:(?:excluded|unsupported)(?: (?:features|items))?|"
                  r"not included|out of scope|\u4e0d\u5305\u542b|\u4e0d\u5305\u62ec|\u6392\u9664(?:\u9879|\u529f\u80fd)?|\u4e0d\u652f\u6301|\u4e0d\u505a|\u8303\u56f4\u5916)"
                  r"[* \t]*[:\uff1a][^.;\u3002\uff1b\n!?\uff01\uff1f]*$")
BREAK = re.compile(r"(?i)\b(?:but|except|however|included|include|supports?|available|enabled|"
                   r"requires?|required|currently|instead)\b|\u4f46\u662f|\u4f46|\u4f8b\u5916|\u5df2\u652f\u6301|\u4ecd\u9700|\u53e6\u5916|\u53ef\u7528|\u542f\u7528")


def disposition(before,after,planned,key):
    left = STOP.split(before)[-1]
    right = STOP.split(after)[0]
    if NEGATIVE.search(left) or EXCLUDED.search(right):
        return "excluded"
    if ACTIVE.search(left+" "+right) or re.match(r"(?i)^\W*(?:is )?required\b",right):
        return "current"
    inventory = LIST.search(before)
    if inventory and not BREAK.search(re.split(r"[:\uff1a]",inventory[0],maxsplit=1)[1]) and not BREAK.search(right):
        return "excluded"
    if planned:
        return planned
    if OPT.search(left) or AFTER.search(right):
        return "optional" if OPTIONAL.search(left+right) else "deferred"
    if key=="network_authority" and RESERVED.search(left) and not ACTIVE.search(right):
        return "reserved"
    return "current"


def records(text,pattern,terms):
    stack = []
    for line in re.finditer(r"[^\r\n]+",text):
        row,start = line[0],line.start()
        title = HEADER.match(row)
        if title:
            depth,name = len(title[1]),title[2]
            while stack and stack[-1][0]>=depth:
                stack.pop()
            planned = stack[-1][1] if stack else None
            if PLAN.search(name):
                planned = "planned"
            elif re.search(r"(?i)\boptional (?:features?|modes?)\b|\u53ef\u9009(?:\u529f\u80fd|\u6a21\u5f0f)",name):
                planned = "optional"
            if ACTIVE.search(name):
                planned = False
            stack.append((depth,planned,bool(REMOTE.search(name) or
                          (stack and stack[-1][2] and not LOCAL.search(name)))))
        planned = stack[-1][1] if stack else None
        local = False
        for hit in LOCAL.finditer(row):
            if disposition(row[max(0,hit.start()-56):hit.start()],row[hit.end():hit.end()+48],
                           planned,"local")=="current":
                local = True
                break
        requirements = []
        for hit in pattern.finditer(row):
            key = terms[hit[0].translate(ASCII)]
            kind = disposition(row[max(0,hit.start()-256):hit.start()],row[hit.end():hit.end()+56],
                               planned,key)
            requirements.append(dict(start=start+hit.start(),end=start+hit.end(),key=key,kind=kind))
        remote = bool((stack and stack[-1][2]) or REMOTE.search(row))
        if requirements or local or remote or planned:
            yield start,line.end(),local,remote,planned,requirements


def blank(text,spans):
    if not spans:
        return text
    parts,last = [],0
    for entry in spans:
        a,b = entry["start"],entry["end"]
        parts.extend((text[last:a]," "*(b-a)))
        last = b
    parts.append(text[last:])
    return "".join(parts)


def partition(text,raw,matcher):
    rows = list(records(raw,*matcher))
    reqs = [item for *_,items in rows for item in items]
    local = [dict(start=a,end=b) for a,b,is_local,*_ in rows if is_local]
    active = sorted({item["key"] for item in reqs if item["kind"]=="current"})
    split = bool(local and active==["network_authority"])
    masks = []
    for a,b,_,online,planned,items in rows:
        if split and online:
            masks.append(dict(start=a,end=b,reason="remote_mode"))
        elif planned and not any(x["kind"]=="current" for x in items):
            masks.append(dict(start=a,end=b,reason=planned+"_section"))
        else:
            for x in items:
                if x["kind"]!="current" or split:
                    masks.append(dict(start=x["start"],end=x["end"],reason=x["kind"]+"_constraint"))
    return blank(text,masks),dict(view="offline" if split else "whole",current=active,
                                  local=local,requirements=reqs,masked=masks)
