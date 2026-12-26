"""Export declared runtime data and trusted reader sources only, ADR-0034."""
from pathlib import Path
from tempfile import TemporaryDirectory

from .admin_snapshot import snapshot_lock, validate_delivery
from .catalog import load_catalog
from .contracts import ROOT, digest, require
from .paths import checked, directory, reject_link

SCRIPTS = ("local-kb.cmd", "local_kb.py", "open_recipe.py", "lookup_debug.py")
MODULES = ("__init__", "catalog", "compatibility", "contracts", "matching", "paths",
           "query", "reader", "reopen", "request", "result")


def runtime_files():
    yield ".gdignore"
    if (ROOT / "README.md").is_file():
        yield "README.md"
    for name in SCRIPTS:
        yield "tool/" + name
    for name in MODULES:
        yield "tool/local_kb/" + name + ".py"
    for name in ("catalog", "entry", "pointer", "request", "result", "module-contract"):
        yield f"contracts/local-kb-{name}.v1.schema.json"


def copy_one(source, output, name, sha=None):
    data = checked(source, name).read_bytes()
    require(sha is None or digest(data) == sha, f"changed during export: {name}")
    path = output / name
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("xb") as handle:
        handle.write(data)


def copy_catalog(root, output):
    _, index = validate_delivery(root)
    current = load_catalog(root)
    require(current["snapshot_id"] in index, "no registered current snapshot")
    for name in runtime_files():
        copy_one(ROOT, output, name)
    for name in ("snapshots/current.json", "snapshots/index.json"):
        copy_one(root, output, name)
    selected = {}
    for pin in index:
        copy_one(root, output, f"snapshots/{pin}/catalog.json")
        for row in load_catalog(output, pin)["entries"]:
            if row["archive_state"] == "present":
                selected[directory(row) + "/entry.json"] = row["entry_sha256"]
                selected.update(row["files"])
            for file in row["verifications"]:
                selected[file["path"]] = file["sha256"]
    for name, sha in selected.items():
        copy_one(root, output, name, sha)
    require(load_catalog(output) == current, "changed current snapshot")
    return current["snapshot_id"]


def export_readonly(root, destination):
    target = Path(destination).absolute()
    require(not target.exists() and not target.is_symlink(), "output already exists")
    require(not any(target.resolve().is_relative_to(base.resolve()) for base in (root, ROOT)),
            "output must be outside the source")
    target.parent.mkdir(parents=True, exist_ok=True)
    reject_link(target.parent)
    with snapshot_lock(root), TemporaryDirectory(dir=target.parent) as temporary:
        output = Path(temporary) / "kb"
        output.mkdir()
        pin = copy_catalog(root, output)
        require(not target.exists(), "output already exists")
        output.rename(target)
    return dict(status="ok", snapshot_id=pin)
