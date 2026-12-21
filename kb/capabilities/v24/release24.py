"""Create immutable retrieval releases without changing v2.3 material. ADR-0044."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from reader24 import ScopedReader
from reader import canonical, check, digest, fingerprint, parse, validate

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PREV = BASE / "v23"
WORK = BASE.parents[1] / "artifacts/kb"
OLD = WORK / "capability-v2.3"
OUT = WORK / "capability-v2.4"
FILES = ("reader.py", "reader24.py", "ranking.py", "senses.py", "evidence.py")


def runtime(name):
    check(name in FILES)
    return ((PREV if name in ("reader.py", "senses.py") else HERE) / name).read_bytes()



VERSION = "2026.12.5"


def load(path):
    return parse(path.read_bytes())


def store(path, value):
    data = canonical(value) + b"\n"
    if path.exists():
        check(path.read_bytes() == data)
    else:
        path.write_bytes(data)


def pin(mode):
    previous, = [p for p in load(PREV / "receipts.json") if p["mode"] == mode]
    source = OLD / mode
    check(previous == load(source / "receipt.json"))
    check(digest((source / "bundle.zip").read_bytes()) == previous["zip_sha256"])
    lock = load(BASE.parent / "gdd/frozen/lock.json")
    policy = load(BASE.parent / "releases/v2.0/policy.json") if mode == "evaluation" else None
    check(fingerprint([mode, "full", lock["inventory_sha256"], policy]) == previous["filter_sha256"])
    if mode == "evaluation":
        check(policy["sources"] == ["a2z"] and "a2z" not in previous["sources"])
    return previous


def inputs(mode):
    previous = pin(mode)
    with ZipFile(OLD / mode / "bundle.zip") as archive:
        raw = archive.read("view.json")
        check(digest(raw) == previous["view_sha256"])
        view = parse(raw)
        validate(view)
        for field in ("mode", "filter_sha256", "sources", "snapshot_id", "catalog_version"):
            check(view[field] == previous[field])
        files = {"scopes.py": archive.read("scopes.py")}
        for source, metadata in view["sources"].items():
            name = "LICENSE-" + source
            files[name] = archive.read(name)
            check(digest(files[name]) == metadata["notice_sha256"])
        for doc in view["documents"].values():
            name = "objects/" + doc["sha256"]
            files[name] = archive.read(name)
            check(digest(files[name]) == doc["sha256"])
        allowed = set(files) | {"view.json", "reader.py", "reader23.py", "ranking.py", "senses.py"}
        check(set(archive.namelist()) == allowed and len(archive.namelist()) == len(allowed))
    return previous, view, files


def build(mode, root):
    previous, view, files = inputs(mode)
    for name in FILES:
        files[name] = runtime(name)
        if name in ("reader.py", "senses.py"):
            check(digest(files[name]) == previous["retrieval"][name])
    view["retrieval"] = {name: digest(files[name]) for name in FILES}
    view["catalog_version"] = VERSION
    view["baseline"] = view.pop("snapshot_id")
    view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
    validate(view)
    files["view.json"] = canonical(view)
    dest = root / mode
    dest.mkdir(parents=True)
    bundle = dest / "bundle.zip"
    with ZipFile(bundle, "x") as archive:
        for name in sorted(files):
            archive.writestr(ZipInfo(name), files[name], compress_type=ZIP_DEFLATED)
    fields = ("mode", "catalog_version", "baseline", "filter_sha256", "snapshot_id", "sources", "retrieval")
    info = {k: view[k] for k in fields}
    info.update(stats=previous["stats"], parent_zip_sha256=previous["zip_sha256"],
                zip_sha256=digest(bundle.read_bytes()), view_sha256=digest(files["view.json"]))
    store(dest / "receipt.json", info)
    print(mode, info["snapshot_id"], info["zip_sha256"], flush=True)
    return info


def release():
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as temp:
        root = Path(temp) / "release"
        receipts = [build(mode, root) for mode in ("author", "evaluation")]
        if (HERE / "receipts.json").exists():
            check(receipts == load(HERE / "receipts.json"))
        store(root / "receipts.json", receipts)
        if not OUT.exists():
            root.rename(OUT)
        else:
            for path in root.rglob("*"):
                if path.is_file():
                    check(path.read_bytes() == (OUT / path.relative_to(root)).read_bytes())


if __name__ == "__main__":
    release()
