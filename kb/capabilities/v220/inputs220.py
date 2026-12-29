"""Locked test inputs only. Not imported by the manuscript CLI. ADR-0040/0045."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "v219"))
import measure219 as prior
from budget219 import ARMS, require


def digest(raw):
    return sha256(raw).hexdigest()


def source(item):
    path = ROOT / item["path"]
    require(path.resolve() == path and path.is_relative_to(ROOT / "artifacts/kb"), "wrong source")
    raw = path.read_bytes()
    require(digest(raw) == item["sha256"], "source mismatch")
    return raw


def panel(lang):
    require(lang in ("zh", "en"), "invalid language")
    groups = prior.manifest()["groups"]
    for group in prior.GROUPS:
        rows = [r for r in groups[group] if r["lang"] == lang]
        require(len(rows) == 12, "wrong group size")
        for r in rows:
            for key in ("line", "control"):
                prior.line_at(r, key, group)
            yield group, r


def targets(view, ids):
    result = {doc: {doc} for doc in ids}
    valid = set(ids)
    for edge in view["edges"]:
        src, dst = [view["nodes"][edge[k]] for k in ("from", "to")]
        if edge["kind"] == "supports" and src["id"] in valid and dst["level"] == "L1":
            result.setdefault(dst["id"], set()).add(src["id"])
    return result


def rank(order, accepted):
    return next((n for n, key in enumerate(order, 1) if key in accepted), 0)


def save(path, obj):
    with path.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(obj, stream, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def code():
    files = [HERE / name for name in ("inputs220.py", "axes220.py", "pairs.json")]
    return prior.sources() | {p.name: digest(p.read_bytes()) for p in files if p.exists()}
