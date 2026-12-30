"""Same-language literal retrieval. No labels or target IDs. ADR-0040/0043/0044/0045/0065."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from topology225 import HERE, base, key, links, proposals, require
from selection225 import prepare, rankings
from generator225 import canonical
from manuscript221 import retrieve, scope, check_record
from budget219 import Index
sys.path.insert(0, str(HERE.parent / "v216"))
from benchmark216 import sample, peak_mib


def project(raw, document, ctx, records, expected, refs, corpus):
    text = raw.decode("utf-8-sig")
    revision = sha256(raw).hexdigest()
    for row in records.values():
        check_record(row, expected, refs)
        require(all(type(row[k]) is type(val) for k, val in expected.items()) and
                all(type(r[k]) is int for r in row["routes"] for k in ("start", "end")),
                "bad route types")
    cases, orders = rankings(ctx, records)
    graph = links(ctx[0], text, expected, document, revision)
    proposals(graph, orders, corpus, raw, refs)
    return dict(graph=graph, cases=cases, records=records,
                calls=sum(len(r["routes"]) for r in records.values()))


def decisions(raw):
    if not raw:
        return {}
    check = {name: {int(k): v for k, v in branch.items()} for name, branch in raw.items()}
    require(json.loads(canonical(check)) == raw, "ambiguous numbers")
    return check


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("mode", choices=("author", "evaluation"))
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("model", type=Path)
    cli.add_argument("files", type=Path, nargs="+")
    args = cli.parse_args()
    payload = sys.stdin.buffer.read()
    samples = json.loads(payload)
    require(type(samples) is dict and canonical(samples).encode() == payload, "invalid dispositions")
    index, load = sample(lambda: Index(args.mode, args.lang, args.model, True))
    corpus = dict(zip(index.ids, index.texts, strict=True))
    for path in args.files:
        text, revision = base.read_file(path)
        raw = path.read_bytes()
        require(sha256(raw).hexdigest() == revision, "changed document")
        generated = decisions(samples.pop(revision, {}))
        ctx, scan = sample(lambda: prepare(raw, args.lang, generated))
        records, run = sample(lambda: {n: retrieve(index, q) for n, q in ctx[2].items()})
        data, build = sample(lambda: project(raw, key(path.as_posix()), ctx, records,
                                             scope(args.lang, index.view), index.refs, corpus))
        print(canonical(dict(data=data, times=dict(index=load, scan=scan, run=run, build=build),
                             peak_mib=peak_mib())), flush=True)
        load = None
    require(not samples, "wrong generated source")


if __name__ == "__main__":
    main()
