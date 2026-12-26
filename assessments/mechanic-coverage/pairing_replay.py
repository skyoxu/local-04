"""Version-isolated regression of pairing and priorities. ADR-0055."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import adapt
from adapt import replay
from local_kb.contracts import canonical, digest, parse, require
from local_kb.pairing_source import latest
from local_kb.pairing import proposal

PRIOR = "8062360eeb2510b06f2d822e6592c98be2888bf9d163ea89cbccb99bddb5932c"
ENGINE = adapt.ENGINE.with_name("pairing.py")


def predict(data, texts, module="pairing"):
    require(module in ("pairing", "adaptation"), "unknown worker")
    with TemporaryDirectory() as tmp:
        for source in (replay.ENGINE, adapt.ENGINE, ENGINE):
            (Path(tmp)/source.name).write_bytes(source.read_bytes())
        worker = adapt.WORKER.replace("from adaptation import", "from " + module + " import")
        p = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", worker], cwd=tmp,
                           input=canonical(dict(data=data, texts=texts), compact=True),
                           capture_output=True, timeout=300)
        if p.returncode:
            raise ValueError(p.stderr.decode("utf-8", "replace")[-500:])
        answers = parse(p.stdout)
        require(len(answers) == len(texts), "incomplete predictions")
        return answers


def classify(answer, label):
    if label["aux"] == "-":
        return None
    roots = {answer["references"].get(n) for n in label["loops"]} - {None}
    aux = answer["references"].get(label["aux"])
    if any(s["root"] in roots and s["status"] == "review" and aux in s["members"]
           for s in answer["suggestions"]):
        return "included"
    for p in answer.get("pairings", []):
        if p["root"] in roots and aux in p["members"] and p["status"] == "review":
            return p["mode"]
    if any(s["root"] in roots and any(skip["key"] == label["aux"] for skip in s["skipped"])
           for s in answer["suggestions"]):
        return "blocked"
    return "related" if aux else "missing"


def compare():
    prior = adapt.compare()
    require(digest(canonical(prior)) == PRIOR, "prior replay drift")
    raw = (replay.HERE/"gdds.json.gz").read_bytes()
    gold = (replay.HERE/"reference.json").read_bytes()
    require(digest(raw) == replay.TEXTS and digest(gold) == replay.LABELS, "corpus drift")
    data = latest()
    answers = predict(data, parse(gzip.decompress(raw)))
    cases, scores = [], []
    for answer, label, old in zip(answers, parse(gold), prior["cases"]):
        score = adapt.score(answer, label, data)
        for field in ("guides", "loops", "related"):
            require(set(answer[field]) == set(old["output"][field]), "candidate drift")
        for pair in answer["pairings"]:
            require(pair == proposal(data, pair["request"]), "proposal mismatch")
        scores.append(score)
        lost = [k for k, v in score.items() if v is False and old["scores"][k] is True]
        cases.append(dict(path=label["path"], scores=score, previous=old["scores"],
                          before=classify(old["output"], label), after=classify(answer, label),
                          regressions=lost, output=answer))
    return dict(prior=PRIOR, engine=digest(ENGINE.read_bytes()), pin=data["inference_sha256"],
                totals=replay.totals(scores), big=replay.totals(scores[:50]),
                small=replay.totals(scores[50:]), controls=replay.controls(data),
                cases=cases, h2_eligible=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(canonical(result))
    print(json.dumps(result["totals"]))
