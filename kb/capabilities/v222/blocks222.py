"""Literal source ledger and diversity under the original line budget. ADR-0043/0044/0065."""
from hashlib import sha256
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v221"))
from ranking221 import base, weight, HEADER, INLINE, require
from atoms222 import atoms, tokens, features, shingles, overlap

LIST = re.compile(r"^(?:[-*+]|\d+[.)\u3001])\s+")
CONFIG = re.compile(r"^[\w .\x60-]{1,48}\s*[:=\uff1a]\s*\S")
CONTINUE = re.compile(r"^(?:then\b|and then\b|thereafter\b|\u63a5\u7740|\u968f\u540e|\u7136\u540e)", re.I)
CUT = re.compile(r"\b(?:but|except|otherwise|instead|unless|however)\b|\u4f46|\u9664\u5916|\u5426\u5219|\u4f8b\u5916|\u800c\u975e", re.I)


def shape(q, reason, following):
    if not q:
        return "blank"
    if reason == "code":
        return "code"
    if HEADER.match(q):
        return "heading"
    if "|" in q:
        if base.divider(q):
            return "divider"
        if base.divider(following):
            return "header"
        return "table"
    if LIST.match(q):
        return "list"
    return "parameter" if CONFIG.match(q) else "prose"


def mask(q):
    for pattern in (INLINE, base.CODE):
        q = pattern.sub(lambda m: " " * len(m[0]), q)
    return q


RECOVERY = re.compile(r"(?:(?:recover|restore|heal|gain)s?|\u6062\u590d|\u589e\u52a0|\u56de\u590d|\u6cbb\u7597)", re.I)


def predicate(q, h):
    """Use a narrow equivalence, not the coarse retrieval class."""
    word = q[h["start"]:h["end"]]
    if RECOVERY.fullmatch(word):
        return "/recovery"
    return "/" + word.casefold()


def qualifiers(text, row):
    """Only the continuation marker, known predicate and explicit cadence may differ."""
    end = next((h["start"] for h in row["atoms"] if h["role"] == "trigger"
                and h["value"] == "repeat"), len(text))
    parts = list(text[:end])
    for h in row["atoms"]:
        if h["role"] in ("action", "effect") and h["end"] <= end:
            parts[h["start"]:h["end"]] = " " * (h["end"] - h["start"])
    return tokens(CONTINUE.sub("", "".join(parts)))


def related(previous, current, left, right):
    """A visible continuation may point back, but never changes the search literal."""
    if (previous["kind"] != "prose" or current["kind"] != "prose"
            or not previous["weight"] or not current["weight"] or not CONTINUE.match(right)
            or CUT.search(left) or CUT.search(right)):
        return False
    a, b = features(previous["atoms"]), features(current["atoms"])
    if any(x.startswith(("condition/", "negative/", "trigger/if")) for x in a | b):
        return False
    for role in ("object/", "actor/", "scope/"):
        lhs, rhs = [{x for x in row if x.startswith(role)} for row in (a, b)]
        if lhs != rhs or len(lhs) > 1 or (not lhs and role in ("actor/", "object/")):
            return False
    predicates = [[predicate(q, h) for h in row["atoms"] if h["role"] in ("action", "effect")]
                  for row, q in ((previous, left), (current, right))]
    if len(predicates[0]) != 1 or predicates[0] != predicates[1]:
        return False
    if previous["cadence"] and current["cadence"] and previous["cadence"] != current["cadence"]:
        return False
    quantities = [[v for v in tokens(s) if v == "%" or re.fullmatch(r"[+-]?\d+(?:\.\d+)?", v)]
                  for s in (left, right)]
    return quantities[0] == quantities[1] and qualifiers(left, previous) == qualifiers(right, current)


def scan(text, lang):
    """Offset intervals partition the entire decoded document, including line endings."""
    original, reasons = base.pick(text, lang)
    raw = text.splitlines(keepends=True)
    hidden = False
    rows, heading, header, offset, prev = [], None, None, 0, ""
    for n, (line, reason) in enumerate(zip(raw, reasons, strict=True), 1):
        q = line.strip()
        start = offset + len(line) - len(line.lstrip())
        kind = shape(q, reason, raw[n] if n < len(raw) else "")
        if reason != "code" and (hidden or "<!--" in q):
            cursor = 0
            while (pos := q.find("-->" if hidden else "<!--", cursor)) >= 0:
                cursor = pos + (3 if hidden else 4)
                hidden = not hidden
            kind = "markup"
        if reason == "markup" and kind not in ("blank", "header", "divider", "heading"):
            kind = "markup"
        visible = kind not in ("blank", "markup", "heading", "header", "divider", "code")
        if kind == "heading":
            heading = n
        if kind == "header":
            header = n
        elif kind not in ("divider", "table"):
            header = None
        rating = weight(q, lang, reason) if visible else 0
        # Run a cheap independent pass even on eligible, weak and overflow lines.
        inspect = visible and reason not in ("language", "mixed", "unsupported", "length", "excluded")
        prose = mask(q) if inspect or rating else ""
        hits = atoms(prose)
        roles = {h["role"] for h in hits}
        strong = bool(roles & {"action", "effect"} and roles & {"trigger", "object", "condition"})
        if not rating and reason == "weak" and strong and prose == q and not re.match(r"^return\b", q, re.I):
            rating = 2
        row = dict(line=n, raw=[offset, offset+len(line)], start=start, end=start+len(q),
                   sha256=sha256(line.encode()).hexdigest(), kind=kind, heading=heading,
                   header=header if kind == "table" else None, atoms=hits, strong=strong,
                   weight=rating, reason=reason, link=None)
        row["cadence"] = [list(tokens(q[h["start"]:])) for h in hits
                          if h["role"] == "trigger" and h["value"] == "repeat"]
        if rows and related(rows[-1], row, prev, q):
            row["link"] = n-1
            row["cadence"] = row["cadence"] or rows[-1]["cadence"]
        row["root"] = rows[-1]["root"] if row["link"] else n
        rows.append(row)
        offset += len(line)
        prev = q
    require(offset == len(text), "incomplete manuscript")
    return original, reasons, rows


def detail(row):
    return {k: row[k] for k in ("line", "start", "end", "weight")}


def quality(row):
    roles = {h["role"] for h in row["atoms"]}
    explicit = row["kind"] in ("table", "parameter") and bool(roles & {"effect", "condition", "action"})
    return row["weight"] + 1.5 * row["strong"] + .5 * explicit + .25 * min(4, len(roles))


def identity(text, row):
    literal = text[row["start"]:row["end"]]
    # Ellipses can inherit different timing from their own local chain.
    inherited = ()
    if row["link"] and row["cadence"] and not any(
            h["role"] == "trigger" and h["value"] == "repeat" for h in row["atoms"]):
        inherited = ("/cadence", *(word for phrase in row["cadence"] for word in phrase))
    prefix = LIST.match(literal)
    body = prefix.end() if prefix else 0
    hits = row["atoms"]
    # Only collapse the verb of an explicitly bound statement. Keep each
    # qualifier, timing expression, comparison, actor and numeric argument.
    verbs = [h for h in hits if h["role"] in ("action", "effect")]
    if len(verbs) == 1 and all(sum(h["role"] == role for h in hits) == 1
                               for role in ("actor", "object")):
        h = verbs[0]
        return (*tokens(literal[body:h["start"]]), predicate(literal, h),
                *tokens(literal[h["end"]:]), *inherited)
    return tokens(literal[body:]) + inherited


def diverse(text, rows):
    remaining, seen = {}, {}
    for r in rows:
        if not r["weight"]:
            continue
        seq = identity(text, r)
        if not seq:
            continue
        if seq in seen:
            r["duplicate_of"] = seen[seq]
            r["root"] = rows[seen[seq]-1]["root"]
            continue
        if r["link"]:
            r["root"] = rows[r["link"]-1]["root"]
        seen[seq] = r["line"]
        remaining[r["line"]] = (r, shingles(seq), quality(r))
    chosen, used = [], set()
    similarity = {i: 0.0 for i in remaining}
    while remaining and len(chosen) < base.LINES:
        def priority(i):
            r, _, score = remaining[i]
            return score - 4 * similarity[i] + .75 * (r["heading"] not in used), -i

        best = max(remaining, key=priority)
        row, grams, _ = remaining.pop(best)
        chosen.append(row)
        used.add(row["heading"])
        for i, (_, candidate, _) in remaining.items():
            similarity[i] = max(similarity[i], overlap(grams, candidate))
    return chosen


def plan_for(rows, picked):
    selected = {r["line"] for r in picked}
    reasons = ["selected" if r["line"] in selected else
               "duplicate" if "duplicate_of" in r else "budget" if r["weight"] else
               "filtered" if r["reason"] in ("selected", "budget") else r["reason"] for r in rows]
    require(len(selected) == len(picked) == reasons.count("selected") <= base.LINES, "invalid slots")
    return [detail(r) for r in rows if r["line"] in selected], reasons


def partition(text, lang):
    original, reasons, rows = scan(text, lang)
    chosen = diverse(text, rows)
    return rows, {"line": (original, reasons), "diverse": plan_for(rows, chosen)}, chosen
