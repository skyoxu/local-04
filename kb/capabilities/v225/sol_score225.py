"""Verify the ten archived Sol responses. No inference or remote I/O. ADR-0043/0044/0045."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from analysis225 import agreement, annotations
from field_score225 import LABELS, locate, panel_data, score_roles
from fixed_replay225 import check_batch
from generate225 import HERE, ROOT, PASSES, hashfile, save, source
from measure225 import canonical, emitted, inputs, require
from selection225 import MODEL, options, prepare, rankings, variant
from sol_inputs225 import read_answers, request_set, sample_lines, verify_input
from verify225 import adjudicate, changes, documents

LOCK = "c619d91b94a933469d7f951bf8a51cc3dee0d0c972007249c4141137d308e04c"
ARCHIVE = "711f4b28eefe4cebd899fa54cb913f32f957a9cecfae88a5302988973e932b98"
ANSWERS = "86a8d00ab6903d5aaa30b222a32d567f2ec2349d5fbcd3e07c0a19e45fcf5227"
BASELINE = "ef3a38a156d06c84aa0dbd80464240e12470943844b5fe046424881faca2b78a"
ORDER = ("solzhread", "solzhaudit", "solenread", "solenaudit", "solfieldread", "solfieldaudit",
         "solr2zh", "solr2en", "solfieldsbound", "solfieldsauditbound")
BINDINGS = ("zh-extract", "zh-audit", "en-extract", "en-audit", "fields-extract", "fields-audit",
            "zh-selected", "en-selected", "fields-extract", "fields-audit")


def digest(data):
    return sha256(data).hexdigest()


def archive(folder):
    # Pin the exported JSON objects, including the source thread, turn and each response ID.
    raw = [(folder / f"{i:02}.json").read_bytes() for i in range(11)]
    require(digest("".join(map(digest, raw)).encode()) == ARCHIVE, "wrong handoff")
    main = json.loads(raw[0])
    require((folder / "00.txt").read_bytes() == main["sourceFinal"].encode(), "wrong source turn")
    hashes, manifest = [], {}
    for i, (name, binding, data) in enumerate(zip(ORDER, BINDINGS, raw[1:], strict=True), 1):
        entry = json.loads(data)
        body = (folder / f"{i:02}.txt").read_bytes()
        require(entry["name"] == name and body == entry["text"].encode() and
                digest(body) == entry["sha256"], "wrong Sol response")
        hashes.append(digest(body))
        manifest[name] = dict(round=1 if i <= 6 else 2 if i <= 8 else 3, binding=binding,
                              thread=digest(("durable/" + entry["threadId"]).encode()),
                              turn=digest(entry["turnId"].encode()), sha256=hashes[-1])
    require(digest("".join(hashes).encode()) == ANSWERS, "wrong response sequence")
    return manifest


def scope(root):
    folder = root / "sol-high"
    locked = (folder / "locked.json").read_bytes()
    require(digest(locked) == LOCK and hashfile(root / "release-check-score/complete.json") == BASELINE,
            "wrong inputs or baseline")
    pin = json.loads(locked)
    require(hashfile(HERE / "sol_inputs225.py") == pin["builder"], "changed input builder")
    numbers = [row[0] for row in json.loads(LABELS.read_bytes())]
    rebuilt = {k: verify_input(folder / "input", k, text) for k, text in request_set(numbers)}
    require(len(rebuilt) == 50 and rebuilt == pin["inputs"], "wrong Sol inputs")
    receipt = check_batch(root / "release-check", {})
    return dict(model=pin["model"], effort=pin["effort"], inputs=LOCK, batch=receipt["batch"],
                baseline=BASELINE, archive=ARCHIVE, answers=ANSWERS,
                responses=archive(folder / "handoff"))


def fields(path, task):
    _, labels = panel_data(task)
    totals = {lang: Counter() for lang in ("zh", "en")}
    answers = path.read_text(encoding="utf-8").splitlines()
    for i, (line, row) in enumerate(zip(answers, labels, strict=True), 1):
        item, _, focus, gold, _ = row
        require(line.startswith(f"{i:02} "), "field response order")
        marks = score_roles(locate(focus, line[3:]), gold)
        stats = totals[item["lang"]]
        stats.update(marks.values())
        stats.update(required=sum(x is not None for x in gold),
                     hit=sum(x in ("exact", "covers") for x in marks.values()))
    return totals


def selected_answers(path, keys):
    result = {}
    answers = path.read_text(encoding="utf-8").splitlines()
    for key, answer in zip(keys, answers, strict=True):
        name, *groups = answer.split()
        require(key == name and len(groups) == 4 and all(len(g) == 6 for g in groups),
                "invalid selected response")
        result[name] = "".join(groups)
    return result


def align(selected, tags):
    ordered = sorted(selected)
    require(0 < len(ordered) <= 24 and len(set(ordered)) == len(ordered)
            and all(type(n) is int and n > 0 for n in ordered)
            and len(tags) == 24 and re.fullmatch("[RCENXU]+Z*", tags)
            and len(tags.rstrip("Z")) == len(ordered), "invalid selected padding")
    return dict(zip(ordered, tags.rstrip("Z"), strict=True))


def prioritize(top, tags):
    require(len(top) == 30 and len({item["id"] for item in top}) == 30
            and all(item["lines"] and all(n in tags for n in item["lines"]) for item in top),
            "unbound ranking")
    return sorted(top, key=lambda item: not any(tags[n] in "RCEN" for n in item["lines"]))


def project(raw, lang, guesses, data, second):
    rows, plans, _ = prepare(raw, lang, guesses)
    text = raw.decode("utf-8-sig")
    victims, available = options(rows, text, lang)
    records = data["records"]
    known = {int(n) for n in records}
    require(known == set().union(*(set(c["selected"]) for c in data["cases"].values())),
            "unexpected historical pool")
    missing = {}
    for method in MODEL:
        missing[method] = {p["line"] for p in plans[method]} - known
        limited = [x for x in available if x[0]["line"] in known]
        plans[method] = variant(rows, victims, limited, method)
    literals = {str(p["line"]): text[p["start"]:p["end"]] for plan in plans.values() for p in plan}
    ctx = rows, plans, literals
    cases, _ = rankings(ctx, records)
    old = data["cases"]["line"]
    require(canonical(cases["line"]) == canonical(old), "baseline changed")
    tags = align(old["selected"], second)
    plans["promoted"] = plans["line"]
    cases["promoted"] = dict(old, ranking=dict(prior=prioritize(old["ranking"]["prior"], tags)))
    return ctx, dict(data, cases=cases), tags, missing


def language(root, folder, lang, labels, baseline):
    cmd, payload, panel, catalog = inputs("author", lang, ROOT / "artifacts/kb/e5-local213", {})
    keys = [f"{lang}{n:02}" for n in range(1, 61)]
    first = 1 if lang == "zh" else 3
    passes = {task: read_answers(folder / f"{i:02}.txt", keys) for i, task in enumerate(PASSES, first)}
    second = selected_answers(folder / ("07.txt" if lang == "zh" else "08.txt"), keys)
    results, probes, totals, selected = {}, [], Counter(), []
    stream = emitted(root / "release-check" / ("author-" + lang), cmd, False, payload)
    for key, (group, item), line in zip(keys, panel, stream.splitlines(), strict=True):
        raw = source(item)
        text = raw.decode("utf-8-sig")
        numbers = sample_lines(text)
        guesses = {task: dict(zip(numbers, items[key], strict=True)) for task, items in passes.items()}
        data = json.loads(line)["data"]
        require(data["graph"]["source"] == item["sha256"], "changed document order")
        ctx, new, tags, missing = project(raw, lang, guesses, data, second[key])
        selected.append([key, item["sha256"], sorted(tags)])
        totals.update(blocks=len(numbers), selected_lines=len(tags))
        for name in (*MODEL, "union"):
            gaps = set().union(*missing.values()) if name == "union" else missing[name]
            totals.update({name + "_missing": len(gaps), name + "_affected": int(bool(gaps))})
        if label := labels.get(item["sha256"]):
            test = {n: dict(expected=target, results={k: tags_[int(n)] for k, tags_ in guesses.items()})
                    for n, target in label["probe"].items()}
            probes.append(dict(probe=test))
        for arm, row, _ in adjudicate(group, item, new, ctx, text, catalog[-1], None):
            if arm in ("line/prior", "generated/prior", "reconciled/prior", "promoted/prior"):
                results.setdefault(arm, []).append(row)
        anchor = results["line/prior"][-1]
        if anchor["support"] == 1:
            n = anchor["line"]
            totals.update(sampled_targets=int(n in numbers), sampled_misses=int(n not in tags and n in numbers),
                          recognized=int(n in tags and tags[n] in "RCEN"))
    prior = results["line/prior"]
    require(canonical(prior) == canonical(baseline["rows"]["line/prior"]), "score drift")
    return dict(probes=agreement(probes), counts=totals, selection=digest(canonical(selected).encode()),
                metrics={k: documents(rows) for k, rows in results.items()},
                delta={k: changes(prior, rows) for k, rows in results.items()})


def replay(root):
    before = scope(root)
    folder = root / "sol-high/handoff"
    baseline = json.loads((root / "release-check-score/complete.json").read_bytes())["groups"]["author"]
    report = dict(source=before, languages={}, fields={})
    labels = annotations()
    for lang in ("zh", "en"):
        report["languages"][lang] = language(root, folder, lang, labels, baseline[lang])
    for i in (5, 6, 9, 10):
        report["fields"][ORDER[i-1]] = fields(folder / f"{i:02}.txt", PASSES[(i-1) % 2])
    require(scope(root) == before, "changed Sol inputs or answers")
    return report


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("root", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args(argv)
    try:
        result = replay(args.root)
    except FileNotFoundError as exc:
        print(canonical(dict(status="missing", file=Path(exc.filename or str(exc)).name)), file=sys.stderr)
        raise
    if not args.check:
        save(args.output, result)
    require(canonical(json.loads(args.output.read_bytes())) == canonical(result), "changed Sol results")
    print("Verified", len(result["source"]["responses"]), "archived responses")


if __name__ == "__main__":
    main()
