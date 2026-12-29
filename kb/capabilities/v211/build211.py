"""Build v2.11 from the sealed same-mode v2.10 archive. ADR-0043/44/45."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v210"))
from build210 import RELEASES, archive, canonical, check, digest, fingerprint, load, parse, publish, store
from build210 import trusted as previous_pin, validate, verified


def content(name):
    return (HERE / name).read_bytes().replace(b"\r\n", b"\n")


SOURCES = ("roles211.py", "context211.py")
BUILD_ID = fingerprint({n: digest(content(n)) for n in ("build211.py", "scope211.py", *SOURCES)})[:12]
OUT = RELEASES.parents[1] / "artifacts" / "kb" / ("capability-v2.11-" + BUILD_ID)


def parent(mode):
    pin = previous_pin(mode)
    files, view = verified(RELEASES / "v2.10" / mode, pin)
    return pin, files, view


def compile_reader(mode):
    old, files, view = parent(mode)
    index = parse(files["counterexamples.json"])
    check(index["snapshot_id"] == old["snapshot_id"] and index["mode"] == mode)
    files["ranking.py"] += b"".join(b"\n\n" + content(name) for name in SOURCES)
    compile(files["ranking.py"], "ranking.py", "exec")
    marker = b"        if verdict == \"insufficient\" and any("
    check(files["reader25.py"].count(marker) == 2)
    guard = (b'        if verdict == "insufficient" and independent_actions(self, item, reply, limit):\n'
             b'            return reply\n')
    files["reader25.py"] = files["reader25.py"].replace(marker, guard + marker, 1)
    hook = b"class ScopedReader(Reader):"
    check(files["reader25.py"].count(hook) == 1)
    files["reader25.py"] = files["reader25.py"].replace(hook, content("scope211.py") + b"\n\n" + hook)
    compile(files["reader25.py"], "reader25.py", "exec")
    view["retrieval"]["reader25.py"] = digest(files["reader25.py"])
    view["retrieval"]["ranking.py"] = digest(files["ranking.py"])
    view["baseline"] = view.pop("snapshot_id")
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    files["view.json"] = canonical(view)
    index["snapshot_id"] = view["snapshot_id"]
    files["counterexamples.json"] = canonical(index)
    pin = dict(old, baseline=old["snapshot_id"], parent_zip_sha256=old["zip_sha256"],
               snapshot_id=view["snapshot_id"], retrieval=view["retrieval"],
               view_sha256=digest(files["view.json"]), counterexamples_sha256=digest(files["counterexamples.json"]))
    del pin["receipt_sha256"]
    return files, pin


def trusted(mode):
    anchors = load(HERE / "receipts.json")
    check(sorted(p["mode"] for p in anchors) == ["author", "evaluation"])
    pin, = [p for p in anchors if p["mode"] == mode]
    registered = load(RELEASES / "manifest.json")["v2.11/" + mode]
    check({k: pin[k] for k in ("receipt_sha256", "zip_sha256", "snapshot_id")} == registered)
    return pin


def build(folder, mode):
    files, pin = compile_reader(mode)
    folder.mkdir()
    archive(folder, files)
    pin["zip_sha256"] = digest((folder / "bundle.zip").read_bytes())
    store(folder / "receipt.json", pin)
    return dict(pin, receipt_sha256=digest((folder / "receipt.json").read_bytes()))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as work:
        folder = Path(work) / "release"
        folder.mkdir()
        pins = []
        for mode in ("evaluation", "author"):
            pin = build(folder / mode, mode)
            check(pin == trusted(mode))
            verified(folder / mode, pin)
            pins.append(pin)
            print(mode, pin["snapshot_id"], pin["zip_sha256"], flush=True)
        store(folder / "receipts.json", pins)
        publish(folder, OUT)
    print(OUT)
