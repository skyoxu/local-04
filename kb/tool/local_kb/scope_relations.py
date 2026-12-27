"""Additional evidence windows for short-lived gains and explicit branches. ADR-0064."""
import re

if __package__:
    from .role_evidence import Relations, NOT_ACTION
    from .chain_evidence import blocks, dp, SKIP
else:
    from role_evidence import Relations, NOT_ACTION
    from chain_evidence import blocks, dp, SKIP


BRANCH = re.compile(r"^\s*([a-z])\.\s+",re.I)
TEMP = re.compile(r"(?i)(?:,\s*but\s+(?:(?:these|they|those) are |it is )?)?"
                  r"(?:not permanent\b|\u4e0d\u4f1a\u4fdd\u7559)")
TYPE = re.compile(r"(?i)\b(?:type|types|typing|keypress|keystrokes?)\b|\u8f93\u5165|\u952e\u5165|\u6572\u51fb|\u6253\u5b57")
AMBIENT = re.compile(r"(?i)\b(?:wallpaper|portrait|loading screen|background art|cosmetic|"
                     r"intro cinematic|screenshot|flavor text|mockup)\b|\u5ba3\u4f20\u56fe|\u58c1\u7eb8|\u5f00\u573a\u52a8\u753b|\u6982\u5ff5\u56fe|\u793a\u4f8b\u6587\u672c")
ACCOUNT = re.compile(r"(?i)\b(?:account|login|username|password|chat box)\b|\u7528\u6237\u540d|\u767b\u5f55|\u5bc6\u7801|\u804a\u5929\u6846")


def windows(source,clean):
    """A/B choices must be adjacent plain arrow rows in one recognized gameplay fence."""
    prior = None
    for row in blocks(source,clean):
        if row[4]!="flow":
            prior = None
            continue
        label = BRANCH.match(row[5])
        if label and prior and ord(label[1])==ord(prior[0])+1:
            gap = source[prior[1][2]:row[1]]
            if gap.strip()=="" and gap.count("\n")==1:
                yield "bank_or_push",[prior[1],row]
        prior = (label[1],row) if label else None
    if not TEMP.search(clean):
        return
    for a,b,grade,head in dp.lines(source):
        if head or grade<0 or b-a>480:
            continue
        body = clean[a:b].translate(dp.ASCII)
        mark = TEMP.search(body)
        if not mark:
            continue
        # Only the permanence is negated. All other exclusions still apply.
        raw = source[a:b].translate(dp.ASCII)
        if any(rx.search(TEMP.sub("",raw)) for rx in SKIP) or NOT_ACTION.search(raw):
            continue
        body = re.sub(r"\bbut\b", "   ",body[:mark.end()])+body[mark.end():]
        yield "temporary_power",[(0,a,b,grade,"prose",body)]


class Actions(Relations):
    def detect(self,rows,text):
        for rule,hit in super().detect(rows,text):
            body = text[hit["start"]:hit["end"]]
            if rule["id"] in self.additions:
                if AMBIENT.search(body):
                    continue
                if rule["id"]=="key_accuracy" and (not TYPE.search(body) or ACCOUNT.search(body)):
                    continue
            yield rule,hit

    def __init__(self,rules,additions):
        super().__init__(rules)
        self.additions = set(additions)

    def scan(self,text,source,clean):
        matches,review = super().scan(text,source,clean)
        neutral = None
        for target,rows in windows(source,clean):
            series = [(*row,self.tokens(row[5])) for row in rows]
            candidate = text
            if target=="temporary_power":
                if neutral is None:
                    neutral = TEMP.sub(lambda m:re.sub(r"(?i)\bbut\b","   ",m[0]),text)
                candidate = neutral
            for rule,hit in self.detect(series,candidate):
                if rule["id"]==target and hit["lines"]==len(series):
                    matches.setdefault(rule["key"],dict(hit,guide=rule["guide"]))
        return matches,review
