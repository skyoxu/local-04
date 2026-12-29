"""Replay route evidence, measure recall and reopen the real reader. ADR-0040/0044/0045."""
import argparse
from collections import Counter
from hashlib import file_digest
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from measure224 import batch, emitted, FILES, PARTS, LANGS, sources, digest, require, save, source
from retrieval224 import HERE, ARMS, context, project, scope
from assess221 import replay_label, reopen
from ranking221 import tagged_body
from score219 import replay
from axes220 import contrast, definitions, probes
from inputs220 import panel, prior, rank
from document_score220 import evaluate, decoder
from compare221 import controls, documents, shift


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def artifact(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def check_files(folder, outputs):
    for key, expected in outputs.items():
        require(artifact(folder / (key + ".jsonl")) == expected["body"] and
                artifact(folder / (key + ".exit")) == expected["exit"], "trial files changed")


def seal(folder):
    spec = json.loads((folder / "inputs.json").read_bytes())
    require(spec == dict(files=sources(), bge=FILES, parts=list(PARTS)), "stale code or model")
    sealed = json.loads((folder / "sealed.json").read_bytes())
    require(sealed["input"] == digest((folder / "inputs.json").read_bytes()) and
            set(sealed["outputs"]) == {f"{p}-{lang}" for p in PARTS for lang in LANGS} and
            json.loads((folder / "progress").read_bytes().splitlines()[-1]) == {"step": "complete"},
            "unfinished trial")
    check_files(folder, sealed["outputs"])
    return sealed


def timings(receipt, stats, index):
    def valid(v):
        return type(v) in (float, int) and math.isfinite(v) and v >= 0

    times = receipt["timing"]
    peak = receipt["peak_mib"]
    require(valid(peak) and peak > 0 and set(times) ==
            {"index", "load_bge", "scan", "recall", "bge", "project"}, "invalid measurement")
    stats["peak_mib"] = max(stats["peak_mib"], peak)
    report = receipt["report"]
    expected_load = bool(report["pairs"]) and not stats["pairs"]
    require((times["index"] is not None) == (index == 0) and
            (times["load_bge"] is not None) == expected_load, "wrong setup cost")
    for key, item in times.items():
        if item is None and key in ("index", "load_bge"):
            continue
        require(set(item) == {"wall_ms", "cpu_ms"} and all(valid(v) for v in item.values()),
                "invalid timing")
        for kind, number in item.items():
            stats[key + "_" + kind] += number
    stats["calls"] += report["calls"]
    stats["pairs"] += report["pairs"]
    stats["reranked"] += len(report["scores"])
    stats["adjusted"] += sum(len(m) for m in report["contracts"].values())
    stats["conflicts"] += sum(bool(e["conflicts"]) for m in report["contracts"].values() for e in m.values())


class Replay:
    def __init__(self, data, lang, seen):
        view, ids, texts, self.support = data
        self.expected = scope(lang, view)
        self.refs = {view["nodes"][r]["id"]: r for r in view["definitions_zh"]}
        self.corpus = dict(zip(ids, texts, strict=True))
        self.ids, self.lex, self.index, _ = decoder(ids, texts, lang)
        self.lang = lang
        self.seen = seen

    def checked(self, row, raw, document):
        text = raw.decode("utf-8-sig" if document else "utf-8")
        ctx = context(text, self.lang, document)
        expected = project(digest(raw), text, ctx, row["records"], row["scores"],
                           self.expected, self.refs, self.corpus)
        require(canonical(row) == canonical(expected), "changed report")
        for n, q in ctx[2].items():
            r = row["records"][n]
            if n in row["scores"]:
                logits = row["scores"][n]
                signature = ("bge", q, tuple(logits))
                require(self.seen.setdefault(signature, logits) == logits, "inconsistent BGE scores")
            if document and tagged_body(q, self.lang):
                replay_label(r, q, self.ids, self.lex, self.index, self.seen)
            else:
                replay(r, q, self.lang, "selective", self.ids, self.refs,
                       self.lex, self.index, self.seen)
        return text, ctx


def validate_controls(inputs, lang, support):
    expected = [prior.line_at(item, key, group)[0] for group, item in panel(lang)
                for key in ("line", "control")]
    expected.extend(case[2] for case in probes(lang, support))
    require(len(expected) == 152 and inputs == expected, "changed control order")


def paired(orders, lang, support):
    specific = definitions(support)
    anchors, hard = [], []
    for i, (group, item) in enumerate(panel(lang)):
        yes, no = orders[2*i:2*i+2]
        target = item["target"]
        accepted = support.get(target, set())
        require(item["support"] != 1 or accepted, "unbound direct target")
        anchors.append(dict(group=group, i=item["i"], target=target, support=item["support"],
                            rank=rank(yes, accepted), negative=rank(no, accepted),
                            visible=bool(yes), control_visible=bool(no)))
    for case, order in zip(probes(lang, support), orders[120:], strict=True):
        number, kind, _, target, other = case
        good, bad, refused = contrast(order, support[target], support[other])
        exact, intrusion, _ = contrast(order, specific[target], specific[other])
        hard.append(dict(pair=number, kind=kind, target=target, excluded=other,
                         present=good, intrusion=bad, both=good and bad, refused=refused,
                         clean=good and not bad, exact=exact, other_exact=intrusion,
                         clean_exact=exact and not intrusion, rank=rank(order, support[target]),
                         wrong_rank=rank(order, support[other])))
    require(len(anchors) == 60 and len(hard) == 32, "missing judgments")
    return dict(anchors=anchors, hard=hard)


def credit(row, ctx, group, item, text, support):
    _, plans, _, _, _ = ctx
    for key, result in row["results"].items():
        selection, _, arm = key.split("/")
        selected, reasons = plans[selection]
        parts = [dict(**r, final=row["orders"][str(r["line"])][arm]) for r in selected]
        case = dict(passages=parts, top=result["top"])
        judged = evaluate(group, item, case, text, reasons, support)
        accepted = support.get(item["target"], set())
        repeat = any(x["id"] in accepted and judged["line"] in x.get("corroborating", []) + x["unqueried"]
                     for x in result["top"][:10])
        yield key, dict(**judged, lines=len(parts), calls=row["plans"][selection]["calls"],
                        repeat=repeat)


def changes(earlier, later):
    return {name: shift(earlier, later, name) for name in ("rank", "grounded", "anchor_rank")}


def score(folder, part, lang, e5, bge, stamps, seen):
    tag = part + "-" + lang
    cmd, payload, inputs, data = batch(part, lang, e5, bge)
    raw = emitted(folder / tag, cmd, False, payload)
    require(stamps[tag]["body"] == digest(raw), "trial output changed")
    verifier = Replay(data, lang, seen)
    if part == "controls":
        validate_controls(inputs, lang, verifier.support)
    stats, ledgers = Counter(), Counter()
    checks, results, opens, queries = {k: [] for k in ARMS}, {}, set(), []
    for index, (item, line) in enumerate(zip(inputs, raw.splitlines(), strict=True)):
        receipt = json.loads(line)
        timings(receipt, stats, index)
        row = receipt["report"]
        if part == "controls":
            verifier.checked(row, item.encode(), False)
            for arm in ARMS:
                checks[arm].append(row["orders"]["1"][arm])
                opens.update(verifier.refs[k] for k in checks[arm][-1][:10])
            continue
        group, record = item
        text, ctx = verifier.checked(row, source(record), True)
        for key, result in credit(row, ctx, group, record, text, verifier.support):
            results.setdefault(key, []).append(result)
            opens.update(row["results"][key]["refs"][:10])
        ledgers.update(r["kind"] for r in row["ledger"])
        stats["lines"] += len(row["ledger"])
        stats["linked"] += sum(r["link"] is not None for r in row["ledger"])
        stats["refills"] += len(row["audit"]["refill"])
        new = set(row["plans"]["supplement"]["lines"]) - set(row["plans"]["diverse"]["lines"])
        require(sorted(new) == row["audit"]["added"] and
                len(new) == len(row["audit"]["removed"]), "unbalanced supplement")
        stats["swaps"] += len(new)
        stats["changed_docs"] += bool(new)
        for strategy, counts in row["audit"]["overlap"].items():
            for k, values in counts.items():
                stats[strategy + "_" + k] += len(values)
        if ctx[-1]:
            queries.append(dict(id=lang + "-" + str(index), command="query", level="L2",
                                profile="D", text=ctx[2][ctx[-1][0]]))
    if part == "controls":
        results = {arm: paired(checks[arm], lang, verifier.support) for arm in ARMS}
        metrics = {k: controls(items) for k, items in results.items()}
        deltas = {k: {name: shift(results["original"]["anchors"], items["anchors"], name,
                                  direct=name == "rank") for name in ("rank", "negative")}
                  for k, items in results.items()}
    else:
        require(queries and opens, "no live reader exercise")
        metrics = {k: documents(items) for k, items in results.items()}
        deltas = {k: changes(results["line/prior/original"], items) for k, items in results.items()}
    print(tag, "complete", stats["pairs"], stats["peak_mib"], flush=True)
    return dict(metrics=metrics, changes=deltas, stats=dict(stats), kinds=dict(ledgers),
                rows=results, refs=sorted(opens)), queries


def verify_reader(folder, mode, groups, queries, check):
    if not check:
        return reopen(folder, mode, groups, queries)
    with TemporaryDirectory() as tmp:
        result = reopen(Path(tmp), mode, groups, queries)
        expected = Path(tmp) / ("open-" + mode)
        stored = folder / expected.name
        require({p.name: digest(p.read_bytes()) for p in expected.iterdir()} ==
                {p.name: digest(p.read_bytes()) for p in stored.iterdir()}, "reader receipt changed")
        return result


def scorer_code():
    return {p.name: artifact(p) for p in [Path(__file__), HERE.parent / "v221/compare221.py"]}


def verify(folder, e5, bge, output, check):
    code = scorer_code()
    sealed = seal(folder)
    if not check:
        output.mkdir(parents=True, exist_ok=False)
    groups, proof, seen = {}, {}, {}
    exercise = {"author": [], "evaluation": []}
    for part in PARTS:
        groups[part] = {}
        mode = "evaluation" if part == "evaluation" else "author"
        for lang in LANGS:
            groups[part][lang], queries = score(folder, part, lang, e5, bge, sealed["outputs"],
                                               seen.setdefault((mode, lang), {}))
            exercise[mode].extend(queries)
    for mode in exercise:
        active = {p + lang: groups[p][lang] for p in PARTS for lang in LANGS
                  if p == mode or (mode == "author" and p == "controls")}
        proof[mode] = verify_reader(output, mode, active, exercise[mode], check)
    for lang in LANGS:
        for _, item in panel(lang):
            source(item)
    require(sealed == seal(folder) and code == scorer_code(),
            "trial changed during scoring")
    report = dict(code=code, seal=sealed, groups=groups, proof=proof)
    path = output / "complete.json"
    if not check:
        save(path, report)
    require(canonical(json.loads(path.read_bytes())) == canonical(report), "stale result")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("folder", "e5", "bge", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    verify(args.folder, args.e5, args.bge, args.output, args.check)
