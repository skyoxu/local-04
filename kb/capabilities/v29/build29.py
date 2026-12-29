"""Rebuild the v2.9 context candidate from pinned offline v2.8 archives. ADR-0044/0045."""
from io import BytesIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
KB = HERE.parents[1]
RELEASES = KB / "releases"
sys.path.insert(0, str(HERE.parent / "v25"))
from build25 import archive, check, digest, parse, canonical, fingerprint, validate
from build25 import load, store


def content(filename):
    return (HERE / filename).read_bytes().replace(b"\r\n", b"\n")


INPUTS = ("build29.py", "phrases29.py", "common.psv", "author.psv")


def output_directory():
    build_id = fingerprint({n: digest(content(n)) for n in INPUTS})[:12]
    return KB.parent / "artifacts" / "kb" / ("capability-v2.9-" + build_id)


def parent(mode):
    folder = RELEASES / "v2.8" / mode
    anchor, = [p for p in load(HERE.parent / "v28/receipts.json") if p["mode"] == mode]
    raw = (folder / "receipt.json").read_bytes()
    pin = parse(raw)
    check(dict(pin, receipt_sha256=digest(raw)) == anchor)
    raw = (folder / "bundle.zip").read_bytes()
    check(digest(raw) == pin["zip_sha256"])
    with ZipFile(BytesIO(raw)) as z:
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
    table = content("common.psv")
    if mode == "author":
        table += content("author.psv")
    code = f"\nIndex = phrase_index(Index, {table.decode('utf8')!r})\n".encode()
    # Share the pinned reader's veto rules. A rejected assertion must not
    # be revived simply by applying the short-query fallback.
    marker = b"    class CompositeIndex(parent):\n"
    check(files["ranking.py"].count(marker) == 1)
    exposed = marker + b"        phrase_exclusions = (change, denied, revoked)\n"
    files["ranking.py"] = files["ranking.py"].replace(marker, exposed)
    match = b"                    matches = [role.search(sentence) for role in roles]\n"
    narrow = (b'                    if tag == "strategy.grid":\n'
              b"                        matches = _grid_roles(sentence, roles, matches)\n")
    check(files["ranking.py"].count(match) == 1)
    files["ranking.py"] = files["ranking.py"].replace(match, match + narrow)
    frame = b"if not part or change.search(part) or revoked.search(part):"
    check(files["ranking.py"].count(frame) == 1)
    files["ranking.py"] = files["ranking.py"].replace(frame, frame[:-1] + b" or _invalid_part(part, change, revoked):")
    deny = b"or denied.search(frame[:hi]):"
    check(files["ranking.py"].count(deny) == 1)
    files["ranking.py"] = files["ranking.py"].replace(deny, deny[:-1] + b" or denied.search(_veto_text(frame[:hi])):")
    files["ranking.py"] += b"\n\n" + content("phrases29.py") + code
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


def trusted(mode):
    anchors = load(HERE / "receipts.json")
    check(sorted(p["mode"] for p in anchors) == ["author", "evaluation"])
    pin, = [p for p in anchors if p["mode"] == mode]
    registered = load(RELEASES / "manifest.json")["v2.9/" + mode]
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


def publish(folder, output):
    # Expose one complete tree. An identical concurrent winner is acceptable.
    try:
        folder.rename(output)
        return
    except OSError:
        if not output.is_dir():
            raise
    for p in folder.rglob("*"):
        if p.is_file():
            check(p.read_bytes() == (output / p.relative_to(folder)).read_bytes())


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
