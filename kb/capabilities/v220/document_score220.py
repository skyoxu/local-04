"""Verify document CLI output before scoring the frozen original anchors. ADR-0040/0044."""
import argparse
import json
from pathlib import Path
import re
import sys
from collections import Counter

from inputs220 import ROOT, HERE, digest, panel, rank, require, save, source, targets, prior
from whole220 import pick, combine
from hybrid215 import BM25, catalog
from score219 import replay
from progress220 import journal
from process220 import execute, receipt as expected_receipt

ENTRY = HERE / "whole220.py"


def anchor(text, number):
    # The historic labels count CR, LF and CRLF. Keep original code-point
    # coordinates even when splitlines() recognizes additional separators.
    for n, m in enumerate(re.finditer(r"[^\r\n]*(?:\r\n?|\n|\Z)", text), 1):
        if n == number:
            raw = m[0]
            return m.start() + len(raw) - len(raw.lstrip()), m.start() + len(raw.rstrip())
    raise ValueError("missing original line")


def decoder(ids, texts, lang):
    return ids, BM25(texts, lang), {doc: pos for pos, doc in enumerate(ids)}, {}


def check_output(item, row, lang, arm, view, refs, state=None):
    raw = source(item)
    text = raw.decode("utf-8-sig")
    require(row["sha256"] == digest(raw) and row["characters"] == len(text), "source drift")
    require((row["arm"], row["lang"], row["mode"]) == (arm, lang, view["mode"]) and
            row["snapshot"] == view["snapshot_id"] and row["catalog_version"] == view["catalog_version"]
            and row["h2_eligible"] is False, "wrong scope")
    selected, reasons = pick(text, lang)
    require(row["counts"] == dict(Counter(reasons)) and row["lines"] == len(reasons), "wrong omissions")
    for expected, part in zip(selected, row["passages"], strict=True):
        require(all(type(part[k]) is int and v == part[k] for k, v in expected.items()), "span drift")
        a, b = expected["start"], expected["end"]
        require(part["literal"] == digest(text[a:b].encode()), "incorrect evidence")
        require(len(set(part["final"])) == len(part["final"]) == 30 and
                [refs[k] for k in part["final"]] == part["refs"], "reference mismatch")
        require(state is not None, "missing verifier")
        ids, lex, index, seen = state
        routes = [dict(r, start=r["start"]-a, end=r["end"]-a) for r in part["routes"]]
        for route in routes:
            require(len(set(route["dense"])) == 30 and len(route["dense"]) == 30, "bad dense ranks")
        relative = dict(part, routes=routes, reason="", picks=part["final"][:10])
        replay(relative, text[a:b], lang, arm, ids, refs, lex, index, seen)
    top = combine(row["passages"])
    require(row["top"] == top and row["refs"] == [refs[r["id"]] for r in top], "wrong aggregate")
    require(row["status"] == ("candidate" if top else "unresolved"), "status mismatch")
    return text, reasons


def evaluate(group, item, row, text, reasons, supported):
    a, b = anchor(text, item["line"])
    q, _ = prior.line_at(item, "line", group)
    require(text[a:b] == q.strip(), "original anchor changed")
    position = next((p for p in row["passages"] if (p["start"], p["end"]) == (a, b)), None)
    if position is None:
        line = len(text[:a+1].splitlines())
        reason = reasons[line-1]
        require(reason != "selected", "selected wrong span")
    else:
        line, reason = position["line"], "selected"
    accepted = supported.get(item["target"], set())
    unbound = bool(item["support"] and not accepted)
    top = row["top"]
    result = rank([r["id"] for r in top], accepted)
    grounded = next((n for n, r in enumerate(top, 1) if position and r["id"] in accepted
                     and line in r["lines"]), 0)
    return dict(group=group, i=item["i"], lang=item["lang"], support=item["support"], unbound=unbound,
                kind=item.get("kind", "unclassified"), target=item["target"], reason=reason,
                start=a, end=b, rank=result, grounded=grounded, line=line,
                anchor_rank=rank(position["final"], accepted) if position else 0)


def summary(rows):
    result = dict(n=len(rows), selected=sum(r["reason"] == "selected" for r in rows))
    for name, value in (("direct", 1), ("partial", .5)):
        cases = [r for r in rows if r["support"] == value]
        result[name] = dict(n=len(cases), unbound=sum(r["unbound"] for r in cases),
                            reasons=dict(Counter(r["reason"] for r in cases)),
                            **{key: sum(0 < r[key] <= 10 for r in cases)
                               for key in ("rank", "grounded", "anchor_rank")})
    return result


def identity():
    return prior.sources() | {p.name: digest(p.read_bytes()) for p in
                              (Path(__file__), ENTRY, HERE / "inputs220.py", HERE / "process220.py",
                               HERE / "progress220.py")}


def collect(folder, lang, model, arm, run, seen):
    tag = folder / (arm + "-" + lang)
    inputs = list(panel(lang))
    cmd = [sys.executable, "-B", "-X", "utf8", str(ENTRY), "author", lang, str(model.resolve()),
           "--arm", arm, *[item["path"] for _, item in inputs]]
    stream = tag.with_suffix(".jsonl")
    receipt = tag.with_suffix(".exit")
    if run:
        print("start", tag.name, flush=True)
        raw, _ = execute(cmd, ROOT, receipt, 1800)
        with stream.open("xb") as out:
            out.write(raw)
    raw = stream.read_bytes()
    require(json.loads(receipt.read_bytes()) == expected_receipt(cmd, 1800, raw),
            "missing or changed process")
    view, ids, texts = catalog("author", lang)
    require(digest(json.dumps((ids, texts)).encode()) == prior.manifest()["index"][lang],
            "index mismatch")
    refs = {view["nodes"][k]["id"]: k for k in view["definitions_zh"]}
    state = (*decoder(ids, texts, lang)[:3], seen)
    support = targets(view, ids)
    rows = []
    for (group, item), original in zip(inputs, raw.splitlines(), strict=True):
        row = json.loads(original)
        text, reasons = check_output(item, row, lang, arm, view, refs, state)
        rows.append(evaluate(group, item, row, text, reasons, support))
    require(len(rows) == 60, "missing document")
    by_kind = {k: summary([r for r in rows if r["kind"] == k]) for k in sorted({r["kind"] for r in rows})}
    return dict(rows=rows, summary=summary(rows), by_kind=by_kind,
                output=digest(raw), command=digest(receipt.read_bytes()))


def run_all(folder, model, run, emit=None):
    before = identity()
    if run:
        folder.mkdir(parents=True, exist_ok=False)
    results = {}
    states = {lang: {} for lang in ('zh', 'en')}
    for arm in ("selective", "adaptive"):
        results[arm] = {}
        for lang in ("zh", "en"):
            if emit:
                emit("documents", arm=arm, lang=lang)
            data = collect(folder, lang, model, arm, run, states[lang])
            results[arm][lang] = data
            print(arm, lang, data["summary"]["direct"], flush=True)
    require(before == identity(), "implementation changed")
    report = dict(sources=before, results=results)
    if run:
        save(folder / "complete.json", report)
    require(json.loads((folder / "complete.json").read_bytes()) == report, "stale results")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if args.check:
        run_all(args.folder, args.model, False)
    else:
        with journal(args.folder.parent / (args.folder.name + ".progress")) as log:
            run_all(args.folder, args.model, True, log)
