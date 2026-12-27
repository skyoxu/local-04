"""Primary whole-document CLI, legacy 1.x replay and composition checks. ADR-0059."""
import argparse
from pathlib import Path
import sys

import mechanic_infer as legacy
from local_kb.contracts import canonical, require
from local_kb.document import Reader
from local_kb.document_source import document


def execute(args):
    if args.edition != "1.5.0":
        return legacy.execute(args)
    data = document()
    if args.command not in ("review", "infer"):
        result = legacy.execute(argparse.Namespace(**dict(vars(args), edition="1.4.0")))
    else:
        with args.path.open("rb") as stream:
            raw = stream.read(2_000_001)
        require(len(raw) <= 2_000_000, "invalid GDD size")
        result = Reader(data).read(raw.decode("utf-8-sig"),args.command == "infer" or args.expand)
    for key in ("version","manifest_sha256","inference_version","inference_sha256","h2_eligible"):
        result[key] = data[key]
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--edition",choices=[f"1.{n}.0" for n in range(6)],default="1.5.0")
    commands = parser.add_subparsers(dest="command",required=True)
    for op in ("infer","check","review"):
        sub = commands.add_parser(op,allow_abbrev=False)
        sub.add_argument("path",type=Path)
        if op == "review":
            sub.add_argument("--expand",action="store_true")
    commands.add_parser("open").add_argument("ref")
    commands.add_parser("list")
    try:
        reply = execute(parser.parse_args())
        sys.stdout.buffer.write(canonical(reply))
        if reply.get("status") == "blocked":
            raise SystemExit(2)
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(1,f"Invalid document: {exc}\n")


if __name__ == "__main__":
    main()
