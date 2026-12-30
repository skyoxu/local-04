"""Re-rank pinned observations without loading an inference runtime. ADR-0043/0044/0045."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from generate225 import ROOT, fields, verify_projection
from measure225 import canonical, emitted, hashfile, inputs, panels, require, save, snapshot, spec
from selection225 import prepare, rankings
from topology225 import contexts
from verify225 import (Replay, annotations, changes, clocks, documents, observation_order,
                       readback, record, scoring_files, source, verify_reader)
from inputs220 import panel

# Raw batch seals, before the change to the grouping algorithm. Never authorize a live run.
BATCHES = {
    "release-check": "952e685ef9fafaafa27ad9cd0ade2d45931ab14d30b7632731168943c4b4b4c9",
    "sample": "6b7dd8a967bf107c0a0716921abbce0c9329f2b66ecb4025c513df8d3523a0ce",
}
OLD_GENERATE = "6f92d9588bf2cf98be571e6340370562f138565085fb16117744be673e3fd3f0"
OLD_SAMPLE = "7c99d9bb62ff7949f994fddbe088df55f2cc91353ab64abda76181289979536e"
OLD_MEASURE = "5622c007e7e211d91066ed2ada0f72963ecd014eef46cb21fbb46f12669b94fa"
OLD_TOPOLOGY = "06935444b64ce14963dd0699336e44146b9ada186f9a44ef1cdf49ba74c2a21d"
OLD_SELECTION = "30109a17332e1b8c9c6253d6ce45bf0e43bf6dbf29ab22410ddb1389c6edc7d7"


def check_batch(folder, generated):
    name = "sample" if generated else "release-check"
    raw = (folder / "sealed.json").read_bytes()
    require(sha256(raw).hexdigest() == BATCHES[name], "unexpected historical batch")
    require(snapshot(folder, generated) == json.loads(raw) and
            json.loads((folder / "progress").read_bytes().splitlines()[-1]) == {"step": "complete"},
            "changed or incomplete batch")
    current = spec(generated)
    previous = json.loads((folder / "inputs.json").read_bytes())
    expected = {**current, "sources": {**current["sources"], "v225/selection225.py": OLD_SELECTION,
                                      "v225/measure225.py": OLD_MEASURE,
                                      "v225/generate225.py": OLD_GENERATE,
                                      "v225/topology225.py": OLD_TOPOLOGY}}
    require(canonical(previous) == canonical(expected), "unexpected collection inputs")
    return dict(batch=BATCHES[name], current=current, scoring=scoring_files(), replay=hashfile(Path(__file__)))


def compare_cases(before, after):
    require(before.keys() == after.keys(), "different selection arms")
    changed = {}
    for arm, case in before.items():
        old, new = case["ranking"], after[arm]["ranking"]
        require(canonical({**case, "ranking": {}}) == canonical({**after[arm], "ranking": {}}),
                "changed selection or cost")
        require(old.keys() == new.keys() and canonical(old["prior"]) == canonical(new["prior"]),
                "changed prior ranking")
        for method in ("grouped", "capped"):
            changed[arm + "/" + method] = int(canonical(old[method]) != canonical(new[method]))
    return changed


def rescore(folder, mode, lang, generated, labels):
    # This path identifies the original command only. emitted(..., False) never starts it.
    cmd, payload, cases, catalog = inputs(mode, lang, ROOT / "artifacts/kb/e5-local213", generated)
    raw = emitted(folder / (mode + "-" + lang), cmd, False, payload)
    verifier = Replay(catalog, lang, {})
    records, multi, opens, exercise = {}, {}, set(), []
    historical, changed, times = {}, Counter(), Counter()
    for i, ((group, item), line) in enumerate(zip(cases, raw.splitlines(), strict=True)):
        receipt = json.loads(line)
        require(canonical(receipt).encode() == line, "noncanonical receipt")
        clocks(receipt, times, not i)
        old = receipt["data"]
        body = source(item)
        text = body.decode("utf-8-sig")
        decisions = generated.get(item["sha256"], {})
        ctx = prepare(body, lang, decisions)
        held = observation_order(ctx[2], old["records"])
        current, _ = rankings(ctx, held)
        changed.update(compare_cases(old["cases"], current))
        # Verify the old heading convention before projecting Setext contexts.
        # Preserve every other sealed field for the independent read-back.
        nodes = old["graph"]["nodes"]
        require({n: node["context"] for n, node in nodes.items()} == contexts(ctx[0], text, setext=False),
                "changed historical context")
        stamps = contexts(ctx[0], text)
        graph = dict(old["graph"], nodes={n: dict(node, context=stamps[n]) for n, node in nodes.items()})
        data = {**old, "cases": current, "graph": graph}
        readback(body, item["path"], decisions, data, verifier)
        label = labels.get(item["sha256"]) if mode == "author" else None
        record(old, ctx, group, item, text, verifier, label, historical, {}, set())
        record(data, ctx, group, item, text, verifier, label, records, multi, opens)
        if ctx[2]:
            exercise.append(dict(id=lang + "-" + str(i), command="query", level="L2",
                                 profile="D", text=next(iter(ctx[2].values()))))
    require(exercise and opens, "missing probes")
    print(mode, lang, len(cases), "documents", dict(changed), flush=True)
    return dict(metrics={k: documents(v) for k, v in records.items()},
                before={k: documents(v) for k, v in historical.items()},
                differences={k: changes(historical[k], v) for k, v in records.items()},
                baseline={k: changes(records["line/prior"], v) for k, v in records.items()},
                rows=records, changed=changed, multi=multi, refs=sorted(opens)), exercise


def run(root, out, sample, check):
    def historical_projection():
        if not sample:
            return {}
        # Verify recorded labels, library files and model hashes only.
        batch, model = root / "local-model", ROOT / "artifacts/kb/generative225"
        require(hashfile(batch / "sealed.json") == OLD_SAMPLE, "wrong sample receipt")
        return verify_projection(batch, model, dict(fields(model), runner=OLD_GENERATE))

    folder = root / ("sample" if sample else "release-check")
    generated = historical_projection()
    before = check_batch(folder, generated)
    labels = annotations()
    if not check:
        out.mkdir(parents=True, exist_ok=False)
    groups, probes = {}, {}
    for mode, lang in panels(generated):
        result, queries = rescore(folder, mode, lang, generated, labels)
        groups.setdefault(mode, {})[lang] = result
        probes.setdefault(mode, []).extend(queries)
    reader = {mode: verify_reader(out, mode, group, probes[mode], check)
              for mode, group in groups.items()}
    for lang in ("zh", "en"):
        for _, item in panel(lang):
            if not generated or item["sha256"] in generated:
                source(item)
    require(before == check_batch(folder, historical_projection()), "changed batch or implementation")
    report = dict(exercise="fixed_candidates_only", inputs=before, groups=groups, reader=reader)
    final = out / "complete.json"
    if not check:
        save(final, report)
    require(canonical(json.loads(final.read_bytes())) == canonical(report), "changed replay")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    run(args.root, args.output, args.sample, args.check)
