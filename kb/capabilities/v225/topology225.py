"""Local, unadopted source and definition relationships. ADR-0040/0043/0044/0065."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("v224", "v223", "v222", "v221")]
from behavior224 import compare
from blocks222 import scan, detail, mask, related
from ranking221 import require, base
from budget219 import BLOCK
from atoms222 import tokens

CONSTRAINT = re.compile(r"\b(?:must not|never|cannot|can't|unless|except|forbidden|only if)\b|"
                        r"\u7981\u6b62|\u4e0d\u5f97|\u4e0d\u53ef|\u4e0d\u80fd|\u65e0\u6cd5|\u9664\u975e|\u4ec5\u5f53|\u4f8b\u5916", re.I)
EVENT = re.compile(r"\b(?:if|whenever|when|after|during|before|until|once|upon|every)\b|"
                   r"\u5982\u679c|\u5f53|\u4e4b\u540e|\u4ee5\u524d|\u6bcf[\u4e2a\u6b21\u79d2\u56de\u8f6e]|\u89e6\u53d1|\u8fbe\u5230|\u82e5|\u4e00\u65e6", re.I)
DELTA = re.compile(r"\b(?:gain|lose|drain|open|close|award|expire|change|reduce|return|start|"
                   r"heal|regenerate|restore|spend|unlock|reset|end|add|double|become|remove|"
                   r"receive|increase|decrease|move|consume|attack)s?\b|"
                   r"\u83b7\u5f97|\u53d8\u4e3a|\u6062\u590d|\u6d88\u8017|\u79fb\u52a8|\u6263\u9664|\u5f00\u542f|\u51cf\u5c11|\u589e\u52a0|\u7ffb\u500d|\u5f52\u96f6|\u91cd\u7f6e|\u7ed3\u675f|\u89e3\u9501|\u5931\u53bb|\u8d2d\u4e70", re.I)
PARAMETER = re.compile(r"(?:[:=\uff1a<>]|\u6bcf|\u4e0a\u9650|\u4e0b\u9650|\u9650\u65f6|\b(?:max|min|per|cost|limit)\b)"
                       r"[^\n.!?\u3002\uff01\uff1f|]{0,16}\d", re.I)
PLAIN_PERIOD = re.compile(
    r"(?:(?:each|every|per)\s+(?:\d+\s+)?(?:turn|round|second|minute|hour|day|tick|frame)s?"
    r"|repeatedly|\u6bcf(?:\u9694)?\s*\d*\s*(?:\u4e2a)?(?:\u56de\u5408|\u8f6e|\u79d2|\u5206\u949f|\u5c0f\u65f6|\u5929|\u5e27))"
    r"[.!?\u3002\uff01\uff1f]?", re.I)
CUES = (("N", CONSTRAINT), ("C", EVENT), ("E", DELTA), ("P", PARAMETER))
IGNORE = ("markup", "code", "heading", "header", "divider", "blank")


def key(*fields):
    return sha256(json.dumps(fields, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def inspect(text):
    """Second pass reads literal source only. No projection, eligibility or catalog inputs."""
    result = {}
    for n, q in enumerate(text.splitlines(), 1):
        result[n] = [dict(type=tag, start=m.start(), end=m.end())
                     for tag, rule in CUES for m in rule.finditer(q.strip())]
    return result


def projection(row):
    if row["kind"] in IGNORE:
        return "X"
    roles = {a["role"] for a in row["atoms"]}
    for tag, names in (("N", {"negative"}), ("E", {"effect"}), ("R", {"action"}),
                       ("C", {"condition", "trigger"})):
        if roles & names:
            return tag
    return "U"


def continuation(row, parent, previous, literal):
    # The old scan can have inherited a period across an exception. Resolve each
    # edge in source order using only the corrected predecessor and this line.
    row["link"], row["root"] = None, row["line"]
    row["cadence"] = [list(tokens(literal[h["start"]:])) for h in row["atoms"]
                      if h["role"] == "trigger" and h["value"] == "repeat"]
    if parent is None or not related(parent, row, previous, literal):
        return
    for item, text in ((parent, previous), (row, literal)):
        if BLOCK.search(" ".join(text.split())):
            return
        # related() compares only the prefix before a repeat trigger. Never drop
        # an additional constraint in the remainder of either sentence.
        if any(not PLAIN_PERIOD.fullmatch(text[h["start"]:])
               for h in item["atoms"] if h["role"] == "trigger" and h["value"] == "repeat"):
            return
    row["link"], row["root"] = parent["line"], parent["root"]
    row["cadence"] = row["cadence"] or parent["cadence"]


def ledger(raw, lang):
    text = raw.decode("utf-8-sig")
    original, _, rows = scan(text, lang)
    active = {r["line"]: r for r in original}
    offset = len(raw) - len(text.encode())
    parent, previous = None, ""
    for r in rows:
        start, end = r["raw"]
        line = text[start:end].encode()
        r["bytes"] = [offset, offset+len(line)]
        require(raw[slice(*r["bytes"])] == line, "unrecoverable source")
        offset += len(line)
        literal = text[r["start"]:r["end"]]
        continuation(r, parent, previous, literal)
        parent, previous = r, literal
        r["primary"] = projection(r)
        r["base"] = active.get(r["line"])
    require(offset == len(raw), "source tail lost")
    return rows


def reconcile(rows, evidence, generated):
    require(list(evidence) == list(range(1, len(rows)+1)), "audit incomplete")
    if generated:
        require(set(generated) == {"extract", "audit"} and
                generated["extract"].keys() == generated["audit"].keys() and
                all(type(n) is int and n in evidence and tag in tuple("RCENXU")
                    for branch in generated.values() for n, tag in branch.items()), "unaudited sample")
    for r in rows:
        n = r["line"]
        proposals = {name: items[n] for name, items in generated.items() if n in items}
        r["generated"] = proposals
        r["audit"] = evidence[n]
        independent = {a["type"] for a in evidence[n]}
        if r["primary"] == "X":
            status = "excluded"
        elif r["reason"] in ("language", "mixed", "length", "unsupported", "technical", "excluded") and not r["weight"]:
            status = "outside_scope"
        elif r["primary"] == "U":
            status = "audit_only" if independent else "unresolved"
        elif not independent:
            status = "primary_only"
        else:
            # The independent scan pools actions and state changes in its E bucket.
            coarse = "E" if r["primary"] == "R" else r["primary"]
            status = "overlap" if coarse in independent else "different_roles"
        r["status"] = status


def contexts(rows, text, *, setext=True):
    """Compute source scopes in a single stack, keeping retrieval plans unchanged."""
    stamps, headings = {}, []
    for r in rows:
        n = r["line"]
        literal = text[r["start"]:r["end"]]
        level, title = None, r["sha256"]
        if r["kind"] == "heading":
            atx = re.match(r"^(#{1,6})(?!#)", literal)
            html = re.match(r"^<h([1-6])>", literal, re.I)
            level = len(atx[1]) if atx else int(html[1]) if html else 7
        elif (setext and n > 1 and r["kind"] in ("prose", "markup")
              and rows[n-2]["kind"] in ("prose", "parameter") and re.fullmatch(r"=+|-+", literal)):
            level, title = (1 if literal[0] == "=" else 2), rows[n-2]["sha256"]
        if level:
            while headings and headings[-1][0] >= level:
                headings.pop()
            headings.append((level, title))
        context = [rows[i-1]["sha256"] if i else None for i in (r["header"], r["link"])]
        # Non-explicit subject changes also require rechecking the dependent occurrence.
        prev = rows[n-2]["sha256"] if n > 1 and rows[n-2]["kind"] != "blank" else None
        parent = stamps[str(r["link"])] if r["link"] else None
        stamps[str(n)] = key(headings, context, prev, parent, r["cadence"])
    return stamps


def links(rows, text, scope, document, revision):
    # Copy and move independent identity. Only exact text retains the same assertion.
    nodes, reverse, stamps = {}, defaultdict(list), contexts(rows, text)
    for r in rows:
        n = r["line"]
        literal = text[r["start"]:r["end"]]
        node = key(document, scope["lang"], literal) if r["kind"] not in IGNORE else None
        stamp = stamps[str(n)]
        occurrence = key(document, revision, r["bytes"])
        nodes[str(n)] = dict(occurrence=occurrence, assertion=node, context=stamp, parent=r["link"],
                             bytes=r["bytes"], literal=[r["start"], r["end"]], digest=r["sha256"],
                             kind=r["kind"], disposition=r["status"], projection=r["primary"],
                             atoms=r["atoms"], independent=r["audit"], generated=r["generated"],
                             reason=r["reason"])
        if node:
            reverse[node].append(str(n))
    return dict(document=document, source=revision, scope=scope, nodes=nodes, assertions=dict(reverse),
                offsets=dict(bytes="raw", literal="decoded", atoms="literal", independent="literal"),
                status="pending", exercise="maintenance_only", h2_eligible=False, adoption=None, implementation=None, runtime=None)


def revision_delta(before, after):
    require(before["document"] == after["document"] and
            before["scope"]["lang"] == after["scope"]["lang"], "unrelated revision")

    def states(graph):
        return {k: sorted(graph["nodes"][n]["context"] for n in ids)
                for k, ids in graph["assertions"].items()}

    old, new = states(before), states(after)
    unchanged = sorted(k for k in old.keys() & new.keys()
                       if old[k] == new[k] and before["scope"] == after["scope"])
    return dict(previous=before["source"], current=after["source"], retained=unchanged,
                recheck=sorted((old.keys() & new.keys()) - set(unchanged)),
                retired=sorted(old.keys()-new.keys()), introduced=sorted(new.keys()-old.keys()))


def proposals(graph, records, texts, raw, refs):
    """One read-only evidence graph. Unresolved and rejected blocks never receive adoption."""
    require(graph["source"] == sha256(raw).hexdigest(), "wrong revision")
    text = raw.decode("utf-8-sig")
    reverse = defaultdict(list)
    for n, final in records.items():
        node = graph["nodes"][n]
        require(sha256(raw[slice(*node["bytes"])]).hexdigest() == node["digest"]
                and len(set(final)) == len(final) == 30, "unbound claim")
        require(all(i in refs and i in texts for i in final), "unknown definition")
        if not node["assertion"]:
            require(node["kind"] in IGNORE, "missing source claim")
            node["query_only"] = list(final)
            continue
        q = text[slice(*node["literal"])]
        node["candidates"] = []
        for i in final:
            verdict = compare(q, texts[i])
            node["candidates"].append(dict(id=i, ref=refs[i], shared=verdict["shared"],
                                           conflicts=verdict["conflicts"]))
            reverse[i].append(n)
    graph["definitions"] = dict(reverse)
    return graph
