"""Isolated candidate replay and assessment primitives. ADR-0056."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import pairing_replay as pairing
from pairing_replay import adapt, replay, latest
from local_kb.contracts import canonical, digest, parse, require
from local_kb.semantic_source import semantic

ENGINE = pairing.ENGINE.with_name("semantic.py")
PRIOR = "a51f9994d6cc10462518eb84f7aff60cfbabc68ceed73efd43f4f377e3b9760b"
SOURCES = (replay.ENGINE, adapt.ENGINE, pairing.ENGINE, ENGINE)


def fingerprint(data):
    return dict(reader={p.name: digest(p.read_bytes()) for p in SOURCES},
                projection=digest(canonical(data)), pin=data["inference_sha256"])


def predict(data, texts):
    require(texts and all(isinstance(t, str) and t.strip() for t in texts), "invalid batch")
    with TemporaryDirectory() as tmp:
        for source in SOURCES:
            (Path(tmp)/source.name).write_bytes(source.read_bytes())
        worker = adapt.WORKER.replace("from adaptation import", "from semantic import")
        p = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", worker], cwd=tmp,
                           input=canonical(dict(data=data, texts=texts), compact=True),
                           capture_output=True, timeout=300)
        require(p.returncode == 0, p.stderr.decode("utf-8", "replace")[-500:])
        answers = parse(p.stdout)
        require(len(answers) == len(texts) and all(a["h2_eligible"] is False for a in answers),
                "incomplete or invalid response")
        return answers


def compare():
    old = pairing.compare()
    require(digest(canonical(old)) == PRIOR, "historical result mismatch")
    raw, labels = [(replay.HERE/n).read_bytes() for n in ("gdds.json.gz", "reference.json")]
    require(digest(raw) == replay.TEXTS and digest(labels) == replay.LABELS, "corpus drift")
    data = semantic()
    answers = predict(data, parse(gzip.decompress(raw)))
    rows, scores = [], []
    for answer, label, previous in zip(answers, parse(labels), old["cases"]):
        new = adapt.score(answer, label, data)
        scores.append(new)
        lost = [k for k, v in new.items() if v is False and previous["scores"][k] is True]
        rows.append(dict(path=label["path"], previous=previous["scores"], scores=new,
                         before=previous["after"], after=pairing.classify(answer, label),
                         regressions=lost, output=answer))
    return dict(baseline=PRIOR, reader=fingerprint(data), totals=replay.totals(scores),
                controls=replay.controls(data), cases=rows)


def save(path, result):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(canonical(result))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("--output", required=True, type=Path)
    target = cli.parse_args().output
    result = compare()
    save(target, result)
    print(json.dumps(result["totals"]))
