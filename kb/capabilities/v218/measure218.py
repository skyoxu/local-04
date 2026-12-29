"""Locked, offline single-line cohorts. ADR-0040, ADR-0044, ADR-0045."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v217"))
import measure217 as prior
from measure217 import ROOT, digest, base, require, environment, sample, peak_mib, latency
from context218 import ARMS, search, Index, validate_text

PIN = "cb0e3fa08fa5e6c994d834d0defe8203f864b2c65769ec9ca4576e7e423f7d38"
GROUPS = ("prior", "native", "new", "blind")


def sources():
    paths = ["context218.py", "measure218.py", "trial218.py", "score218.py", "blind.json", "controls.json"]
    inputs = [HERE / n for n in paths]
    inputs += [HERE.parent / ("v2" + str(v)) / ("build2" + str(v) + ".py")
               for v in (5, 9, 10, 11, 12, 13, 14)]
    inputs += [HERE.parent / name for name in ("v23/reader.py", "v24/reader24.py", "v24/release24.py")]
    return prior.sources() | {file.name: digest(file.read_bytes()) for file in inputs}


START = sources()


def manifest():
    panel = prior.manifest()
    raw = (HERE / "blind.json").read_bytes()
    require(digest(raw) == PIN, "blind panel changed")
    panel["groups"]["blind"] = json.loads(raw)
    rows = [row for group in GROUPS for row in panel["groups"][group]]
    require(len({r["sha256"] for r in rows}) == len(rows) == 96, "duplicate original")
    return panel


def line_at(t, key, group):
    path = ROOT / t["path"]
    require(path.resolve() == path and path.is_relative_to(ROOT / "artifacts/kb"), "bad source path")
    body = path.read_bytes()
    require(digest(body) == t["sha256"], "source changed")
    lines = body.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    loc = t[key]
    require(type(loc) is int and 1 <= loc <= len(lines), "invalid line")
    text = lines[loc-1]
    q, offset = (text.strip(), len(text) - len(text.lstrip())) if group == "prior" else (text, 0)
    require(digest(q.encode()) == t[key + "_hash"], "line changed")
    validate_text(q, t["lang"])
    return q, offset


def queries(lang):
    groups = manifest()["groups"]
    for group in GROUPS:
        rows = groups[group]
        require(len(rows) == 24 and sum(t["lang"] == lang for t in rows) == 12, "panel size")
        for t in rows:
            if t["lang"] != lang:
                continue
            require(t["line"] != t["control"], "identical line")
            for key in ("line", "control"):
                q, offset = line_at(t, key, group)
                yield group, t["i"], key, q, offset


def measure(lang, arm, model):
    require(os.getenv("TOKENIZERS_PARALLELISM") == "false", "unexpected tokenizer parallelism")
    require(START == sources(), "sources changed before run")
    items = list(queries(lang))
    index, setup = sample(lambda: Index("author", lang, model, True))
    fp = digest(json.dumps((index.ids, index.texts)).encode())
    panel = manifest()
    require(fp == panel["index"][lang] and index.view["snapshot_id"] == panel["snapshot"],
            "wrong catalog")
    warm = "\u9009\u62e9\u52a8\u4f5c" if lang == "zh" else "choose action"
    _, warmup = sample(lambda: search(index, warm, arm))
    rows = []
    for group, i, key, phrase, offset in items:
        row, timing = sample(lambda: search(index, phrase, arm))
        rows.append(dict(group=group, i=i, key=key, offset=offset, timing=timing, **row))
    require(items == list(queries(lang)) and START == sources(), "inputs changed")
    return dict(panel=PIN, instance=os.getenv("LOCAL04_WORKER"), sources=START, index=fp,
                environment=environment(), model=str(model.resolve()),
                warmup=warmup, pid=os.getpid(), arm=arm, lang=lang,
                setup=setup, peak=peak_mib(), latency=latency(rows[::2]), rows=rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("arm", choices=ARMS)
    cli.add_argument("model", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    report = measure(args.lang, args.arm, args.model)
    with args.destination.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(report, stream, allow_nan=False)
    print(args.lang, args.arm, len(report["rows"]))
