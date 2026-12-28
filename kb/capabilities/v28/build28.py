"""Rebuild the v2.8 candidate from pinned offline v2.7 archives. ADR-0044/0045."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
KB = HERE.parents[1]
RELEASES = KB / "releases"
sys.path.insert(0, str(HERE.parent / "v25"))
from build25 import archive, publish, check, digest, parse, canonical, fingerprint, validate
from build25 import load, store

from links28 import integrate
from extract28 import expand
sys.path.insert(0, str(HERE.parent / "v26"))
from build26 import review


def content(file):
    return (HERE / file).read_bytes().replace(b"\r\n", b"\n")


INPUTS = ("build28.py", "links28.py", "extract28.py", "combo28.py", "common.psv", "author.psv",
          "common-facts.psv", "author-facts.psv", "common-rules.psv", "author-rules.psv")
OUT = KB.parent / "artifacts" / "kb" / ("capability-v2.8-" + fingerprint({n: digest(content(n)) for n in INPUTS})[:12])


def parent(mode):
    folder = RELEASES / "v2.7" / mode
    anchor, = [p for p in load(HERE.parent / "v27/receipts.json") if p["mode"] == mode]
    raw = (folder / "receipt.json").read_bytes()
    pin = parse(raw)
    check(dict(pin, receipt_sha256=digest(raw)) == anchor)
    package = folder / "bundle.zip"
    check(digest(package.read_bytes()) == pin["zip_sha256"])
    with ZipFile(package) as z:
        files = {name: z.read(name) for name in z.namelist()}
        check(len(files) == len(z.namelist()))
    for filename, sha in pin["retrieval"].items():
        check(digest(files[filename]) == sha)
    check(digest(files["view.json"]) == pin["view_sha256"])
    check(digest(files["counterexamples.json"]) == pin["counterexamples_sha256"])
    return pin, files


def compile_reader(mode):
    old, files = parent(mode)
    # Keep the existing Local 01 execution allowlist. No executable outside the pin.
    rules = content("common-rules.psv")
    if mode == "author":
        rules += content("author-rules.psv")
    dispatch = f"Index = composite_index(Index, {rules.decode('utf8')!r})\n"
    files["ranking.py"] += b"\n\n" + content("combo28.py") + dispatch.encode()
    check(files["reader25.py"].count(b"2026.12.6") == 1)
    files["reader25.py"] = files["reader25.py"].replace(b"2026.12.6", b"2026.12.7")
    # The legacy cooldown fallback must not overwrite an independent
    # behavior with an inconclusive turret comparison.
    marker = b"        if not verdict:"
    check(files["reader25.py"].count(marker) == 1)
    keep = (b'        if verdict == "insufficient" and any(\n'
            b'                m["comparison"]["basis"] == "behavior" and\n'
            b'                m["node"]["id"].startswith("definition.c:") for m in reply["matches"]):\n'
            b'            return reply\n')
    files["reader25.py"] = files["reader25.py"].replace(marker, keep + marker)
    view = parse(files["view.json"])
    validate(view)
    for field in ("retrieval", "mode", "filter_sha256", "snapshot_id", "catalog_version"):
        check(old[field] == view[field])
    view["retrieval"]["ranking.py"] = digest(files["ranking.py"])
    view["retrieval"]["reader25.py"] = digest(files["reader25.py"])
    view["catalog_version"] = "2026.12.7"
    index = parse(files["counterexamples.json"])
    check(index["snapshot_id"] == old["snapshot_id"])
    index["catalog_version"] = view["catalog_version"]
    ledger = integrate(view, files)
    ledger["changes"] = expand(view, files, index, old["stats"])
    view["baseline"] = view.pop("snapshot_id")
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    files["view.json"] = canonical(view)
    index["snapshot_id"] = view["snapshot_id"]
    files["counterexamples.json"] = canonical(index)
    pin = dict(old, baseline=old["snapshot_id"], parent_zip_sha256=old["zip_sha256"],
               snapshot_id=view["snapshot_id"], retrieval=view["retrieval"],
               view_sha256=digest(files["view.json"]), counterexamples_sha256=digest(files["counterexamples.json"]))
    pin["catalog_version"] = view["catalog_version"]
    return files, pin, ledger, review(view, index["counterexamples"])


def build(mode):
    files, pin, ledger, audit = compile_reader(mode)
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as work:
        folder = Path(work) / mode
        folder.mkdir()
        archive(folder, files)
        for name, data in (("ledger", ledger), ("review", audit)):
            path = folder / (name + ".json")
            store(path, data)
            pin[name + "_sha256"] = digest(path.read_bytes())
        pin["zip_sha256"] = digest((folder / "bundle.zip").read_bytes())
        store(folder / "receipt.json", pin)
        anchor = dict(pin, receipt_sha256=digest((folder / "receipt.json").read_bytes()))
        if (HERE / "receipts.json").exists():
            check(anchor in load(HERE / "receipts.json"))
        publish(folder, OUT / mode)
        print(mode, pin["snapshot_id"], pin["zip_sha256"], flush=True)
        return anchor


if __name__ == "__main__":
    pins = [build(mode) for mode in ("evaluation", "author")]
    receipt = OUT / "receipts.json"
    if receipt.exists():
        check(pins == load(receipt))
    else:
        store(receipt, pins)
    print(OUT)
