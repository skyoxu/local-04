"""Replay the cached, independently anchored v2.10 holdout. ADR-0043/44."""
from collections import defaultdict
from pathlib import Path
import sys

from build211 import HERE, RELEASES, canonical, check, digest, parse, parent, trusted, verified
from check29 import query, run

ANCHOR = "2a8a7b01d487597f6b5d55d4d42d9383a815ad7fb46c2b0a0b951c922e441680"


def cases():
    path = HERE / "fixed24.json"
    data = path.read_bytes().replace(b"\r\n", b"\n")
    check(digest(data) == ANCHOR)
    protocol = parse(data)
    root = RELEASES.parents[1]
    docs = {}
    result = []
    for r in protocol["rows"]:
        path = (root / r["path"]).resolve()
        check(path.is_relative_to(root / "artifacts/kb"))
        with path.open("rb") as stream:
            raw = stream.read(r["bytes"] + 1)
        check(len(raw) == r["bytes"] and digest(raw) == r["sha256"])
        lines = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
        docs[r["i"]] = lines
        for key, role in (("line", "target"), ("control", "control"), ("term", "term")):
            text = r[key] if key == "term" else lines[r[key] - 1].strip()
            result.append((r["i"], role, text, r["target"], r["support"] == 1))
    for i, n, target in protocol["adverse"]:
        result.append((i, "adverse", docs[i][n - 1].strip(), target, True))
    check(len(result) == 76 and len(docs) == 24)
    return result


def replay(rows, files, view, pin):
    supports = defaultdict(set)
    for edge in view["edges"]:
        if edge["kind"] == "supports":
            supports[edge["from"]].add(edge["to"].split("@")[0])
    replies = run(files, pin, query([r[2] for r in rows]))
    report = {k: [] for k in ("target", "partial", "control", "term", "adverse")}
    report["evidence"] = []
    for (i, role, text, target, direct), answer in zip(rows, replies, strict=True):
        check(answer["text"] == text and answer["status"] in ("zero_hit", "hit", "multiple"))
        for rank, hit in enumerate(answer["matches"], 1):
            node, comp = hit["node"], hit["comparison"]
            if role == "term":
                if rank > 3 or comp["strength"] not in ("strong", "reviewed"):
                    continue
            elif comp["strength"] != "strong":
                continue
            if role == "control" or target == node["id"] or target in supports[node["ref"]]:
                if role == "target":
                    if comp["basis"] == "behavior":
                        check(comp["signals"] and all(s in text for s in comp["signals"]))
                        check(comp.get("lines") == [1])
                    report["evidence"].append(dict(i=i, candidate=node["ref"], rank=rank, direct=direct,
                                                   basis=comp["basis"], signals=comp["signals"]))
                report["partial" if role == "target" and not direct else role].append(i)
                break
    return report


def verify(home, mode):
    rows = cases()
    pin = trusted(mode)
    old, original, base = parent(mode)
    files, view = verified(home / mode, pin)
    prior = replay(rows, original, base, old)
    actual = replay(rows, files, view, pin)
    print(mode, prior, actual, flush=True)
    check(not actual["adverse"] and not actual["control"])
    check(actual["term"] == prior["term"] and set(prior["target"]) < set(actual["target"]))
    if mode == "author":
        check(prior["target"] == [26] and len(prior["term"]) == 24 and len(prior["adverse"]) == 4)
    return dict(previous=prior, candidate=actual, snapshot=pin["snapshot_id"])


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else RELEASES / "v2.11"
    print(canonical({k: verify(folder, k) for k in ("author", "evaluation")}).decode())
