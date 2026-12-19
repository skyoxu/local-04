"""Offline source inventory, deterministic replay and single-view export, ADR-0039."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from collect_sources import Inventory, PIN
from projection import HERE, export, fingerprint, require, validate_graph
from read_view import canonical, parse

ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tool"))
from local_kb.catalog import load_catalog


def account(rows):
    counts = {}
    seen = {}
    for row in rows:
        if row["kind"] == "capability" or row["locator"] == "@context":
            continue
        source = row["source"]
        tally = counts.setdefault(source, dict(total=0, searchable=0, locator=0, duplicate=0, unfinished=0))
        identity = (source, row["sha256"])
        if row["status"] == "searchable" and identity in seen:
            row.update(status="duplicate", duplicate_of=seen[identity])
        seen.setdefault(identity, row["key"])
        tally[row["status"]] += 1
        tally["total"] += 1
    for c in counts.values():
        require(c["total"] == sum(c[s] for s in ("searchable", "locator", "duplicate", "unfinished")))
    return counts


def build(raw, target, frozen=None):
    catalog = load_catalog(ROOT, PIN)
    require(not target.exists())
    target.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        folder = Path(temp) / "vault"
        inv = Inventory(folder, raw)
        for source in ("gdi", "ogm", "glb"):
            inv.github(source)
        inv.genres()
        inv.a2z()
        inv.capabilities(ROOT, catalog)
        rows = sorted(inv.rows, key=lambda row: row["key"])
        require(sum(r["kind"] == "capability" for r in rows) == 6)
        validate_graph(rows, inv.sources)
        counts = account(rows)
        regression = sorted({r["group"] for r in rows if r["source"] == "a2z"})
        require(len(regression) == 100 and counts["a2z"]["total"] == 700)
        require(sum(r["locator"].endswith("/task.yaml") for r in rows) == 72)
        splits = dict(train=[], dev=[], regression=regression, blind=[])
        lock = dict(schema="local-gdd.inventory.v1", snapshot_id=PIN, catalog_version=catalog["catalog_version"],
                    sources=inv.sources, sources_sha256=fingerprint(inv.sources), counts=counts,
                    inventory_sha256=fingerprint(rows), splits=splits, splits_sha256=fingerprint(splits),
                    incomplete=any(c["unfinished"] for c in counts.values()), history_reviewed=False)
        if frozen:
            require(parse(frozen.read_bytes()) == lock)
        (folder / "inventory.json").write_bytes(canonical(rows))
        (folder / "lock.json").write_bytes(canonical(lock))
        folder.rename(target)
    return lock


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", type=Path, required=True)
    commands = parser.add_subparsers(required=True, dest="command")
    init = commands.add_parser("build")
    init.add_argument("--raw", type=Path, required=True)
    init.add_argument("--lock", type=Path, default=HERE / "frozen" / "lock.json")
    pack = commands.add_parser("export")
    pack.add_argument("--mode", choices=["author", "evaluation", "scoring"], required=True)
    pack.add_argument("--out", type=Path, required=True)
    pack.add_argument("--lock-sha256", required=True)
    pack.add_argument("--policy", type=Path)
    pack.add_argument("--policy-sha256")
    args = parser.parse_args()
    if args.command == "build":
        lock = build(args.raw, args.vault, args.lock)
        return dict(lock_sha256=fingerprint(lock), counts=lock["counts"])
    return export(args.vault, args.mode, args.out, args.lock_sha256, args.policy, args.policy_sha256)


if __name__ == "__main__":
    try:
        result = run()
    except (ValueError, KeyError, TypeError, OSError, RecursionError):
        print("Cannot verify source lock, export boundary or isolation.", file=sys.stderr)
        sys.exit(6)
    sys.stdout.buffer.write(canonical(result) + b"\n")
