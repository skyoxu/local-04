"""Verify candidate reopens and the unchanged D-profile wire contract. ADR-0040/0045."""
import argparse
import json
from pathlib import Path
from itertools import count
import sys
from tempfile import TemporaryDirectory

from inputs220 import HERE, ROOT, digest, panel, require, save
from document_score220 import run_all, check_output, decoder
from hybrid215 import catalog
from process220 import execute
from build214 import RELEASES, canonical, trusted, verified

HEADER = ("mode", "snapshot_id", "filter_sha256")


def check_query(row, text, view):
    require(row["text"] == text and row["level"] == "L2" and row["profile"] == "D"
            and row["source"] == "all" and row["limit"] == 10, "query changed")
    total = row["total"]
    require(type(total) is int and 0 <= total <= len(view["nodes"]), "wrong total")
    status = "zero_hit" if total == 0 else "hit" if total == 1 else "multiple"
    matches = row["matches"]
    require(row["status"] == status and len(matches) == min(total, 10), "incomplete hits")
    seen = set()
    for hit in matches:
        node = hit["node"]
        ref = node["ref"]
        require(ref in view["nodes"] and ref not in seen and node["level"] == "L2" and
                all(node[k] == v for k, v in view["nodes"][ref].items()), "invalid match")
        proof = hit.get("comparison")
        require(isinstance(proof, dict) and proof.get("relation") and proof.get("strength")
                and proof.get("basis") and proof.get("reason"), "missing comparison")
        seen.add(ref)
    top = matches[0]["comparison"] if matches else {}
    require(row.get("comparison") == top.get("relation", "insufficient") and
            row.get("unresolved") in ("unknown", "review"), "missing decision")
    if not total:
        require(row["unresolved"] == "unknown", "unconfirmed empty query")


def paths(folder):
    folder.mkdir(parents=True, exist_ok=False)
    for n in count():
        yield folder / f"{n:05}.exit"


def envelope(reply, request, header, version, expected):
    require(reply["schema"] == "local-capability.result.v2", "wrong response schema")
    if expected in (3, 6):
        require(set(reply) == {"schema", "status"}, "unexpected data on rejection")
        return
    require(all(reply[k] == v for k, v in header.items()) and
            reply["catalog_version"] == version, "wrong response scope")
    if "items" not in request:
        require(reply["id"] == request["id"], "wrong item")


def wire(home, pin, changes, expected, journal, view):
    header = {key: pin[key] for key in HEADER}
    request = dict(header, schema="local-capability.request.v2")
    request.update(changes)
    command = [sys.executable, "-I", "-B", "reader25.py", "--mode", pin["mode"],
               "--view-sha256", pin["view_sha256"]]
    raw = canonical(request)
    data, stamp = execute(command, home, next(journal), 180, raw, expected)
    reply = json.loads(data)
    envelope(reply, request, header, view["catalog_version"], expected)
    return reply, dict(stamp, status=reply["status"])


def batches(home, pin, items, view, journal):
    receipts = []
    for offset in range(0, len(items), 32):
        batch = items[offset:offset+32]
        reply, stamp = wire(home, pin, {"items": batch}, 0, journal, view)
        require(reply["status"] == "batch" and reply["catalog_version"] == view["catalog_version"],
                "not a batch")
        for q, row in zip(batch, reply["items"], strict=True):
            require(q["id"] == row["id"], "reordered reply")
            if q["command"] == "open":
                node, ref = row["node"], q["ref"]
                fixed = view["nodes"][ref]
                require(row["status"] == "ok" and node["ref"] == ref and
                        all(node[k] == value for k, value in fixed.items()), "cannot reopen")
                require([r["key"] for r in row["originals"]] == fixed["parents"] and
                        all(digest(r["text"].encode()) == view["documents"][r["key"]]["sha256"]
                            for r in row["originals"]), "wrong original")
            else:
                check_query(row, q["text"], view)
        stamp.update(count=len(batch), items=[r["status"] for r in reply["items"]])
        receipts.append(stamp)
    return receipts


def boundaries(home, pin, journal, view):
    results = []
    for prefix in ("Player jumps ", "\u73a9\u5bb6\u8df3\u8dc3 "):
        good = prefix.ljust(1024, "1")
        item = dict(command="query", id="limit", text=good, level="L2", profile="D")
        reply, stamp = wire(home, pin, item, 0, journal, view)
        check_query(reply, good, view)
        results.append(stamp)
        for delta, status, rc in (({"text": good+"1"}, "invalid_request", 2),
                                  ({"snapshot_id": "stale"}, "snapshot_missing", 3),
                                  ({"filter_sha256": "wrong"}, "isolation_failed", 6)):
            reply, stamp = wire(home, pin, dict(item, **delta), rc, journal, view)
            require(reply["status"] == status and "matches" not in reply, "wrong rejection")
            results.append(stamp)
    return results


def check_language(lang, refs, queries):
    require(refs and queries, "empty release exercise for " + lang)
    return dict(refs=sorted(refs), queries=len(queries))


def requests(folder, mode, model, view, journal):
    opens, queries, samples, checks = set(), [], [], {}
    for lang in ("zh", "en"):
        inputs = list(panel(lang))
        current, ids, texts = catalog(mode, lang)
        require(current == view, "catalog drift")
        refs = {view["nodes"][k]["id"]: k for k in view["definitions_zh"]}
        state = decoder(ids, texts, lang)
        if mode == "author":
            batches_in = [(folder / (arm+"-"+lang+".jsonl")).read_bytes().splitlines()
                          for arm in ("selective", "adaptive")]
        else:
            inputs = inputs[:1]
            cmd = [sys.executable, "-B", "-X", "utf8", str(HERE / "whole220.py"),
                   mode, lang, str(model.resolve()), inputs[0][1]["path"]]
            data, stamp = execute(cmd, ROOT, next(journal), 300)
            samples.append(stamp)
            batches_in = [data.splitlines()]
        local, start = set(), len(queries)
        for arm, batch in zip(("selective", "adaptive"), batches_in):
            for (_, item), line in zip(inputs, batch, strict=True):
                row = json.loads(line)
                text, _ = check_output(item, row, lang, arm, view, refs, state)
                local.update(row["refs"][:10])
                if arm == "selective" and row["passages"]:
                    p = row["passages"][0]
                    queries.append(dict(id=str(len(queries)), command="query", level="L2", profile="D",
                                        text=text[p["start"]:p["end"]]))
        checks[lang] = check_language(lang, local, queries[start:])
        opens.update(local)
    return sorted(opens), queries, samples, checks


def check(folder, mode, model, journal):
    pin = trusted(mode)
    files, view = verified(RELEASES / "v2.14" / mode, pin)
    with TemporaryDirectory() as tmp:
        home = Path(tmp)
        for name, raw in files.items():
            dest = home / name
            require(dest.resolve().is_relative_to(home.resolve()), "unsafe release path")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(raw)
        refs, queries, examples, langs = requests(folder, mode, model, view, journal)
        require(refs and queries, "missing exercise")
        items = [dict(id=str(n), command="open", ref=r) for n, r in enumerate(refs)]
        return dict(pin=pin, languages=langs, examples=examples, refs=refs, queries=len(queries),
                    boundaries=boundaries(home, pin, journal, view),
                    query_receipts=batches(home, pin, queries, view, journal),
                    reopens=batches(home, pin, items, view, journal))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    run_all(args.folder, args.model, False)
    results = {}
    require(not args.output.exists(), "output exists")
    journal = paths(args.output.with_suffix(".receipts"))
    for mode in ("evaluation", "author"):
        data = check(args.folder, mode, args.model, journal)
        print(mode, data["queries"], len(data["refs"]), flush=True)
        results[mode] = data
    run_all(args.folder, args.model, False)
    save(args.output, results)
