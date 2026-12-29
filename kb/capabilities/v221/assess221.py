"""Measure all ablations using the real offline CLI. ADR-0040/0043/0044/0045."""
import argparse
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from manuscript221 import ARMS, STEPS, selections, project, selector
from ranking221 import HERE, require, tagged_body
from protected217 import select
from inputs220 import ROOT, code, digest, panel, prior, save, source, targets
from document_score220 import decoder, evaluate, summary
from hybrid215 import catalog
from process220 import execute, receipt
from progress220 import journal
from release220 import batches, boundaries, paths
from build214 import RELEASES, trusted, verified
from score219 import replay

ENTRY = HERE / "manuscript221.py"


def identity():
    files = [ENTRY, HERE / "ranking221.py", Path(__file__), *(HERE.parent / "v220").glob("*.py")]
    return code() | {p.name: digest(p.read_bytes()) for p in files}


def replay_label(row, q, ids, lex, index, seen):
    require(row["decision"] == "label" and len(row["routes"]) == 1, "invalid label route")
    part = row["routes"][0]
    require((part["start"], part["end"], part["kind"]) == (0, len(q), "original"), "changed label")
    dense = [index[k] for k in part["dense"]]
    sim = part["similarities"]
    require(len(sim) == 30 and all(type(x) is float and math.isfinite(x) and abs(x) <= 1.00001
                                   for x in sim) and sim == sorted(sim, reverse=True), "invalid scores")
    require(seen.setdefault(q, (dense, sim)) == (dense, sim), "inconsistent dense input")
    lexical = lex.rank(q)
    require(part["lexical"] == [ids[k] for k in lexical], "changed label lexicon")
    require(row["pool"] == part["final"] == [ids[k] for k in select(dense, lexical, "protected")],
            "changed label ranking")


def checked(row, raw, lang, view, refs, state):
    text = raw.decode("utf-8-sig")
    plans, literals = selections(text, lang)
    expected = project(text, digest(raw), lang, view, refs, row["records"])
    require(json.dumps(row, sort_keys=True, allow_nan=False) == json.dumps(expected, sort_keys=True),
            "manuscript output drift")
    ids, lex, index, seen = state
    for n, q in literals.items():
        if tagged_body(q, lang):
            replay_label(row["records"][n], q, ids, lex, index, seen)
            continue
        replay(row["records"][n], q, lang, "selective", ids, refs, lex, index, seen)
    return text, plans


def emitted(tag, cmd, run, payload=None):
    dest = tag.with_suffix(".exit")
    stream = tag.with_suffix(".jsonl")
    if run:
        raw, _ = execute(cmd, ROOT, dest, 1800, payload)
        with stream.open("xb") as body:
            body.write(raw)
    raw = stream.read_bytes()
    require(json.loads(dest.read_bytes()) == receipt(cmd, 1800, raw, payload), "missing or changed process")
    return raw


def measure(folder, mode, lang, model, run, observed):
    inputs = list(panel(lang))
    if mode == "evaluation":
        inputs = inputs[:1]
    tag = folder / (mode + "-" + lang)
    cmd = [sys.executable, "-B", "-X", "utf8", str(ENTRY), mode, lang, str(model.resolve()),
           *[item["path"] for _, item in inputs]]
    raw = emitted(tag, cmd, run)
    view, ids, texts = catalog(mode, lang)
    if mode == "author":
        require(digest(json.dumps((ids, texts)).encode()) == prior.manifest()["index"][lang] and
                view["snapshot_id"] == prior.manifest()["snapshot"], "catalog changed")
    refs = {view["nodes"][k]["id"]: k for k in view["definitions_zh"]}
    state = (*decoder(ids, texts, lang)[:3], observed)
    support = targets(view, ids)
    opens, calls, queries = set(), 0, []
    rows = {arm: {step: [] for step in STEPS} for arm in ARMS}
    for (group, item), line in zip(inputs, raw.splitlines(), strict=True):
        doc = json.loads(line)
        text, plans = checked(doc, source(item), lang, view, refs, state)
        calls += doc["calls"]
        # Exercise the existing release contract with an intact selected line.
        if doc["records"]:
            item_id = lang + "-" + str(len(queries))
            part = next(case["passages"][0] for case in doc["results"]["selective"].values()
                        if case["passages"])
            queries.append(dict(id=item_id, command="query", level="L2", profile="D",
                                text=text[part["start"]:part["end"]]))
        for arm in ARMS:
            for step in STEPS:
                case = doc["results"][arm][step]
                opens.update(case["refs"][:10])
                why = plans[selector(step)][1]
                judged = evaluate(group, item, case, text, why, support)
                rows[arm][step].append(dict(**judged, lines=len(case["passages"]), calls=case["calls"]))
    require(opens and queries and len(inputs) == (60 if mode == "author" else 1), "incomplete exercise")
    return dict(output=digest(raw), refs=sorted(opens), actual_calls=calls, results=rows,
                query_count=len(queries)), queries


def reopen(folder, mode, results, queries):
    pin = trusted(mode)
    files, view = verified(RELEASES / "v2.14" / mode, pin)
    refs = sorted(set().union(*(r["refs"] for r in results.values())))
    items = [dict(id=str(n), command="open", ref=r) for n, r in enumerate(refs)]
    ledger = paths(folder / ("open-" + mode))
    with TemporaryDirectory() as tmp:
        home = Path(tmp)
        for name, raw in files.items():
            dest = home / name
            require(dest.resolve().is_relative_to(home.resolve()), "unsafe release path")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(raw)
        return dict(refs=len(refs), pin=pin, batches=batches(home, pin, items, view, ledger),
                    queries=batches(home, pin, queries, view, ledger),
                    boundaries=boundaries(home, pin, ledger, view))


def run_all(folder, model, run, emit=None, seen=None):
    if seen is None:
        seen = {}
    before = identity()
    if run:
        folder.mkdir(parents=True, exist_ok=False)
    results = {}
    for mode in ("author", "evaluation"):
        results[mode], queries = {}, []
        for lang in ("zh", "en"):
            if emit:
                emit("reading", mode=mode, lang=lang)
            print(mode, lang, flush=True)
            observed = seen.setdefault((mode, lang), {})
            data, exercise = measure(folder, mode, lang, model, run, observed)
            queries.extend(exercise)
            results[mode][lang] = data
            for arm, stages in data["results"].items():
                for step, rows in stages.items():
                    print(arm, step, summary(rows)["direct"], flush=True)
        if emit:
            emit("reopening", mode=mode)
        if run:
            proof = reopen(folder, mode, results[mode], queries)
        else:
            with TemporaryDirectory() as tmp:
                proof = reopen(Path(tmp), mode, results[mode], queries)
                for path in (Path(tmp) / ("open-" + mode)).iterdir():
                    require(path.read_bytes() == (folder / path.parent.name / path.name).read_bytes(),
                            "changed reader receipt")
        results[mode]["verification"] = proof
    require(identity() == before, "implementation changed")
    report = dict(sources=before, results=results)
    if run:
        save(folder / "complete.json", report)
    require(json.loads((folder / "complete.json").read_bytes()) == report, "stale measurement")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("folder", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        run_all(args.folder, args.model, False)
    else:
        with journal(args.folder.parent / (args.folder.name + ".progress")) as log:
            run_all(args.folder, args.model, True, log)
