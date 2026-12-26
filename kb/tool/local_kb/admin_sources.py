"""Inspect authoring trees and project trusted source data into catalog rows, ADR-0033/34."""
from importlib import import_module
from pathlib import Path

from .contracts import canonical, digest, parse, require, validate
from .paths import check_detail_paths, checked, directory, files_for, reject_link, safe_relative

PACKAGE = Path(__file__).resolve().parent
IGNORED = {".godot", "__pycache__", "artifacts"}
DATA_DIRS = {"entries", "decisions", "snapshots", "verifications"}
RESERVED = DATA_DIRS | {"contracts", "fixtures", "tool", "visibility_scopes.json"}
BINARY = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".ogg", ".wav",
          ".mp3", ".zip", ".pck", ".ttf", ".otf", ".woff", ".woff2", ".glb"}


def fixture_root(path):
    return path.is_dir() and any((path / d).exists() for d in DATA_DIRS)


def check_text(text, name):
    require(not text.startswith("\ufeff") and
            not any(mark in text for mark in ("\ufffd", "\x00", "\u00ef\u00bb\u00bf",
                                              "\u00e2\u20ac", "\u951f\u65a4\u62f7")),
            f"{name}: BOM or damaged text")


def inventory(root):
    reject_link(root)
    pending = [root]
    files = set()
    while pending:
        parent = pending.pop()
        seen = set()
        for path in parent.iterdir():
            name = path.relative_to(root).as_posix()
            require(path.name.casefold() not in seen, f"case conflict: {name}")
            seen.add(path.name.casefold())
            reject_link(path)
            if parent == root and path.name.casefold() in RESERVED:
                require(path.name in RESERVED, f"noncanonical root name: {name}")
            if parent == root / "fixtures" and fixture_root(path):
                # validate_root inspects each complete fixture against its own path budget.
                continue
            if path.is_dir():
                if name.startswith("tool/") and path.name == "__pycache__":
                    continue
                if name.startswith("entries/") and name.count("/") >= 4 and path.name in IGNORED:
                    continue
            safe_relative(name)
            if path.is_dir():
                pending.append(path)
                continue
            require(path.is_file(), f"unexpected file type: {name}")
            files.add(name)
            if path.suffix.casefold() not in BINARY:
                try:
                    text = path.read_text(encoding="utf-8")
                except UnicodeError as exc:
                    raise ValueError(f"{name}: expected UTF-8") from exc
                check_text(text, name)
    return files


def validate_plugins(root, entry):
    # This directory belongs to the tool, never to the selected data root.
    kind = entry["kind"]
    if (PACKAGE / "kinds" / (kind + ".py")).is_file():
        plugin = import_module(f".kinds.{kind}", __package__)
        plugin.validate(entry)
        if hasattr(plugin, "validate_archive"):
            plugin.validate_archive(root, entry)
    for rule in sorted((PACKAGE / "rules").glob("*.py")):
        if not rule.name.startswith("_"):
            import_module(f".rules.{rule.stem}", __package__).validate(entry)


def source_row(root, path, fixture, scopes):
    data = checked(root, path).read_bytes()
    entry = parse(data)
    validate(entry, "entry")
    require(path == directory(entry) + "/entry.json", "identity mismatch")
    require(entry.get("fixture", False) == fixture, "fixture isolation violation")
    visibility = entry.get("visibility", ["public"])
    require(set(visibility) <= set(scopes), "unknown visibility")
    check_detail_paths(entry["details"])
    require("archive_restoration" not in entry["details"], "reserved restoration evidence")
    files = files_for(entry)
    if entry["archive_state"] == "missing":
        require(not files, "missing archive cannot declare files")
    for name, expected in files.items():
        try:
            actual = digest(checked(root, name).read_bytes())
        except FileNotFoundError:
            raise ValueError(f"{name}: missing file, restore or register a new version") from None
        require(actual == expected, f"{name}: digest mismatch, register a new version")
    validate_plugins(root, entry)
    metadata = {k: v for k, v in entry.items() if k not in ("archive_state", "files")}
    row = {k: entry[k] for k in ("kind", "id", "version", "maturity", "title", "summary",
                                "aliases", "archive_state", "facets", "dependencies",
                                "details", "provenance", "license")}
    return dict(row, ref=entry["id"] + "@" + entry["version"], lifecycle="candidate",
                fixture=fixture, visibility=visibility, files=files, entry_sha256=digest(data),
                metadata_sha256=digest(canonical(metadata, compact=True)),
                visual_verification_required=entry.get("visual_verification_required", False),
                verification_summary=[], verifications=[])


def read_entries(root, files, scopes):
    fixture = root.resolve().parent.name.casefold() == "fixtures"
    remaining = {p for p in files if p.startswith("entries/") and p != "entries/.keep"}
    rows = {}
    kinds = {}
    for path in sorted(remaining):
        if path.count("/") != 4 or not path.endswith("/entry.json"):
            continue
        try:
            row = source_row(root, path, fixture, scopes)
            if row["kind"] == "module":
                from .module_contract import project
                row = project(root, row)
            elif row["kind"] == "type-guide":
                from .guide_projection import project as guide_projection
                row = guide_projection(row)
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc
        require(kinds.setdefault(row["id"], row["kind"]) == row["kind"], f"{path}: kind conflict")
        rows[row["ref"]] = row
        remaining.remove(path)
        remaining.difference_update(row["files"])
    require(not remaining, f"undeclared file or invalid layout: {sorted(remaining)}")
    return rows


def check_dependencies(rows):
    active = set()
    done = set()
    for ref in rows:
        stack = [(ref, False)]
        while stack:
            current, leaving = stack.pop()
            if leaving:
                active.remove(current)
                done.add(current)
            elif current not in done:
                require(current in rows, f"missing dependency: {current}")
                require(current not in active, f"dependency cycle: {current}")
                active.add(current)
                stack.append((current, True))
                stack.extend((dep, False) for dep in rows[current]["dependencies"])
