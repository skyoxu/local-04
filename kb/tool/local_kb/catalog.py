"""Resolve one snapshot without consulting mutable state for pinned requests, ADR-0033."""
from .contracts import canonical, digest, parse, require, validate
from .paths import check_detail_paths, checked, directory, safe_relative


def snapshot_id(catalog):
    payload = {k: v for k, v in catalog.items() if k != "snapshot_id"}
    return "kbs-" + digest(canonical(payload, compact=True))[:16]


def verify_catalog(catalog, pin):
    validate(catalog, "catalog")
    require(snapshot_id(catalog) == catalog["snapshot_id"] == pin, "snapshot ID mismatch")
    kinds = {}
    refs = set()
    for row in catalog["entries"]:
        key = row["id"]
        require(kinds.setdefault(key, row["kind"]) == row["kind"], "kind conflict")
        require(row["ref"] == key + "@" + row["version"] and row["ref"] not in refs,
                "duplicate or mismatched ref")
        refs.add(row["ref"])
        require(set(row["visibility"]) <= set(catalog["visibility_scopes"]), "unknown scope")
        check_detail_paths(row.get("details", {}))
        for path in row["files"]:
            safe_relative(path)
            require(path.startswith(directory(row) + "/"), "foreign file")
        for file in row["verifications"]:
            safe_relative(file["path"])
    for path in catalog["decisions"]:
        safe_relative(path)


def load_catalog(root, pin=None):
    pointer = None
    if pin is None:
        pointer = parse(checked(root, "snapshots/current.json").read_bytes())
        validate(pointer, "pointer")
        pin = pointer["snapshot_id"]
    raw = checked(root, f"snapshots/{pin}/catalog.json").read_bytes()
    catalog = parse(raw)
    require(canonical(catalog) == raw, "noncanonical catalog")
    verify_catalog(catalog, pin)
    if pointer:
        require(pointer["catalog_sha256"] == digest(raw) and
                pointer["catalog_version"] == catalog["catalog_version"], "pointer mismatch")
    return catalog
