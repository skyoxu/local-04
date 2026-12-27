"""Bounded corroboration of player actions, objects and outcomes. ADR-0062."""
import re
from collections import defaultdict, deque

if __package__:
    from . import document_passages as dp
    from .semantic import pattern, NEG
    from .context_evidence import NONPLAY
    from .passage_layout import PRIMARY
else:
    import document_passages as dp
    from semantic import pattern, NEG
    from context_evidence import NONPLAY
    from passage_layout import PRIMARY


MAX_SPAN = 480
MAX_ROWS = 5
GAP = re.compile(r"(?:\r?\n[ \t]*){2,}")
BREAK = re.compile(r"(?i)\b(?:instead|unrelated|by contrast|for example|separate feature|"
                   r"skip (?:this |the |the next )?(?:step|action|task)|alternative design|discarded|future plans?)\b|另外一个|其他方案|仅举例|仅示意|"
                   r"与此无关|另一玩法|例如|反例|放弃方案|备选|不考虑")
FLOW = re.compile(r"^([\x60~]{3})(?:text|plain|plaintext)?\s*$",re.I)
ARROW = re.compile(r"(?:→|->|⇒|➜|⟶)")
NARRATIVE = re.compile(r"^[\w \t，、,.。%+％\-\u2192\u21d2\u279c\u27f6>]+$")
SITE = re.compile(r"(?i)\bfixed (?:slot|position|site|pad|location)|pre[- ]?placed\b|"
                  r"固定(?:位置|地块|槽位|格子)|无需选址|不可移动")
SKIP = (dp.DISMISS,dp.UNSET,NONPLAY,BREAK,NEG)


def blocks(source,clean):
    """Yield a single uninterrupted paragraph, table or safe plain-language flow at a time."""
    current, fence, eligible = 0,None,False
    last,group,kind = 0,0,None
    for a,b,grade,head in dp.lines(source):
        row = source[a:b].strip()
        if head:
            current = grade
            group += 1
            continue
        if row.startswith(("\x60\x60\x60","~~~")):
            group += 1
            if fence:
                if row[:3]==fence:
                    fence,eligible = None,False
            else:
                fence = row[:3]
                eligible = bool(current>=2 and FLOW.fullmatch(row))
            continue
        if fence:
            # An entire row must be a plain flow. Never pass this to the legacy recognizers.
            if (not eligible or len(row)>MAX_SPAN or not NARRATIVE.fullmatch(row)
                    or len(ARROW.findall(row))<2 or "_" in row):
                continue
            grade = current
            value,style = source[a:b],"flow"
        elif grade<0 or not clean[a:b].strip():
            group += 1
            continue
        else:
            value = clean[a:b]
            style = "table" if value.count("|")>=2 else "prose"
        raw = source[a:b].translate(dp.ASCII)
        stop = min((m.start() for rx in SKIP if (m:=rx.search(raw))),default=len(raw))
        if stop<len(raw):
            # Keep complete affirmative sentences preceding a separate negative one.
            cut = max((p.end() for p in re.finditer(r"[.!?。！？]",raw[:stop])),default=0)
            if not cut:
                group += 1
                continue
            value,b = value[:cut],a+cut
        if kind!=style or GAP.search(source,last,a) or style=="flow":
            group += 1
        last,kind = b,style
        strength = max(grade,4 if PRIMARY.search(value) else 0)
        for start in range(a,b,320):
            end = min(b,start+MAX_SPAN)
            yield group,start,end,strength,style,value[start-a:end-a].translate(dp.ASCII)
            if end==b:
                break
        if stop<len(raw):
            group += 1


class Sequences:
    def __init__(self,rules):
        self.rules = rules
        self.words = defaultdict(dict)
        self.searchers = []
        for index,rule in enumerate(rules):
            self.searchers.append([(name,pattern(tuple(v))) for name,v in rule["slots"]])
            for axis,(_,words) in enumerate(rule["slots"]):
                for word in words:
                    for token in dp.forms(word):
                        entries = self.words[token]
                        entries[index] = entries.get(index,0) | (1<<axis)

    def tokens(self,text):
        found = {}
        for token in dp.WORD.finditer(text):
            for idx,bits in self.words.get(token[0],{}).items():
                found[idx] = found.get(idx,0) | bits
        return found

    def proof(self,idx,text,fragment,start):
        slots = []
        occupied = []
        # Allocate rare terms first so an inflection cannot consume a unique noun.
        options = [(label,list(rx.finditer(fragment))) for label,rx in self.searchers[idx]]
        for label,matches in sorted(options,key=lambda x:len(x[1])):
            hit = next((m for m in matches
                        if all(m.end()<=a or m.start()>=b for a,b in occupied)),None)
            if not hit:
                return
            occupied.append(hit.span())
            a,b = start+hit.start(),start+hit.end()
            slots.append(dict(slot=label,term=text[a:b],offset=a,section="original"))
        return sorted(slots,key=lambda e:e["offset"])

    def detect(self,rows,text):
        bits = {}
        for i in range(len(rows)-1,-1,-1):
            a,b = rows[i][1],rows[-1][2]
            if b-a>MAX_SPAN or (i<len(rows)-1 and rows[i][2]>rows[i+1][1]):
                break
            for idx,value in rows[i][-1].items():
                bits[idx] = bits.get(idx,0) | value
            for idx,n in bits.items():
                rule = self.rules[idx]
                if n!=(1<<len(rule["slots"]))-1:
                    continue
                segment = rows[i:]
                fragment = ""
                for row in segment:
                    fragment += " "*(row[1]-a-len(fragment))+row[5]
                evidence = self.proof(idx,text,fragment,a)
                if not evidence:
                    continue
                offsets = [e["offset"] for e in evidence]
                if min(offsets)>=rows[i][2] or max(offsets)<rows[-1][1]:
                    continue
                # A linking row must repeat the object of this same transaction.
                if any(not any(lo<=p<hi for p in offsets) and
                       not any(e["slot"] in ("material","budget","goods","subject")
                               and e["term"].lower() in prose for e in evidence)
                       for _,lo,hi,_,_,prose,_ in segment):
                    continue
                if rule["key"]=="grid_place" and not rule.get("review_only") and SITE.search(fragment):
                    continue
                weight = 7+max(r[3] for r in segment)+int(len(evidence)>=4)
                yield rule,dict(start=a,end=b,weight=weight,score=weight,evidence=evidence,
                    linked=len(segment)>1,lines=len(segment),mode=rows[i][4],chain=rule["id"])

    def scan(self,text,source,clean):
        active = deque(maxlen=MAX_ROWS)
        found,review = {},{}
        for row in blocks(source,clean):
            if active and row[0]!=active[-1][0]:
                active.clear()
            active.append((*row,self.tokens(row[5])))
            if not active[-1][-1]:
                continue
            for rule,hit in self.detect(list(active),text):
                dst,key = (review,rule["id"]) if rule.get("review_only") else (found,rule["key"])
                prior = dst.get(key)
                if not prior or hit["weight"]>prior["weight"]:
                    dst[key] = dict(hit,guide=rule["guide"])
        return found,review
