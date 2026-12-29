"""Collect real CLI observations in a fresh exclusive directory. ADR-0040/0044/0045."""
import argparse
import json
from pathlib import Path
import sys

from retrieval224 import HERE, require
from assess221 import emitted, identity
from inputs220 import digest, panel, prior, save, source, targets
from contrast221 import cases
from hybrid215 import catalog
from progress220 import journal
from rerank216 import FILES

ENTRY = HERE / "retrieval224.py"
PARTS = ("author", "controls", "evaluation")
LANGS = ("zh", "en")


def sources():
    names = ["v222/atoms222.py", "v222/blocks222.py", "v223/evidence223.py",
             "v224/retrieval224.py", "v224/behavior224.py", "v224/measure224.py",
             "v224/verify224.py", "v221/compare221.py",
             "v221/worker221.py", "v221/contrast221.py", "v216/benchmark216.py",
             "v216/rerank216.py"]
    return identity() | {k: digest((HERE.parent / k).read_bytes()) for k in names}


def batch(part, lang, e5, bge):
    require(part in PARTS and lang in LANGS, "unknown panel")
    mode = "evaluation" if part == "evaluation" else "author"
    cmd = [sys.executable, "-B", "-X", "utf8", str(ENTRY), mode, lang, str(e5.resolve()),
           str(bge.resolve())]
    view, ids, texts = catalog(mode, lang)
    if mode == "author":
        require(digest(json.dumps((ids, texts)).encode()) == prior.manifest()["index"][lang] and
                view["snapshot_id"] == prior.manifest()["snapshot"], "catalog changed")
    data = (view, ids, texts, targets(view, ids))
    if part == "controls":
        queries = [q for _, q in cases(lang, data[-1])]
        require(len(queries) == 152, "wrong controls")
        return cmd + ["--controls"], json.dumps(queries).encode(), queries, data
    cases_in = list(panel(lang))
    require(len(cases_in) == 60, "incomplete documents")
    if mode == "evaluation":
        cases_in = cases_in[:1]
    for _, item in cases_in:
        source(item)
    return cmd + [r["path"] for _, r in cases_in], None, cases_in, data


def collect(folder, e5, bge):
    before = sources()
    folder.mkdir(parents=True, exist_ok=False)
    spec = dict(files=before, bge=FILES, parts=list(PARTS))
    save(folder / "inputs.json", spec)
    outputs = {}
    with journal(folder / "progress") as event:
        for part in PARTS:
            for lang in LANGS:
                key = part + "-" + lang
                event("running", batch=key)
                print(key, flush=True)
                cmd, payload, inputs, _ = batch(part, lang, e5, bge)
                raw = emitted(folder / key, cmd, True, payload)
                require(len(raw.splitlines()) == len(inputs), "missing output")
                outputs[key] = dict(body=digest(raw), exit=digest((folder / (key + ".exit")).read_bytes()))
                require(before == sources(), "implementation changed")
                print(key, "finished", outputs[key], flush=True)
        save(folder / "sealed.json", dict(input=digest((folder / "inputs.json").read_bytes()),
                                          outputs=outputs))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("folder", "e5", "bge"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    collect(args.folder, args.e5, args.bge)
