"""Inspect optional mechanics without enabling H2, ADR-0048/51."""
import argparse
import sys

from local_kb.candidate_pack import GUIDE, PACKS, SK, load_candidates
from local_kb.expanded_candidates import VERSION, load_expanded, trace
from local_kb.contracts import canonical, require
from local_kb.paths import kb_root


def query(args):
    root = kb_root(args.kb_root)
    expanded = args.package_version == VERSION
    if expanded:
        header, rows, profiles, links, graph = load_expanded(root)
    else:
        header, rows, profiles, links = load_candidates(root, args.package_version)
    if args.command == "trace":
        require(expanded, "trace requires package 3.0.0")
        return dict(header, **trace(args.ref, rows, links, graph))
    if args.command == "verify":
        n = sum(a["kind"] == SK for a in rows.values())
        return dict(header, skeletons=n, presets=len(profiles) - n,
                    guides=len(rows) - len(profiles), associations=len(links))
    if args.command == "list":
        return dict(header, entries=[dict(ref=ref, title=row["title"], kind=row["kind"])
                                     for ref, row in sorted(rows.items())])
    if args.command == "guide":
        require(args.ref in rows and rows[args.ref]["kind"] == GUIDE, "unknown fixed guide")
        matches = [dict(item, title=rows[item["skeleton"]]["title"]) for item in links
                   if item["guide"] == args.ref]
        result = dict(header, ref=args.ref, role="reference-only", links=matches)
        if expanded:
            result["design"] = rows[args.ref]["details"]["design"]
        return result
    if args.command == "open":
        require(args.ref in profiles, "unknown fixed candidate")
        row = rows[args.ref]
        details = row["details"]
        if expanded:
            parent = row["dependencies"][0] if row["kind"] == "light-preset" else args.ref
            role = "preset" if row["kind"] == "light-preset" else "loop"
            header.update(role=details.get("role", role), override=details.get("override"),
                          capabilities=graph["capabilities"][parent],
                          implementation_examples=graph["adapters"].get(parent, []))
        return dict(header, scope=details["scope"], defaults=details["defaults"],
                    host_dependencies=details.get("dependencies", []),
                    coexistence=details.get("coexistence"), design_boundary=details.get("design_boundary"),
                    integration_order=details.get("integration_order", profiles[args.ref]["integration"]["order"]),
                    ref=args.ref, title=row["title"], kind=row["kind"],
                    profile=profiles[args.ref], dependencies=row["dependencies"],
                    conflicts=row["details"]["conflicts"], entry_sha256=row["entry_sha256"],
                    links=[item for item in links if item["skeleton"] == args.ref])
    found = []
    for ref, profile in sorted(profiles.items()):
        if rows[ref]["kind"] != SK:
            continue
        extra = (("input", "context", args.context), ("time", "scheduler", args.scheduler),
                 ("motion_physics", "resolution", args.resolution), ("camera", "projection", args.projection),
                 ("integration", "save_scope", args.save_scope))
        if any(val is not None and profile[a].get(field) != val for a, field, val in extra):
            continue
        if all(value is None or profile[axis][field] == value for axis, field, value in (
                ("space", "dimension", args.dimension), ("space", "topology", args.topology),
                ("space", "perspective", args.perspective), ("time", "mode", args.clock),
                ("motion_physics", "backend", args.backend), ("camera", "mode", args.camera))):
            found.append(dict(ref=ref, title=rows[ref]["title"], decision=profile["loop"]["decision"]))
    return dict(header, matches=found)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(required=True, dest="command")
    for name in ("verify", "list", "guide", "open", "filter", "trace"):
        sub = commands.add_parser(name, allow_abbrev=False)
        sub.add_argument("--kb-root")
        sub.add_argument("--package-version", choices=(*PACKS, VERSION), default=VERSION)
        if name in ("guide", "open", "trace"):
            sub.add_argument("ref")
        if name == "filter":
            for field in ("dimension", "topology", "perspective", "clock", "backend", "camera",
                          "context", "scheduler", "resolution", "projection", "save-scope"):
                sub.add_argument("--" + field)
    args = parser.parse_args()
    try:
        sys.stdout.buffer.write(canonical(query(args)))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(1, f"Candidate validation failed: {error}\n")


if __name__ == "__main__":
    main()
