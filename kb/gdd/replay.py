"""Local-only replay and evidence generator for T01-T07. ADR-0039."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

from projection import HERE, export, fingerprint, require
from read_view import canonical, digest, parse

FROZEN = HERE / "frozen"


def save(path, obj):
    path.write_bytes(canonical(obj) + b"\n")


def invoke(directory, info, request, expected):
    result = subprocess.run([sys.executable, "-I", "-B", "read_view.py", "--mode", info["mode"],
                             "--view-sha256", info["view_sha256"]], cwd=directory,
                            input=canonical(request), capture_output=True, timeout=45)
    require(result.returncode == expected and not result.stderr)
    return parse(result.stdout)


def header(info, snapshot):
    return dict(schema="local-gdd.request.v1", mode=info["mode"], snapshot_id=snapshot,
                filter_sha256=info["filter_sha256"])


def verify(directory, info, out, lock):
    view = parse((directory / "view.json").read_bytes())
    require(fingerprint(view) == info["view_sha256"])
    files = {r["sha256"] for r in view["rows"]}
    require(files == {p.name for p in (directory / "objects").iterdir()})
    for sha in files:
        require(digest((directory / "objects" / sha).read_bytes()) == sha)
    report = dict(objects=len(files), by_source=dict(Counter(r["source"] for r in view["rows"])))
    head = header(info, lock["snapshot_id"])
    for code in sorted(report["by_source"]):
        row = next(r for r in view["rows"] if r["source"] == code and r["kind"] == "material")
        req = dict(head, id="read-" + code, command="open", key=row["key"])
        obj = invoke(directory, info, req, 0)
        require(digest(obj["body"].encode()) == row["sha256"])
        report[code] = dict(key=row["key"], sha256=row["sha256"])
    if info["mode"] == "scoring":
        return report
    batch = parse((FROZEN / "batch.json").read_bytes())
    req = dict(head, id="mixed", command="batch", items=batch)
    results = invoke(directory, info, req, 0)
    save(out / (info["mode"] + "-request.json"), req)
    save(out / (info["mode"] + "-result.json"), results)
    statuses = [v["status"] for v in results["items"]]
    blocked = info["mode"] == "evaluation"
    require(statuses == (["zero_hit", "multiple", "zero_hit", "invalid_request", "id_missing", "ok"]
                         if blocked else ["hit", "multiple", "zero_hit", "invalid_request", "ok", "ok"]))
    report["batch"] = statuses
    pack = dict(head, **batch[1])
    pack["limit"] = 10
    result = invoke(directory, info, pack, 0)
    require([v["comparison"] for v in result["candidates"]] == ["equivalent", "different_effect"])
    if blocked:
        require(b"bin_bit" not in canonical(view) and b"input.sort_side" not in canonical(view))
        for sha in files:
            data = (directory / "objects" / sha).read_bytes().lower()
            require(b"bin_bit" not in data and b"input.sort_side" not in data)
    for item, expected in zip(batch, results["items"]):
        code = {"invalid_request": 2, "id_missing": 4}.get(expected["status"], 0)
        obj = invoke(directory, info, dict(head, **item), code)
        require({key: obj[key] for key in expected} == expected)
    return report


def replay(vault, out):
    out.mkdir(parents=True, exist_ok=False)
    pins = parse((FROZEN / "retrieval.json").read_bytes())
    lock = parse((FROZEN / "lock.json").read_bytes())
    require(fingerprint(lock) == pins["lock_sha256"])
    records = (FROZEN / "records.jsonl").read_bytes()
    require(digest(records) == pins["records_sha256"])
    rows = parse((vault / "inventory.json").read_bytes())
    require(records == b"".join(canonical({k: v for k, v in row.items()
                                          if k not in ("title", "aliases", "summary", "display")}) + b"\n"
                                 for row in rows))
    summary = {}
    for mode in ("author", "evaluation", "scoring"):
        extra = (FROZEN / "exclude-bin-bit.json", pins["policy_sha256"]) if mode == "evaluation" else ()
        directory = out / mode
        info = export(vault, mode, directory, pins["lock_sha256"], *extra)
        save(out / (mode + "-admin.json"), info)
        info.pop("excluded")
        report = verify(directory, info, out, lock)
        summary[mode] = dict(info, replay=report)
        print(mode, info["view_sha256"], info["rows"], flush=True)
    info = summary["author"]
    reopen = dict(header(info, lock["snapshot_id"]), id="back", command="open", key="input.sort_side@0.1.0")
    require(invoke(out / "author", info, reopen, 0)["status"] == "ok")
    save(out / "report.json", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    replay(args.vault, args.out)
