"""Offline catalog maintenance CLI, ADR-0033 and ADR-0034."""
import sys

sys.dont_write_bytecode = True
if sys.version_info < (3, 11):
    sys.exit("Python 3.11 or newer is required.")

import argparse

from local_kb.admin_archive import restore_archive
from local_kb.admin_decide import decide
from local_kb.admin_readonly import export_readonly
from local_kb.admin_exports import verify_exports
from local_kb.admin_feedback import verify_feedback
from local_kb.admin_modules import verify_module
from local_kb.admin_recipe import verify_recipe
from local_kb.admin_score import verify_score
from local_kb.admin_snapshot import snapshot, validate_delivery, validate_root
from local_kb.admin_stats import stats
from local_kb.admin_template import CS_REF, TEMPLATE, VERSION, build_template
from local_kb.admin_verify import verify_template
from local_kb.contracts import canonical
from local_kb.paths import kb_root


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--kb-root")
    commands = parser.add_subparsers(required=True, dest="command")
    for verb in ("validate", "decide", "restore-archive", "export-readonly", "snapshot", "stats",
                 "build-template", "verify-template", "verify-exports", "verify-score",
                 "verify-recipe", "verify-feedback", "verify-module"):
        command = commands.add_parser(verb, allow_abbrev=False)
        command.add_argument("--kb-root", default=argparse.SUPPRESS)
        if verb == "build-template":
            command.add_argument("--ref", choices=(TEMPLATE + "@" + VERSION, CS_REF),
                                 default=TEMPLATE + "@" + VERSION)
        if verb == "export-readonly":
            command.add_argument("--output", required=True)
        if verb == "restore-archive":
            command.add_argument("--archive", required=True)
        if verb == "decide":
            command.add_argument("--from-status", required=True)
            command.add_argument("--to-status", required=True)
        if verb in ("decide", "restore-archive"):
            command.add_argument("ref")
            for field in ("decider", "date", "reason"):
                command.add_argument("--" + field, required=True)
        if verb in ("snapshot", "decide", "restore-archive"):
            command.add_argument("--catalog-version", required=True)
        if verb in ("verify-template", "verify-exports", "verify-score", "verify-recipe", "verify-feedback", "verify-module"):
            command.add_argument("--godot-bin")
        if verb == "verify-module":
            command.add_argument("ref")
        if verb == "verify-feedback":
            command.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    try:
        root = kb_root(args.kb_root)
        if args.command == "export-readonly":
            result = export_readonly(root, args.output)
        elif args.command == "restore-archive":
            result = restore_archive(root, args.ref, args.archive, args.decider, args.date,
                                     args.reason, args.catalog_version)
        elif args.command == "decide":
            result = decide(root, args.ref, args.from_status, args.to_status, args.decider,
                            args.date, args.reason, args.catalog_version)
        elif args.command == "build-template":
            result = build_template(root, args.ref)
        elif args.command == "verify-template":
            result = verify_template(root, args.godot_bin)
        elif args.command == "verify-exports":
            result = verify_exports(root, args.godot_bin)
        elif args.command == "verify-score":
            result = verify_score(root, args.godot_bin)
        elif args.command == "verify-module":
            result = verify_module(root, args.ref, args.godot_bin)
        elif args.command == "verify-feedback":
            result = verify_feedback(root, args.godot_bin, args.capture)
        elif args.command == "verify-recipe":
            result = verify_recipe(root, args.godot_bin)
        elif args.command == "stats":
            result = stats(validate_root(root)[0])
        elif args.command == "validate":
            catalog, _ = validate_delivery(root)
            if (root / "mechanics").exists():
                from local_kb.candidate_pack import LEGACY, load_candidates
                if (root / "mechanics/v3").exists():
                    from local_kb.expanded_candidates import load_expanded
                    load_expanded(root)
                else:
                    load_candidates(root)
                if (root / "mechanics/v1").exists():
                    load_candidates(root, LEGACY)
            result = {"status": "ok", "entries": len(catalog["entries"])}
        else:
            result = snapshot(root, args.catalog_version)
    except (OSError, ValueError, RecursionError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(canonical(result))
    return 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
