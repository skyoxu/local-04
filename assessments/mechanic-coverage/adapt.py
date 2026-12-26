"""Replay frozen inputs, preserving the original scoring program. ADR-0054."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import replay
from local_kb.contracts import canonical, digest, parse, require
from local_kb.adaptation_source import current
from local_kb.adaptation import explicit

PRIOR = "5175354fcc3da2fc8c8bea8b436831063661e4925c5c76e0a1f0af630c667077"
ENGINE = replay.ENGINE.with_name("adaptation.py")
WORKER = """
import json, sys
sys.path.insert(0, ".")
from adaptation import infer
request = json.loads(sys.stdin.buffer.read())
answers = [infer(request["data"], text) for text in request["texts"]]
sys.stdout.buffer.write(json.dumps(answers, sort_keys=True, allow_nan=False).encode())
"""


def predict(data, texts):
    with TemporaryDirectory() as tmp:
        for source in (ENGINE, replay.ENGINE):
            (Path(tmp) / source.name).write_bytes(source.read_bytes())
        request = canonical(dict(data=data, texts=texts), compact=True)
        p = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", WORKER], cwd=tmp,
                           input=request, capture_output=True, timeout=180)
        if p.returncode:
            raise ValueError(p.stderr.decode("utf-8", "replace")[-600:])
        answers = parse(p.stdout)
        require(len(answers) == len(texts), "incomplete predictions")
        return answers


def score(answer, label, data):
    actual = explicit(data, list(answer["references"].values()))
    scores = replay.score(answer, label, actual)
    roots = {draft["root"] for draft in answer["suggestions"]}
    scores["topology"] = any(
        key in label["loops"] and key not in answer["ambiguous"]
        and actual["items"][key]["ref"] == answer["references"].get(key)
        and actual["items"][key]["ref"] in roots
        and actual["items"][key]["profile"]["space"]["topology"] == label["space"]
        for key in answer["loops"])
    return scores


def compare():
    prior = replay.replay()
    require(digest(canonical(prior)) == PRIOR, "historical replay changed")
    raw = (replay.HERE/"gdds.json.gz").read_bytes()
    gold = (replay.HERE/"reference.json").read_bytes()
    require(digest(raw) == replay.TEXTS and digest(gold) == replay.LABELS, "sample drift")
    data = current()
    labels = parse(gold)
    answers = predict(data, parse(gzip.decompress(raw)))
    scores = [score(a, label, data) for a, label in zip(answers, labels)]
    cases = []
    for label, old, new, answer in zip(labels, prior["infer"]["cases"], scores, answers):
        lost = [k for k, v in new.items() if v is False and old["scores"][k] is True]
        cases.append(dict(path=label["path"], scores=new, previous=old["scores"],
                          regressions=lost, output=answer))
    return dict(prior=PRIOR, labels=replay.LABELS, texts=replay.TEXTS, engine=digest(ENGINE.read_bytes()),
                version=data["inference_version"], pin=data["inference_sha256"], h2_eligible=False,
                totals=replay.totals(scores), big=replay.totals(scores[:50]),
                small=replay.totals(scores[50:]), controls=replay.controls(data), cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(canonical(result))
    print(json.dumps(result["totals"]))
