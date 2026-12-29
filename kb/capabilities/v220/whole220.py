"""Read intact UTF-8 manuscripts into a same-language shortlist. ADR-0040/0044/0065."""
import argparse
from collections import defaultdict, Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v219"))
from budget219 import Index, require, search
from context218 import GAME, CONDITION, EFFECT, plan, base

MAX_BYTES = 2_000_000
LINES = 24
FENCE = re.compile(r"^(?:(?:[-+*]|[0-9]{1,9}[.)])[ \t]+)?(\x60{3,}|~{3,})")
MARKUP = re.compile(r"^(?:#|>|!\[|<!--|https?://|<[/!a-zA-Z]|={2,}|[\x60~]{3})")


def read_file(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "oversize manuscript")
    text = raw.decode("utf-8-sig")
    require("\x00" not in text and text.strip(), "invalid manuscript")
    return text, sha256(raw).hexdigest()


# Hide inline code, file paths and qualified identifiers while testing for
# independent natural-language action signals. Never submit a rewritten line.
CODE = re.compile(r"\x60+[\w./:\\()#-]+\x60+|(?:[\w.-]+[/\\])+(?:[\w.-]+[.][\w-]+)?(?![\w.-])"
                  r"|[A-Za-z_]\w*(?:[._:]\w+)+", re.ASCII)


def classify(q, lang):
    if not q or MARKUP.match(q):
        return "markup", 0
    if len(q) > 1024:
        return "length", 0
    if bool(base.HAN.search(q)) != (lang == "zh") or not re.search(r"[A-Za-z\u3400-\u9fff]", q):
        return "language", 0
    prose = CODE.sub(" ", q)
    if prose != q and not any(p.search(prose) for p in (GAME, EFFECT, CONDITION)):
        return "technical", 0
    if lang == "zh" and len(re.findall("[A-Za-z]+", q)) > sum(1 for ch in q if base.HAN.fullmatch(ch)):
        return "mixed", 0
    try:
        reason, _ = plan(q, lang, "local")
    except ValueError:
        return "unsupported", 0
    if reason:
        return "excluded", 0
    # Reserve a bounded context below the local encoder's token budget.
    # The encoder itself rejects overflow, it never supplies a clipped result.
    if len(q) > 420:
        return "length", 0
    actions = {m[0].casefold() for m in GAME.finditer(prose)}
    effect = int(bool(EFFECT.search(prose)))
    conditional = int(bool(CONDITION.search(prose)))
    if not (actions or effect or conditional):
        return "weak", 0
    return "budget", min(3, len(actions)) + effect + conditional


def divider(line):
    cells = line.strip().strip("|").split("|")
    return len(cells) >= 2 and all(re.fullmatch(r"\s*:?-+:?\s*", v) for v in cells)


def pick(text, lang):
    require(lang in ("zh", "en"), "invalid language")
    # Account for every line, including boilerplate, long lines and the end
    # of the file. Never concatenate two lines or index a shortened prefix.
    raw = text.splitlines(keepends=True)
    candidates, reasons = [], []
    fence = ""
    comment = False
    offset = 0
    matching = False
    for number, original in enumerate(raw, 1):
        query = original.strip()
        start = offset + len(original) - len(original.lstrip())
        offset += len(original)
        marker = FENCE.match(query)
        if fence:
            if query.startswith(fence) and not query.strip(fence[0]):
                fence = ""
            reasons.append("code")
            continue
        if comment or "<!--" in query:
            # A line with hidden text cannot be submitted as a literal passage.
            cursor = 0
            while cursor < len(query):
                token = "-->" if comment else "<!--"
                pos = query.find(token, cursor)
                if pos < 0:
                    break
                comment = not comment
                cursor = pos + len(token)
            reasons.append("markup")
            continue
        if marker and not (marker[1][0] == "\x60" and "\x60" in query[marker.end():]):
            fence = marker[1]
            reasons.append("code")
            continue
        if lang == "zh":
            matching |= bool(base.HAN.search(query))
        else:
            matching |= bool(re.search("[a-zA-Z]", query)) and not base.HAN.search(query)
        if "|" in query and (divider(query) or (number < len(raw) and divider(raw[number]))):
            reasons.append("markup")
            continue
        reason, score = classify(query, lang)
        reasons.append(reason)
        if score:
            candidates.append(dict(line=number, start=start, end=start+len(query), weight=score))
    require(matching, "no text in the requested language")
    # Allocate one strong candidate per occupied slice of the entire file;
    # give remaining slots to the highest ranked unused lines.
    ordered = sorted(candidates, key=lambda row: -row["weight"])
    chosen = {}
    for row in ordered:
        chosen.setdefault((row["line"]-1) * LINES // len(raw), row)
    selected = {r["line"]: r for r in chosen.values()}
    for row in ordered:
        if len(selected) >= LINES:
            break
        selected[row["line"]] = row
    for number in selected:
        reasons[number-1] = "selected"
    return sorted(selected.values(), key=lambda r: r["line"]), reasons


def combine(passages):
    # Maxima over distinct literal lines, plus limited corroboration from
    # up to two others. Keep the exact original positions behind each vote.
    votes = defaultdict(dict)
    for part in passages:
        for rank, key in enumerate(part["final"], 1):
            votes[key].setdefault(part["literal"], (rank, part["line"]))
    summary = []
    for key, by_text in votes.items():
        best = sorted(by_text.values())[:3]
        score = sum(w / (10 + rank) for w, (rank, _) in zip((1, 0.5, 0.25), best))
        summary.append(dict(id=key, score=score, lines=[n for _, n in best]))
    return sorted(summary, key=lambda row: -row["score"])[:30]


def inspect_file(path, index, arm):
    require(arm in ("selective", "adaptive"), "invalid whole-document strategy")
    text, digest = read_file(path)
    selected, reasons = pick(text, index.lang)
    passages = []
    for item in selected:
        q = text[item["start"]:item["end"]]
        row = search(index, q, arm)
        require(not row["reason"] and len(row["final"]) == 30, "unexpected refusal")
        routes = [dict(p, start=item["start"]+p["start"], end=item["start"]+p["end"])
                  for p in row["routes"]]
        passages.append(dict(**item, literal=sha256(q.encode()).hexdigest(), decision=row["decision"],
                             routes=routes, pool=row["pool"], final=row["final"], refs=row["refs"]))
    top = combine(passages)
    return dict(sha256=digest, characters=len(text), lines=len(reasons), counts=dict(Counter(reasons)),
                mode=index.view["mode"], lang=index.lang, snapshot=index.view["snapshot_id"],
                catalog_version=index.view["catalog_version"], arm=arm,
                status="candidate" if top else "unresolved", h2_eligible=False,
                passages=passages, top=top, refs=[index.refs[r["id"]] for r in top])


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("mode", choices=("author", "evaluation"))
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("model", type=Path)
    cli.add_argument("files", type=Path, nargs="+")
    cli.add_argument("--arm", choices=("selective", "adaptive"), default="selective")
    args = cli.parse_args()
    index = Index(args.mode, args.lang, args.model, True)
    for path in args.files:
        row = inspect_file(path, index, args.arm)
        print(json.dumps(row, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
