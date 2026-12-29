"""Build the offline v2.10 reader and authored contrasts. ADR-0044/0045."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v29"))
from build29 import RELEASES, archive, canonical, check, digest, fingerprint, load, parse, publish, store, validate
from build29 import trusted as parent_pin


def content(name):
    return (HERE / name).read_bytes().replace(b"\r\n", b"\n")


INPUTS = ("build210.py", "events210.py", "author.psv")


def output_directory():
    build_id = fingerprint({n: digest(content(n)) for n in INPUTS})[:12]
    return RELEASES.parents[1] / "artifacts" / "kb" / ("capability-v2.10-" + build_id)


def verified(folder, pin):
    """Decode exactly the bytes checked against the trusted receipt."""
    receipt = (folder / "receipt.json").read_bytes()
    check(dict(parse(receipt), receipt_sha256=digest(receipt)) == pin)
    raw = (folder / "bundle.zip").read_bytes()
    check(digest(raw) == pin["zip_sha256"])
    with ZipFile(BytesIO(raw)) as archive:
        files = {n: archive.read(n) for n in archive.namelist()}
        check(len(files) == len(archive.namelist()))
    for name, sha in pin["retrieval"].items():
        check(digest(files[name]) == sha)
    check(digest(files["view.json"]) == pin["view_sha256"])
    check(digest(files["counterexamples.json"]) == pin["counterexamples_sha256"])
    view = parse(files["view.json"])
    validate(view)
    for field in ("mode", "snapshot_id", "retrieval", "catalog_version", "filter_sha256"):
        check(pin[field] == view[field])
    return files, view


def parent(mode):
    anchor = parent_pin(mode)
    folder = RELEASES / "v2.9" / mode
    files, view = verified(folder, anchor)
    return {k: v for k, v in anchor.items() if k != "receipt_sha256"}, files, view


def contrasts(view, index):
    seen = set()
    for row in content("author.psv").decode().splitlines():
        slug, kind, zh, en, shared, same, clue, diff = row.split("|")
        ref = "definition.c:" + slug + "@0.1.0"
        entry = index["counterexamples"][ref]
        node = view["nodes"][ref]
        check(view["mode"] == "author" and node["sha256"] == entry["definition_sha256"])
        check(node["parents"] == entry["parents"] and all(p.startswith("a2z:") for p in node["parents"]))
        check(all(field.strip() for field in row.split("|")) and (slug, kind) not in seen)
        seen.add((slug, kind))
        entry["examples"].append(dict(kind=kind, origin="constructed",
                                      description=dict(zh=zh, en=en), similarity=dict(zh=shared, en=same),
                                      distinction=dict(zh=clue, en=diff)))
    check(seen == {("history", "coexists"), ("history", "different"),
                   ("merge", "different"), ("merge", "insufficient")})


def compile_reader(mode):
    old, files, view = parent(mode)
    files["ranking.py"] += b"\n\n" + content("events210.py")
    index = parse(files["counterexamples.json"])
    check(index["snapshot_id"] == view["snapshot_id"] and index["mode"] == mode)
    if mode == "author":
        contrasts(view, index)
    # A scope-only fallback cannot override a verified repeat of the same action.
    marker = b"        if not verdict:"
    check(files["reader25.py"].count(marker) == 1)
    guard = (b'        if verdict == "insufficient" and any(\n'
             b'                m["node"]["id"] == "definition.o:cooldown_time" and\n'
             b'                m["comparison"]["basis"] == "behavior" and\n'
             b'                len(m["comparison"].get("lines", ())) == 2 for m in reply["matches"]):\n'
             b'            return reply\n')
    files["reader25.py"] = files["reader25.py"].replace(marker, guard + marker)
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
    return files, pin


def trusted(mode):
    anchors = load(HERE / "receipts.json")
    check(sorted(p["mode"] for p in anchors) == ["author", "evaluation"])
    pin, = [p for p in anchors if p["mode"] == mode]
    registered = load(RELEASES / "manifest.json")["v2.10/" + mode]
    check({k: pin[k] for k in ("receipt_sha256", "zip_sha256", "snapshot_id")} == registered)
    return pin


def build(folder, mode):
    expected = trusted(mode)
    files, pin = compile_reader(mode)
    folder.mkdir()
    archive(folder, files)
    pin["zip_sha256"] = digest((folder / "bundle.zip").read_bytes())
    store(folder / "receipt.json", pin)
    anchor = dict(pin, receipt_sha256=digest((folder / "receipt.json").read_bytes()))
    check(anchor == expected)
    print(mode, pin["snapshot_id"], pin["zip_sha256"], flush=True)
    return anchor


if __name__ == "__main__":
    OUT = output_directory()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as work:
        folder = Path(work) / "release"
        folder.mkdir()
        pins = [build(folder / mode, mode) for mode in ("evaluation", "author")]
        store(folder / "receipts.json", pins)
        publish(folder, OUT)
    print(OUT)
