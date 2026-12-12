"""Recover one missing original under the catalog writer lock, ADR-0033/36."""
from datetime import date
from io import BytesIO
from pathlib import Path
import stat
from zipfile import BadZipFile, ZipFile, is_zipfile

from .admin_decide import record_locked
from .admin_snapshot import ActivationPending, atomic_bytes, snapshot_lock, validate_root
from .contracts import canonical, digest, parse, require, validate
from .paths import checked, directory, reject_link, safe_relative


def payload(entry, data):
    kind = entry["kind"]
    if kind == "engineering-template":
        return {"original.zip": data}
    if not is_zipfile(BytesIO(data)):
        if kind == "type-guide":
            return {"body.md": data}
        if kind == "visual-ref":
            require(len(entry["details"]["media"]) == 1, "expected a media ZIP")
            return {entry["details"]["media"][0]["path"]: data}
        return {"original.zip": data}
    files = {}
    names = set()
    try:
        with ZipFile(BytesIO(data)) as archive:
            require(sum(f.file_size for f in archive.infolist()) <= 64 * 1024 * 1024,
                    "archive exceeds 64 MiB")
            for item in archive.infolist():
                name = item.filename
                safe_relative(name)
                require(name.casefold() not in names and item.orig_filename == name
                        and stat.S_IFMT(item.external_attr >> 16) in (0, stat.S_IFREG),
                        "duplicate or invalid archive member")
                files[name] = archive.read(item)
                names.add(name.casefold())
    except (BadZipFile, RuntimeError) as exc:
        raise ValueError("invalid archive") from exc
    require(files, "empty archive")
    return files


def install(folder, files, created, directories):
    for name, data in files.items():
        safe_relative(name)
        require(name.casefold() != "entry.json", "cannot replace entry manifest")
        path = folder / name
        for parent in reversed(path.parents):
            if parent.is_relative_to(folder):
                if not parent.exists():
                    parent.mkdir()
                    directories.append(parent)
                reject_link(parent)
        with path.open("xb") as handle:
            created.append(path)
            handle.write(data)


def install_locked(root, catalog, path, prior, files, raw, record, version):
    created, directories = [], []

    def undo_entry():
        if path.read_bytes() != prior:
            atomic_bytes(path, prior)
        for file in reversed(created):
            file.unlink(missing_ok=True)
        for folder in reversed(directories):
            if folder.exists():
                folder.rmdir()

    def rollback(decision):
        try:
            undo_entry()
            decision.unlink()
        except OSError as error:
            # A second lock stopped rollback. Preserve valid pending inputs together.
            missing = {name: data for name, data in files.items() if not (path.parent / name).exists()}
            install(path.parent, missing, [], [])
            if path.read_bytes() != raw:
                atomic_bytes(path, raw)
            raise ActivationPending(
                f"rollback locked, retain sources and retry snapshot "
                f"--catalog-version {version!r} after unlocking files") from error

    try:
        install(path.parent, files, created, directories)
        atomic_bytes(path, raw)
        return record_locked(root, catalog, record, version, rollback)
    except ActivationPending:
        raise
    except BaseException:
        undo_entry()
        raise


def restore_archive(root, ref, source, decider, day, reason, version):
    source = Path(source)
    reject_link(source)
    require(source.is_file(), "expected an archive file")
    data = source.read_bytes()
    require(data, "empty original")
    sha = digest(data)
    with snapshot_lock(root):
        catalog, _ = validate_root(root)
        row = next((item for item in catalog["entries"] if item["ref"] == ref), None)
        require(row and row["archive_state"] == "missing", "expected a missing registered version")
        path = checked(root, directory(row) + "/entry.json")
        prior = path.read_bytes()
        entry = parse(prior)
        expected = entry.get("expected_archive_sha256")
        require(expected is None or expected == sha, "original archive digest mismatch")
        files = payload(entry, data)
        for name in files:
            safe_relative(directory(row) + "/" + name)
        entry.update(archive_state="present", files=[
            dict(path=name, sha256=digest(content)) for name, content in sorted(files.items())])
        raw = canonical(entry)
        record = dict(schema="local-kb.restore.v1", decider=decider, date=day, reason=reason,
                      ref=ref, archive_sha256=sha, entry_sha256=digest(raw),
                      original_unverified=expected is None)
        validate(record, "restore")
        date.fromisoformat(day)
        return install_locked(root, catalog, path, prior, files, raw, record, version)
