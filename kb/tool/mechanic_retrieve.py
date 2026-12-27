"""Stable entry point for current and pinned whole-document retrieval. ADR-0062."""
import argparse
from pathlib import Path
import sys

import mechanic_search as legacy
from local_kb.contracts import canonical, require
from local_kb.context_reader import Reader as ContextReader
from local_kb.gameplay_reader import Reader as LayoutReader
from local_kb.chain_reader import Reader as ChainReader
from local_kb.chain_source import chains
from local_kb.gameplay_source import parsing
from local_kb.context_source import context


CURRENT = "1.6.0"
READERS = {"1.5.2":(context,ContextReader), "1.5.3":(parsing,LayoutReader), CURRENT:(chains,ChainReader)}
EDITIONS = legacy.EDITIONS + list(READERS)


def execute(args):
    if args.edition not in READERS:
        return legacy.execute(args)
    load,reader = READERS[args.edition]
    data = load()
    if args.command in ("infer","review"):
        with args.path.open("rb") as stream:
            raw = stream.read(2_000_001)
        require(len(raw) <= 2_000_000, "invalid GDD size")
        expand = args.command == "infer" or args.expand
        out = reader(data).read(raw.decode("utf-8-sig"),expand)
    else:
        request = argparse.Namespace(**dict(vars(args),edition="1.4.0"))
        out = legacy.execute(request)
    for key in ("version","manifest_sha256","inference_version","inference_sha256","h2_eligible"):
        out[key] = data[key]
    return out


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--edition",choices=EDITIONS,default=CURRENT)
    commands = parser.add_subparsers(dest="command",required=True)
    for op in ("infer","review","check"):
        command = commands.add_parser(op,allow_abbrev=False)
        command.add_argument("path",type=Path)
        if op == "review":
            command.add_argument("--expand",action="store_true")
    commands.add_parser("open").add_argument("ref")
    commands.add_parser("list")
    try:
        result = execute(parser.parse_args())
        sys.stdout.buffer.write(canonical(result))
        if result.get("status") == "blocked":
            raise SystemExit(2)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1,f"Invalid search: {exc}\n")


if __name__ == "__main__":
    main()
