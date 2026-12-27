"""One-shot proxy holdout and paired historical replay. ADR-0058."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import hybrid_replay as prior
from hybrid_replay import ROOT, canonical, digest, parse, pinned, require, save

PROTOCOL = "951a4b3c1d6bb6c45c0cf18a4d5a76346bf8c4e0ebb57cf85eebf4d1196b9a99"
SCRIPT = prior.MODULES[0].with_name("mechanic_review.py")
WORKER = """
import sys, json
sys.path.insert(0, ".")
from hybrid import Index, infer
from mechanic_review import screen
batch = json.loads(sys.stdin.buffer.read())
d = batch["data"]
idx = Index(d)
rows = []
for text in batch["texts"]:
    base = infer(d, text, idx)
    rules = screen(d, text, False, idx)
    expanded = screen(d, text, True, idx)
    rows.append([base, rules, expanded])
sys.stdout.buffer.write(json.dumps(rows, allow_nan=False, sort_keys=True).encode())
"""


def fingerprint():
    sources = ("review_replay", "hybrid_replay", "semantic_replay", "gdi_audit",
               "design_holdout", "transfer", "adapt", "replay", "pairing_replay")
    paths = [ROOT/(s+".py") for s in sources] + [SCRIPT, SCRIPT.parent.parent/"mechanic_infer.py"]
    return dict(protocol=PROTOCOL, hybrid=prior.LOCK,
                files={p.name: digest(p.read_bytes()) for p in paths})


def predict(data, texts, lock, pin):
    with TemporaryDirectory() as tmp:
        for path in (*prior.MODULES, SCRIPT):
            code = path.read_bytes()
            expected = pin["files"] if path == SCRIPT else lock["reader"]
            require(digest(code) == expected[path.name], "worker drift")
            (Path(tmp)/path.name).write_bytes(code)
        payload = canonical(dict(data=data, texts=texts), compact=True)
        p = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", WORKER],
                           cwd=tmp, input=payload, capture_output=True, timeout=480)
        require(p.returncode == 0, p.stderr.decode("utf-8", "replace")[-500:])
        answers = parse(p.stdout)
    require(len(answers) == len(texts) > 0, "incomplete batch")
    return list(zip(*answers, strict=True))


def read_ogm(z, spec, data):
    aliases = parse(pinned("transfer.json", spec["alias"]))["alias"]
    paths = sorted(n for n in z.namelist() if "/data/" in n and n.endswith(".json"))
    keys = {Path(path).stem for path in paths}
    require(len(paths) == len(keys) == 223 and spec["ogm"].keys() <= keys, "wrong OGM set")
    for path in paths:
        obj = json.loads(z.read(path))
        genres = set()
        for genre in obj["genres"]:
            slug = re.sub("[^a-z0-9]+", "-", genre.casefold()).strip("-")
            genres.add(aliases.get(slug, slug))
        target = spec["ogm"].get(Path(path).stem)
        yield obj["description"].strip(), dict(loops=[target] if target else [],
                                                guides=sorted(genres & data["guides"].keys()))


def read_tasks(z, spec):
    paths = sorted(n for n in z.namelist() if n.endswith("/task.yaml") and "/atom_" in n)
    require(len(paths) == len(spec["tasks"]) == 21, "wrong GLB subset")
    for path, label in zip(paths, spec["tasks"]):
        require(digest(z.read(path)) == label["task"], "task label changed")
        doc = z.read(path.replace("task.yaml", "game/README.md")).decode("utf-8-sig")
        yield re.sub(r"(?m)^# .*$", "", doc).strip(), label


def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def holdout(raw, data, old):
    spec = parse(pinned("review-protocol.json", PROTOCOL))
    prior_texts = {normalize(t) for texts, _ in old.values() for t in texts}
    # Exclude complete normalized passages present in the inference projection or historical set.
    corpus = "\n".join(sorted(prior_texts)) + "\n" + normalize(json.dumps(data, ensure_ascii=False))
    seen, suites, excluded = set(), {}, {}
    for source in ("ogm", "glb"):
        blob = (raw/(source+".zip")).read_bytes()
        require(digest(blob) == spec["archives"][source], "source archive drift")
        texts, labels, dropped = [], [], []
        with ZipFile(BytesIO(blob)) as z:
            rows = read_ogm(z, spec, data) if source == "ogm" else read_tasks(z, spec)
            for text, label in rows:
                key = normalize(text)
                if not key or key in seen or key in corpus:
                    dropped.append(digest(text.encode()))
                    continue
                require(set(label["guides"]) <= data["guides"].keys() and
                        all(data["items"][k]["role"] == "loop" for k in label["loops"]),
                        "invalid label")
                seen.add(key)
                texts.append(text)
                labels.append(label)
        suites[source] = texts, labels
        excluded[source] = dropped
    return suites, excluded


def compare(name, data, texts, labels, answers):
    base, rules, expanded = answers
    for text, b, r, e in zip(texts, base, rules, expanded, strict=True):
        require("hybrid" not in r and r["presentation"]["view"] == "rules", "leaked expansion")
        require(e["presentation"]["view"] == "expanded" and
                e["presentation"]["masked"] == r["presentation"]["masked"], "inconsistent mask")
        if not r["presentation"]["masked"]:
            require(b == {k: v for k, v in e.items() if k != "presentation"}, "unexpected drift")
        prior.validate(data, r, e, text)
    result = {}
    for mode, rows in zip(("original", "folded", "expanded"), answers):
        origin = rules if mode == "expanded" else rows
        view = prior.summarize(name, data, texts, labels, rows, origin)
        view["counts"] = dict(
            inputs=len(rows), masked=sum(bool(a.get("presentation", {}).get("masked")) for a in rows),
            returned=sum(bool(a["loops"] or a["guides"]) for a in rows),
            loops=sum(len(a["loops"]) for a in rows), guides=sum(len(a["guides"]) for a in rows))
        for row in view["rows"]:
            row["added"] = sorted(row["added"])
        result[mode] = view
    return result


def evaluate(raw):
    pin = parse((ROOT/"review-reader.json").read_bytes())
    require(pin == fingerprint(), "review reader drift")
    data, lock = prior.load()
    old = prior.datasets(raw, data, lock)
    fresh, excluded = holdout(raw, data, old)
    results = {}
    for name, (texts, labels) in {**old, **fresh}.items():
        if name == "supported":
            continue
        answers = predict(data, texts, lock, pin)
        results[name] = compare(name, data, texts, labels, answers)
        if name == "gdi":
            results["supported"] = compare("supported", data, texts, old["supported"][1], answers)
        print(name, len(texts), flush=True)
    return dict(pin=pin, excluded=excluded, cases=results, controls=prior.replay.controls(data))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("--archives", required=True, type=Path)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    require(not args.output.exists(), "existing result")
    save(args.output, evaluate(args.archives))
