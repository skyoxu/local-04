"""Offline reproduction on locked original lines, ADR-0040 and ADR-0045."""
from pathlib import Path
import sys
import os
import argparse
import platform
from uuid import uuid4
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "v216")]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sources():
    paths = (HERE / "protected217.py", HERE / "measure217.py", HERE / "score217.py",
             HERE / "trial217.py", HERE / "originals.json", HERE.parent / "v215/model.json",
             HERE.parent / "v215/hybrid215.py", HERE.parent / "v216/benchmark216.py",
             HERE.parent / "v216/rerank216.py", HERE.parent / "v214/evaluate214.py")
    return {f.name: digest(f.read_bytes()) for f in paths}


START = sources()
from protected217 import Index, search, ARMS, require
from benchmark216 import sample, peak_mib, latency
from hybrid215 import base

PIN = "35a61898cd707debadd73b9cea5c458257c78a5c7db1bad843089f92d2bf4577"


def environment():
    return dict(platform=platform.platform(), cpu=platform.processor() or platform.machine(),
                count=os.cpu_count(), python=platform.python_version(), threads=3,
                tokenizer_parallelism="false")


def manifest():
    raw = (HERE / "originals.json").read_bytes()
    require(digest(raw) == PIN, "panel changed")
    return json.loads(raw)


def queries(lang):
    panel = manifest()
    seen = set()
    for group in ("prior", "native", "new"):
        rows = panel["groups"][group]
        require(len(rows) == 24 and sum(t["lang"] == lang for t in rows) == 12, "panel size")
        for t in rows:
            require(t["sha256"] not in seen, "repeated source")
            seen.add(t["sha256"])
            if t["lang"] != lang:
                continue
            path = ROOT / t["path"]
            require(path.resolve() == path and path.is_relative_to(ROOT / "artifacts/kb"), "bad source path")
            body = path.read_bytes()
            require(digest(body) == t["sha256"], "source changed")
            lines = body.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
            require(t["line"] != t["control"], "identical line")
            for key in ("line", "control"):
                loc = t[key]
                require(type(loc) is int and 1 <= loc <= len(lines), "invalid line")
                q = lines[loc-1]
                if group == "prior":
                    q = q.strip()
                require(digest(q.encode()) == t[key + "_hash"], "line changed")
                require(bool(base.HAN.search(q)) == (lang == "zh"), "wrong language")
                yield group, t["i"], key, q


def measure(lang, arm, model):
    require(os.getenv("TOKENIZERS_PARALLELISM") == "false", "unexpected tokenizer parallelism")
    require(START == sources(), "sources changed before run")
    items = list(queries(lang))
    index, setup = sample(lambda: Index("author", lang, model, arm != "dense"))
    fp = digest(json.dumps((index.ids, index.texts)).encode())
    panel = manifest()
    require(fp == panel["index"][lang] and index.view["snapshot_id"] == panel["snapshot"],
            "wrong catalog")
    _, warmup = sample(lambda: search(index, "\u9009\u62e9\u52a8\u4f5c" if lang == "zh" else "choose action", arm))
    visible = base.visible_body()
    rows = []
    for group, i, key, phrase in items:
        row, timing = sample(lambda: search(index, phrase, arm))
        rows.append(dict(group=group, i=i, key=key, visible=bool(list(visible(phrase))),
                         timing=timing, **row))
    require(items == list(queries(lang)), "inputs changed")
    require(START == sources(), "sources changed during run")
    return dict(panel=PIN, instance=os.getenv("LOCAL04_WORKER"), sources=START,
                environment=environment(), warmup=warmup, pid=os.getpid(), arm=arm, lang=lang, index=fp,
                engine=digest((HERE / "protected217.py").read_bytes()), setup=setup,
                peak=peak_mib(), latency=latency(rows[::2]), rows=rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("arm", choices=ARMS)
    cli.add_argument("model", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    require(os.environ.get("TOKENIZERS_PARALLELISM") == "false", "disable tokenizer parallelism")
    require(not args.destination.exists(), "existing result")
    result = measure(args.lang, args.arm, args.model)
    payload = json.dumps(result, indent=1, allow_nan=False)
    # Windows rename refuses an existing target. On other hosts use exclusive creation.
    dest = args.destination
    temporary = dest.with_name(dest.name + "." + uuid4().hex + ".pending") if os.name == "nt" else dest
    with temporary.open("x", encoding="utf8", newline="\n") as stream:
        stream.write(payload)
    if temporary != dest:
        temporary.rename(dest)
    print(args.lang, args.arm, len(result["rows"]), digest(payload.encode()))
