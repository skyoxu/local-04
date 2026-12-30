"""Separate contextual quote probe, outside retrieval. ADR-0043/0044/0045."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryFile
import sys

from fields225 import PASSES, canonical, check, excerpt, locate, model_files
from generate225 import ROOT, HERE, fixed, save, hashfile, journal, receipt_guard
from inputs220 import source

LABELS = HERE / "field-spans.json"
PIN = "86640a27c162ca0d12f4658d625673fe73cd275fc0306d604d26bca5034c1a93"
WORKER = HERE / "fields225.py"
ROLES = ("actor", "condition", "effect", "exception")


def classify(span, target):
    if span is None:
        return "omitted" if target else "absent"
    if isinstance(span, str):
        return "unresolved"
    if not target:
        return "extra"
    if span == target:
        return "exact"
    if (span[0] <= target[0] and span[1] >= target[1] and
            span[1]-span[0] <= target[1]-target[0]+12):
        return "covers"
    return "wrong"


def panel_data(task):
    check(hashfile(LABELS) == PIN, "different benchmark")
    cases = fixed()
    prompts, labels = [], []
    for item, (n, *gold) in zip(cases, json.loads(LABELS.read_bytes()), strict=True):
        raw = source(item)
        text = raw.decode("utf-8-sig")
        q, prompt = excerpt(text, n, task)
        prompts.append(prompt)
        check(len(gold) == 4 and all(t is None or 0 <= t[0] < t[1] <= len(q) for t in gold),
              "invalid anchor")
        labels.append((item, n, q, gold, prompt))
    return canonical(prompts).encode(), labels


def run_once(folder, model, task, payload, replay):
    cmd = [sys.executable, "-B", "-X", "utf8", str(WORKER), str(model.resolve()), task]
    stream, error, stamp = (folder / (task + s) for s in (".jsonl", ".stderr", ".exit"))
    if not replay:
        with stream.open("xb") as sink, error.open("xb") as err, TemporaryFile() as prompts:
            prompts.write(payload)
            prompts.seek(0)
            proc = subprocess.run(cmd, cwd=ROOT, stdin=prompts, stdout=sink, stderr=err, timeout=1800)
        save(stamp, dict(command=cmd, input=sha256(payload).hexdigest(), output=hashfile(stream),
                         err=hashfile(error), code=proc.returncode))
    known = b"llama_context: n_ctx_seq (4096) < n_ctx_train (32768) -- the full capacity of the model will not be utilized"
    artifacts = {path: hashfile(path) for path in (stamp, stream, error)}
    body = stream.read_bytes()
    expected = dict(command=cmd, input=sha256(payload).hexdigest(), output=sha256(body).hexdigest(),
                    err=hashfile(error), code=0)
    check(expected["output"] == artifacts[stream] and error.read_bytes().strip() in (b"", known) and
          canonical(json.loads(stamp.read_bytes())) == canonical(expected), "field process failed")
    return body.splitlines(), expected, artifacts


def score_roles(spans, labels):
    results = {}
    for i, role in enumerate(ROLES):
        span = spans[i]
        mark = classify(span, labels[i])
        if isinstance(span, list) and any(j != i and other and
                max(other[0], span[0]) < min(other[1], span[1]) for j, other in enumerate(labels)):
            mark = "overlap"
        results[role] = mark
    return results


def scores(task, output, labels):
    counts, cases = {lang: Counter() for lang in ("zh", "en")}, []
    for line, (item, n, q, gold, prompt) in zip(output, labels, strict=True):
        row = json.loads(line)
        check(canonical(row).encode() == line and row["task"] == task and
              row["prompt"] == sha256(prompt.encode()).hexdigest() and
              all(type(row[k]) in (int, float) and math.isfinite(row[k]) and row[k] >= 0
                  for k in ("wall", "cpu")), "invalid timing")
        observed = locate(q, row["answer"])
        marks = score_roles(observed, gold)
        stats = counts[item["lang"]]
        stats.update(marks.values())
        stats.update(cpu=row["cpu"], wall=row["wall"], required=sum(t is not None for t in gold))
        stats["required_hit"] += sum(v in ("exact", "covers") for v in marks.values())
        stats["quote"] += sum(type(s) is list for s in observed)
        stats["all"] += int(set(marks.values()) <= {"absent", "exact"})
        cases.append(dict(source=item["sha256"], line=n, coordinates=observed, marks=marks))
    return dict(counts=counts, cases=cases)


def execute(folder, model, replay):
    with receipt_guard() as (hold, verify):
        _evaluate(folder, model, replay, hold, verify)


def _evaluate(folder, model, replay, hold, verify):
    def scope():
        return dict(model=model_files(model), files={p.name: hashfile(p) for p in
                    [WORKER, Path(__file__), HERE / "generate225.py", LABELS]}, panel=fixed())

    before = scope()
    result, artifacts = dict(inputs=before, runs={}), {}
    for task in PASSES:
        payload, labels = panel_data(task)
        rows, stamp, observed = run_once(folder, model, task, payload, replay)
        hold(observed)
        artifacts.update(observed)
        result["runs"][task] = dict(receipt=stamp, **scores(task, rows, labels))
    check(all(hashfile(path) == digest for path, digest in artifacts.items()), "changed field receipt")
    for task, initial in result["runs"].items():
        payload, _ = panel_data(task)
        _, final, files = run_once(folder, model, task, payload, True)
        check(canonical(final) == canonical(initial["receipt"]) and
              all(artifacts[path] == digest for path, digest in files.items()), "field replay drift")
    check(all(hashfile(path) == digest for path, digest in artifacts.items()), "changed field receipt")
    check(scope() == before, "source drift")
    verify()
    completed = folder / "complete.json"
    if not replay:
        save(completed, result)
    check(canonical(json.loads(completed.read_bytes())) == canonical(result), "score drift")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("folder", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        done = (args.folder / "progress").read_bytes().splitlines()
        check(json.loads(done[-1]) == {"step": "complete"}, "incomplete")
        execute(args.folder, args.model, True)
    else:
        args.folder.mkdir(parents=True, exist_ok=False)
        with journal(args.folder / "progress"):
            execute(args.folder, args.model, False)
