"""Paired original-language inference on frozen inputs. ADR-0040, ADR-0044, ADR-0045."""
import argparse
import json
import os
from pathlib import Path
from budget219 import ARMS, HERE, Index, require, search
import measure218 as prior
from measure218 import digest, environment, sample, peak_mib, latency, line_at

PIN = "8898e6239422c1c7c1b9e1f158a7514472ec3320792aeccf2a2f99266c6cdff9"
GROUPS = (*prior.GROUPS, "fresh")


def sources():
    files = ("budget219.py", "measure219.py", "trial219.py", "score219.py", "fresh.json")
    return prior.sources() | {name: digest((HERE / name).read_bytes()) for name in files}


START = sources()


def manifest():
    panel = prior.manifest()
    raw = (HERE / "fresh.json").read_bytes()
    require(digest(raw) == PIN, "fresh panel changed")
    fresh = json.loads(raw)
    panel["groups"]["fresh"] = fresh
    rows = [row for group in GROUPS for row in panel["groups"][group]]
    require(len({r["sha256"] for r in rows}) == len(rows) == 120, "duplicate original")
    require(len({r["i"] for r in fresh}) == 24, "duplicate sample")
    return panel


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
