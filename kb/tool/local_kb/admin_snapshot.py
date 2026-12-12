"""Historical freeze and content-addressed activation, ADR-0033."""
import os
from pathlib import Path
import tempfile
import time

from .admin_records import apply_decisions, read_verifications
from .admin_sources import check_dependencies, fixture_root, inventory, read_entries
from .catalog import load_catalog, snapshot_id, verify_catalog
from .contracts import canonical, digest, parse, require, schema, validate
from .paths import checked, reject_link


def freeze(catalog, rows, decisions):
    for path, sha in catalog["decisions"].items():
        require(decisions.get(path) == sha, f"{path}: historical decision missing or changed")
    for old in catalog["entries"]:
        ref = old["ref"]
        row = rows.get(ref)
        require(row, f"{ref}: registered entry deleted")
        require(row["metadata_sha256"] == old["metadata_sha256"] and
                row["kind"] == old["kind"], f"{ref}: metadata changed, register a new version")
        if old["archive_state"] == "missing":
            require(row["archive_state"] == "missing", f"{ref}: explicit restore required")
        else:
            require(all(old[k] == row[k] for k in ("entry_sha256", "files", "archive_state")),
                    f"{ref}: immutable, register a new version")
        for item in old["verifications"]:
            require(item in row["verifications"], f"{item['path']}: frozen verification changed")


def history(root, files, rows, decisions):
    index = []
    snapshots = root / "snapshots"
    if not snapshots.exists():
        return index
    if "snapshots/index.json" in files:
        index = parse(checked(root, "snapshots/index.json").read_bytes())
        validate(index, {"type": "array", "items": schema("pointer")["properties"]["snapshot_id"]})
        require(len(set(index)) == len(index), "duplicate snapshot in index")
    names = {p.name for p in snapshots.iterdir() if p.is_dir()}
    require(set(index) == names, "snapshots/index.json does not match snapshot directories")
    for pin in index:
        freeze(load_catalog(root, pin), rows, decisions)
    if "snapshots/current.json" in files:
        current = load_catalog(root)
        require(current["snapshot_id"] in index, "current snapshot is not registered")
    return index


def inspect_root(root):
    require((root / 'entries').is_dir(), f'{root}: missing entries directory')
    files = inventory(root)
    scopes = ["public"]
    if "visibility_scopes.json" in files:
        scopes = parse(checked(root, "visibility_scopes.json").read_bytes())
        validate(scopes, schema("catalog")["properties"]["visibility_scopes"])
        require("public" in scopes, "missing public scope")
    rows = read_entries(root, files, scopes)
    check_dependencies(rows)
    decisions = apply_decisions(root, files, rows)
    read_verifications(root, files, rows)
    index = history(root, files, rows, decisions)
    catalog = dict(schema="local-kb.catalog.v1", entries=list(rows.values()),
                   decisions=decisions, visibility_scopes=scopes)
    return catalog, index


def validate_root(root):
    catalog, index = inspect_root(root)
    fixtures = root / "fixtures"
    if fixtures.is_dir():
        for child in fixtures.iterdir():
            if fixture_root(child):
                inspect_root(child)
    return catalog, index


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(canonical(value))
        for attempt in range(4):
            try:
                os.replace(temp, path)
                return
            except PermissionError:
                if attempt == 3:
                    raise
                time.sleep(0.025 * (2 ** attempt))
    finally:
        temp.unlink(missing_ok=True)


def snapshot(root, version):
    reject_link(root)
    guard = root / ".snapshot.lock"
    try:
        guard.mkdir()
    except FileExistsError as exc:
        raise ValueError("snapshot already in progress for this root") from exc
    try:
        return _snapshot(root, version)
    finally:
        guard.rmdir()


def _snapshot(root, version):
    catalog, index = validate_root(root)
    catalog["catalog_version"] = version
    pin = catalog["snapshot_id"] = snapshot_id(catalog)
    verify_catalog(catalog, pin)
    raw = canonical(catalog)
    parent = root / "snapshots"
    parent.mkdir(exist_ok=True)
    directory = parent / pin
    if directory.exists():
        require((directory / "catalog.json").read_bytes() == raw, "snapshot ID collision")
    else:
        directory.mkdir()
        try:
            with (directory / "catalog.json").open("xb") as handle:
                handle.write(raw)
            load_catalog(root, pin)
            atomic_json(parent / "index.json", [*index, pin])
        except Exception:
            # This invocation created the directory and has not registered it.
            (directory / "catalog.json").unlink(missing_ok=True)
            directory.rmdir()
            raise
    pointer = dict(schema="local-kb.pointer.v1", snapshot_id=pin, catalog_version=version,
                   catalog_sha256=digest(raw))
    validate(pointer, "pointer")
    atomic_json(parent / "current.json", pointer)
    return pointer
