"""Frozen rule, lexical, and semantic replay on the same inputs. ADR-0057."""
import argparse
from collections import Counter
import gzip
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import design_holdout
import gdi_audit
import new_briefs
from semantic_replay import (SOURCES, adapt, canonical, digest, fingerprint, pairing, parse, replay,
                             require, save)
from local_kb.hybrid_source import hybrid

LOCK = "69291221809ca522b6bc9b7244b831caaa8c165067abca7c680df5bdf71a2ed3"
ROOT = replay.HERE
MODULES = (*SOURCES, SOURCES[0].with_name("concept_index.py"), SOURCES[0].with_name("hybrid.py"))
MODES = ("rules", "lexical", "hybrid")
WORKER = """
import sys, json
sys.path.insert(0, ".")
from hybrid import Index, infer
r = json.loads(sys.stdin.buffer.read())
index = Index(r["data"])
results = [infer(r["data"], t, index, r["mode"]) for t in r["texts"]]
sys.stdout.buffer.write(json.dumps(results, allow_nan=False, sort_keys=True).encode())
"""


def pinned(name, sha):
    blob = (ROOT/name).read_bytes()
    require(digest(blob) == sha, "unexpected input " + name)
    return blob


def load():
    gdi_audit.readers()
    lock = parse(pinned("hybrid-reader.json", LOCK))
    data = hybrid()
    identity = fingerprint(data)
    identity["reader"] = {p.name: digest(p.read_bytes()) for p in MODULES}
    require(all(lock[k] == v for k, v in identity.items()) and tuple(lock["modes"]) == MODES,
            "runtime changed")
    return data, lock


def predict(data, texts, mode, lock):
    require(mode in MODES and texts and all(isinstance(s, str) and s.strip() for s in texts),
            "invalid inputs")
    with TemporaryDirectory() as tmp:
        for module in MODULES:
            code = module.read_bytes()
            require(digest(code) == lock["reader"][module.name], "worker drift")
            (Path(tmp)/module.name).write_bytes(code)
        body = canonical(dict(data=data, texts=texts, mode=mode), compact=True)
        p = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", WORKER],
                           cwd=tmp, input=body, capture_output=True, timeout=360)
        require(p.returncode == 0, p.stderr.decode("utf-8", "replace")[-500:])
        answers = parse(p.stdout)
    require(len(answers) == len(texts), "incomplete predictions")
    return answers


def datasets(raw, data, lock):
    a2z = parse(gzip.decompress(pinned("gdds.json.gz", replay.TEXTS)))
    gold = parse(pinned("reference.json", replay.LABELS))
    require(len(a2z) == len(gold) == 100 and all(digest(t.encode()) == l["sha256"]
            for t, l in zip(a2z, gold)), "unpaired A2Z")
    gdi, population = gdi_audit.transfer.load((raw/"gdi.zip").read_bytes(), data["guides"].keys())
    reviewed = gdi_audit.checked(gdi)
    texts = [t for t, _ in gdi]
    designs, labels = design_holdout.population((raw/"glb.zip").read_bytes(), a2z+texts)
    briefs = parse(pinned("new-briefs.json", new_briefs.PIN))
    negatives = parse(pinned("hybrid-negatives.json", lock["negative"]))
    verified = [{dim: [k for k, tag in r[dim].items() if tag["status"] == "supported"
                       and not tag.get("scope")] for dim in ("loops", "guides")} for r in reviewed]
    return dict(a2z=(a2z, gold), gdi=(texts, [l for _, l in gdi]), supported=(texts, verified),
                brief=(designs["brief"], labels), full=(designs["full"], labels),
                original=([s["body"] for s in briefs], briefs),
                negatives=(negatives, [dict(loops=[], guides=[]) for _ in negatives]))


def validate(data, origin, out, text):
    for name in ("loops", "guides", "related", "suggestions", "pairings"):
        require(out[name][:len(origin[name])] == origin[name], "changed prior " + name)
    require(not out["h2_eligible"] and len(out["loops"]) <= 3 and len(out["guides"]) <= 3
            and len(out["related"]) <= 6, "invalid candidate set")
    if origin["status"] == "partial":
        require(out["status"] == "partial" and not out.get("hybrid", {}).get("added"), "gap bypass")
    for key in out["loops"]:
        require(data["items"][key]["role"] == "loop", "support as root")
    for hit in out.get("hybrid", {}).get("added", {}).values():
        require(all(text[a:b] == e["term"] for (a,b),e in zip(hit["spans"], hit["evidence"])),
                "incorrect evidence offset")
    for p in out["pairings"]:
        require(p == pairing.proposal(data, p["request"]), "wrong policy")


def summarize(name, data, texts, labels, answers, origin):
    rows, scores = [], []
    for t, label, a, base in zip(texts, labels, answers, origin):
        validate(data, base, a, t)
        score = (adapt.score(a, label, data) if name == "a2z"
                 else gdi_audit.transfer.score(a, label))
        scores.append(score)
        rows.append(dict(id=digest(t.encode()), scores=score, loops=a["loops"], guides=a["guides"],
                         added=a.get("hybrid", {}).get("added", {}), status=a["status"]))
    summary = dict(rows=rows, totals=replay.totals(scores))
    if name == "a2z":
        summary["composition"] = dict(Counter(pairing.classify(a, r)
                                      for a, r in zip(answers, labels) if r["aux"] != "-"))
    return summary


def compare(raw):
    data, lock = load()
    suites = datasets(raw, data, lock)
    results = {}
    for name, (texts, labels) in suites.items():
        if name == "supported":
            continue
        result = results[name] = {}
        for mode in MODES:
            answers = predict(data, texts, mode, lock)
            if mode == "rules":
                origin = answers
            result[mode] = summarize(name, data, texts, labels, answers, origin)
            if name == "gdi":
                results.setdefault("supported", {})[mode] = summarize(
                    "supported", data, texts, suites["supported"][1], answers, origin)
        print(name, result["hybrid"]["totals"], flush=True)
    return dict(reader=LOCK, cases=results, controls=replay.controls(data))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("--archives", required=True, type=Path)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    require(not args.output.exists(), "existing output")
    save(args.output, compare(args.archives))
