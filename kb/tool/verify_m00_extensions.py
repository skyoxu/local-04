"""Offline M00 extension verification. Never execute supplied code (ADR-0047)."""
import argparse
from pathlib import Path

from local_kb.admin_boundary import check_source_text
from local_kb.contracts import digest, parse, require
from local_kb.paths import checked, reject_link

PIN = "ffb94e686c42717df6922362885d15e9883df712a7ffd30d55c56ad0daef7cdb"
DEFAULT = Path(__file__).resolve().parents[2] / "docs/templates/m00/engineering-extensions-2"


def verify(root, language=None):
    root = Path(root).absolute()
    reject_link(root)
    raw = checked(root, "manifest.json").read_bytes()
    require(digest(raw) == PIN, "unexpected M00 extension version or manifest digest")
    manifest = parse(raw)
    records = {f["path"]: f for f in manifest["files"]}
    require(len(records) == len(manifest["files"]), "duplicate extension path")
    selected = set()
    for name, template in manifest["templates"].items():
        if language and name != language:
            continue
        checks = template["checks"]
        expected = {template["usage"], *checks["source_to_copy"], *checks["swap"]["source_to_copy"]}
        paths = template["file_paths"]
        require(len(paths) == len(expected) and set(paths) == expected,
                "incomplete per-language files")
        selected.update(expected)
    require(selected and selected <= records.keys(), "missing selected language or file record")
    if language is None:
        require(selected == records.keys(), "unclaimed extension files")
    for path in sorted(selected):
        data = checked(root, path).read_bytes()
        row = records[path]
        require(len(data) == row["bytes"] and digest(data) == row["sha256"],
                f"extension digest mismatch: {path}")
        if path.endswith(".gd"):
            check_source_text(path, data.decode("utf-8"))
    return sorted(selected)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, default=DEFAULT)
    parser.add_argument("--language", choices=("GDScript", "C#"))
    args = parser.parse_args()
    try:
        files = verify(args.root, args.language)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Verification failed: {error}\n")
    print(f"M00 v2: verified {len(files)} files ({args.language or 'all languages'})")


if __name__ == "__main__":
    main()
