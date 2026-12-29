"""Measure candidate replacements on frozen anchors and controls. ADR-0040/0044/0045."""
import argparse
import json
from pathlib import Path
import sys

from manuscript221 import ARMS, bindings, check_record, scope
from ranking221 import order, require
from assess221 import emitted, identity
from inputs220 import digest, prior, panel, rank, save, targets
from axes220 import contrast, definitions, probes
from document_score220 import decoder
from hybrid215 import catalog
from progress220 import journal
from score219 import replay


def cases(lang, support):
    for group, i, key, text, _ in prior.queries(lang):
        yield (group, i, key), text
    for i, (_, _, text, _, _) in enumerate(probes(lang, support)):
        yield ("pairs", i, "hard"), text


WORKER = Path(__file__).resolve().with_name("worker221.py")


def checked_rows(folder, lang, model, run, view, ids, texts, support, seen):
    cmd = [sys.executable, "-B", "-X", "utf8", str(WORKER), lang, str(model.resolve())]
    texts_in = [q for _, q in cases(lang, support)]
    payload = json.dumps(texts_in).encode()
    raw = emitted(folder / lang, cmd, run, payload)
    refs = {view["nodes"][k]["id"]: k for k in view["definitions_zh"]}
    _, lex, index, _ = decoder(ids, texts, lang)
    expected = scope(lang, view)
    rows = []
    for text, data in zip(texts_in, raw.splitlines(), strict=True):
        record = json.loads(data)
        row = record["row"]
        require(record["query"] == digest(text.encode()), "case mismatch")
        if row["reason"]:
            require(row["arm"] == "selective" and all(row[k] == v for k, v in expected.items()),
                    "refusal scope")
        else:
            check_record(row, expected, refs)
        replay(row, text, lang, "selective", ids, refs, lex, index, seen)
        rows.append(row)
    require(len(rows) == 152, "incomplete control panel")
    return rows, digest(raw), bindings(rows, refs)


def changes(before, after):
    return dict(removed=[k for k in before if k not in after],
                added=[k for k in after if k not in before])


def evaluate(rows, lang, arm, support):
    baseline = [order(row, arm, False) for row in rows]
    quota = [order(row, arm, True) for row in rows]
    delta = [changes(a, b) for a, b in zip(baseline, quota, strict=True)]
    specific = definitions(support)
    scores = {}
    for name, ranks in (("baseline", baseline), ("quota", quota)):
        anchors, hard = [], []
        for i, (group, item) in enumerate(panel(lang)):
            target = item["target"]
            accepted = support.get(target, set())
            require(item["support"] != 1 or accepted, "missing direct binding")
            a, b = ranks[2*i:2*i+2]
            anchors.append(dict(group=group, i=item["i"], target=target, support=item["support"],
                                rank=rank(a, accepted), negative=rank(b, accepted),
                                visible=bool(a), control_visible=bool(b)))
        for case, listing in zip(probes(lang, support), ranks[120:], strict=True):
            number, kind, _, target, other = case
            good, bad, refused = contrast(listing, support[target], support[other])
            exact, intrusion, _ = contrast(listing, specific[target], specific[other])
            hard.append(dict(pair=number, kind=kind, target=target, excluded=other,
                             present=good, intrusion=bad, both=good and bad, refused=refused,
                             clean=good and not bad, exact=exact, other_exact=intrusion,
                             clean_exact=exact and not intrusion, rank=rank(listing, support[target]),
                             wrong_rank=rank(listing, support[other])))
        scores[name] = dict(anchors=anchors, hard=hard)
    return dict(**scores, changes=delta)


def run_all(folder, model, run, emit=None, seen=None):
    if seen is None:
        seen = {}

    def sources():
        return identity() | {"contrast221.py": digest(Path(__file__).read_bytes()),
                             WORKER.name: digest(WORKER.read_bytes())}

    before = sources()
    if run:
        folder.mkdir(parents=True, exist_ok=False)
    result = {}
    for lang in ("zh", "en"):
        if emit:
            emit("controls", lang=lang)
        view, ids, texts = catalog("author", lang)
        require(digest(json.dumps((ids, texts)).encode()) == prior.manifest()["index"][lang] and
                view["snapshot_id"] == prior.manifest()["snapshot"], "wrong index")
        support = targets(view, ids)
        observed = seen.setdefault(("author", lang), {})
        rows, stamp, fixed = checked_rows(folder, lang, model, run, view, ids, texts, support, observed)
        arms = {arm: evaluate(rows, lang, arm, support) for arm in ARMS}
        result[lang] = dict(arms=arms, output=stamp, bindings=fixed,
                            calls=sum(len(r["routes"]) for r in rows))
        for arm in ARMS:
            for step in ("baseline", "quota"):
                data = arms[arm][step]
                direct = [r["rank"] for r in data["anchors"] if r["support"] == 1]
                print(lang, arm, step, [sum(0 < v <= k for v in direct) for k in (3, 10, 30)],
                      sum(r["clean"] for r in data["hard"]), flush=True)
    require(before == sources(), "implementation changed")
    report = dict(sources=before, results=result)
    if run:
        save(folder / "complete.json", report)
    require(json.loads((folder / "complete.json").read_bytes()) == report, "stale controls")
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
