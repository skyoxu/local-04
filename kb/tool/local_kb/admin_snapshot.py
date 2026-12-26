"""Historical freeze and content-addressed activation, ADR-0033."""
from contextlib import contextmanager
import os
from pathlib import Path
import tempfile
import time

from .admin_boundary import scan_tree
from .admin_records import apply_decisions, read_verifications
from .admin_sources import check_dependencies, check_text, fixture_root, inventory, read_entries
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
            require(row["archive_state"] == "missing" or "archive_restoration" in row["details"],
                    f"{ref}: explicit restore required")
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
    previous = 0
    for pin in index:
        catalog = load_catalog(root, pin)
        freeze(catalog, rows, decisions)
        frozen = catalog["decisions"]
        # apply_decisions returns paths in integer sequence, unlike canonical JSON key order.
        require(previous <= len(frozen) and set(frozen) == set(list(decisions)[:len(frozen)]),
                f"{pin}: out-of-order decision history")
        previous = len(frozen)
        replay = {row["ref"]: dict(row, lifecycle="candidate", details={})
                  for row in catalog["entries"]}
        apply_decisions(root, frozen, replay)
        for row in catalog["entries"]:
            restored = row.get("details", {}).get("archive_restoration")
            require(replay[row["ref"]]["details"].get("archive_restoration") == restored,
                    f"{pin}: restore not backed by a decision")
            if row["archive_state"] == "present":
                require(rows[row["ref"]]["details"].get("archive_restoration") == restored,
                        f"{pin}: cannot restore an existing archive")
            require(replay[row["ref"]]["lifecycle"] == row["lifecycle"],
                    f"{pin}: lifecycle not backed by a decision")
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
    from .module_contract import close_packages
    close_packages(rows)
    decisions = apply_decisions(root, files, rows)
    read_verifications(root, files, rows)
    index = history(root, files, rows, decisions)
    catalog = dict(schema="local-kb.catalog.v1", entries=list(rows.values()),
                   decisions=decisions, visibility_scopes=scopes)
    return catalog, index


def validate_root(root):
    scan_tree(root)
    catalog, index = inspect_root(root)
    fixtures = root / "fixtures"
    if fixtures.is_dir():
        for child in fixtures.iterdir():
            if fixture_root(child):
                inspect_root(child)
    return catalog, index


class ActivationPending(OSError):
    """Ledger already includes the snapshot. Preserve all sources for snapshot retry."""


def validate_delivery(root):
    """Check the default reader at delivery time, never during activation (ADR-0047)."""
    catalog, index = validate_root(root)
    if index:
        require((root / "snapshots/current.json").is_file(), "missing snapshots/current.json")
        current = load_catalog(root)
        require(current["snapshot_id"] in index, "unregistered current snapshot")
        require(current["decisions"] == catalog["decisions"],
                "default snapshot does not reflect publication decisions")
        active = {row["ref"]: row for row in current["entries"]}
        for row in catalog["entries"]:
            if "module_contract" in row["details"] and row["kind"] == "module":
                previous = active.get(row["ref"], {})
                require(previous.get("details") == row["details"] and previous.get("facets") == row["facets"],
                        f'{row["ref"]}: stale module projection, create a snapshot')
            if row["kind"] == "type-guide" and "design" in row["details"]:
                previous = active.get(row["ref"], {})
                require(all(previous.get(k) == row[k] for k in ("aliases", "facets", "details")),
                        f'{row["ref"]}: stale guide projection, create a snapshot')
    return catalog, index


def atomic_json(path, value):
    atomic_bytes(path, canonical(value))


def atomic_bytes(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(data)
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


@contextmanager
def snapshot_lock(root):
    reject_link(root)
    guard = root / ".snapshot.lock"
    try:
        guard.mkdir()
    except FileExistsError as exc:
        raise ValueError("snapshot already in progress for this root") from exc
    try:
        yield
    finally:
        guard.rmdir()


def snapshot(root, version):
    with snapshot_lock(root):
        return activate_locked(root, version)


def activate_locked(root, version):
    """Caller holds snapshot_lock until all authoring changes commit or roll back."""
    catalog, index = validate_root(root)
    check_text(version, "catalog version")
    catalog["catalog_version"] = version
    pin = catalog["snapshot_id"] = snapshot_id(catalog)
    verify_catalog(catalog, pin)
    raw = canonical(catalog)
    parent = root / "snapshots"
    parent.mkdir(exist_ok=True)
    directory = parent / pin
    pointer = dict(schema="local-kb.pointer.v1", snapshot_id=pin, catalog_version=version,
                   catalog_sha256=digest(raw))
    validate(pointer, "pointer")
    if directory.exists():
        require((directory / "catalog.json").read_bytes() == raw, "snapshot ID collision")
        atomic_json(parent / "current.json", pointer)
        return pointer

    ledger = parent / "index.json"
    current = parent / "current.json"
    prior = ledger.read_bytes() if ledger.exists() else None
    registered = False
    directory.mkdir()
    try:
        with (directory / "catalog.json").open("xb") as handle:
            handle.write(raw)
        load_catalog(root, pin)
        atomic_json(ledger, [*index, pin])
        registered = True
        atomic_json(current, pointer)
    except BaseException as error:
        # An interrupt can land just after replacing a file, before the call returns.
        try:
            if isinstance(error, KeyboardInterrupt) and current.exists() and (
                    current.read_bytes() == canonical(pointer)):
                return pointer
            if registered or (isinstance(error, KeyboardInterrupt) and ledger.exists()
                              and ledger.read_bytes() != prior):
                if prior is None:
                    ledger.unlink()
                else:
                    atomic_bytes(ledger, prior)
        except OSError as recovery:
            # Never remove a registered snapshot or its decisions. Readers keep their old pin.
            raise ActivationPending(
                f"{pin}: activation interrupted ({error}), retain sources and retry "
                f"snapshot --catalog-version {version!r} after unlocking files") from recovery
        (directory / "catalog.json").unlink(missing_ok=True)
        directory.rmdir()
        raise
    return pointer
