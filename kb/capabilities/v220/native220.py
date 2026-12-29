"""Exercise the installed 1.6.3 whole-document CLI. Contract only. ADR-0065."""
from collections import Counter
from pathlib import Path
import json
import sys

from inputs220 import ROOT, digest, panel, require, save, source

from process220 import execute, receipt

ENTRY = ROOT / "kb/tool/mechanic_evidence.py"
PROFILE = "207ed1f1c8b7ed920bcf1aed080aa52272d658e542e6b9c6cdf43603eb192cd4"
MANIFEST = "b8c3f9f813259bb812776d710a2f2770c8da07eb791a5bf6354b557835ab874c"


def check_native(data, size, expand, code):
    require(code == 0 and data["status"] in ("review", "partial", "unresolved"), "reader failed")
    require(data["inference_version"] == "1.6.3" and data["h2_eligible"] is False, "wrong edition")
    require(data["document"]["scanned"] == size, "truncated document")
    view = data["presentation"]
    require(view["view"] == ("expanded" if expand else "rules") and
            view["confirmation_required"] is True, "wrong review mode")


def identity():
    files = [ENTRY, Path(__file__), Path(__file__).with_name("inputs220.py"),
             Path(__file__).with_name("process220.py"),
             *ENTRY.parent.glob("mechanic_*.py"), *ENTRY.parent.glob("local_kb/*.py")]
    return {f.relative_to(ROOT).as_posix(): digest(f.read_bytes()) for f in files}


def invoke(folder, item, tag, expand):
    raw = source(item)
    args = [sys.executable, "-B", "-X", "utf8", str(ENTRY), "review", item["path"]]
    if expand:
        args.append("--expand")
    data, _ = execute(args, ROOT, folder / (tag + ".exit"), 120)
    with (folder / (tag + ".json")).open("xb") as dst:
        dst.write(data)
    require(source(item) == raw, "source changed")


def verify(folder, item, tag, expand):
    raw = source(item)
    data = (folder / (tag + ".json")).read_bytes()
    saved = json.loads((folder / (tag + ".exit")).read_bytes())
    args = [sys.executable, "-B", "-X", "utf8", str(ENTRY), "review", item["path"]]
    if expand:
        args.append("--expand")
    require(saved == receipt(args, 120, data), "changed receipt")
    reply = json.loads(data)
    check_native(reply, len(raw.decode("utf-8-sig")), expand, saved["code"])
    require(reply["inference_sha256"] == PROFILE and reply["manifest_sha256"] == MANIFEST,
            "wrong reader profile")
    return dict(status=reply["status"], digest=digest(data), input=digest(raw),
                mode=reply["presentation"]["view"], scanned=reply["document"]["scanned"])


def exercise(folder, run):
    before = identity()
    counts, rows = Counter(), {}
    if run:
        folder.mkdir(parents=True, exist_ok=False)
    for lang in ("zh", "en"):
        for group, item in panel(lang):
            for expand in (False, True):
                tag = f"{lang}-{group}-{item['i']}-{int(expand)}"
                if run:
                    invoke(folder, item, tag, expand)
                row = verify(folder, item, tag, expand)
                rows[tag] = row
                counts["/".join((lang, row["mode"], row["status"]))] += 1
            if run and len(rows) % 20 == 0:
                print(len(rows), "checked", flush=True)
    require(len(rows) == 240 and identity() == before, "changed or incomplete run")
    summary = dict(sources=before, counts=dict(counts), rows=rows)
    if run:
        save(folder / "complete.json", summary)
    require(summary == json.loads((folder / "complete.json").read_bytes()), "changed results")
    return dict(counts)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    print(exercise(args.folder, not args.check))
