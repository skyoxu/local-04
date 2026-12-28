"""Rebuild the v2.7 candidate from pinned offline v2.6 archives. ADR-0044/0045."""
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

CONTEXT = (HERE / "context27.py").read_bytes().replace(b"\r\n", b"\n")
OUT = KB.parent / "artifacts" / "kb" / ("capability-v2.7-" + digest(CONTEXT)[:12])


def parent(mode):
    folder = RELEASES / "v2.6" / mode
    anchor, = [p for p in load(HERE.parent / "v26/receipts.json") if p["mode"] == mode]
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
    files["ranking.py"] += b"\n\n" + CONTEXT + b"\nIndex = extend(Index)\n"
    view = parse(files["view.json"])
    validate(view)
    for field in ("retrieval", "mode", "filter_sha256", "snapshot_id", "catalog_version"):
        check(old[field] == view[field])
    view["retrieval"]["ranking.py"] = digest(files["ranking.py"])
    view["baseline"] = view.pop("snapshot_id")
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    files["view.json"] = canonical(view)
    index = parse(files["counterexamples.json"])
    check(index["snapshot_id"] == old["snapshot_id"])
    index["snapshot_id"] = view["snapshot_id"]
    files["counterexamples.json"] = canonical(index)
    pin = dict(old, baseline=old["snapshot_id"], parent_zip_sha256=old["zip_sha256"],
               snapshot_id=view["snapshot_id"], retrieval=view["retrieval"],
               view_sha256=digest(files["view.json"]), counterexamples_sha256=digest(files["counterexamples.json"]))
    return files, pin


def build(mode):
    files, pin = compile_reader(mode)
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as work:
        folder = Path(work) / mode
        folder.mkdir()
        archive(folder, files)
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
