"""1.6.2 mode-aware candidate entry point. Pinned earlier readers stay intact. ADR-0064."""
import argparse
from pathlib import Path
import sys

import mechanic_actions as prior
from local_kb.contracts import canonical, require
from local_kb.scope_reader import Reader
from local_kb.scope_source import scope

CURRENT = "1.6.2"
EDITIONS = [*prior.prior.EDITIONS,prior.CURRENT,CURRENT]


def execute(args):
    if args.edition != CURRENT:
        return prior.execute(args)
    data = scope()
    if args.command in ("infer","review"):
        with args.path.open("rb") as stream:
            raw = stream.read(2_000_001)
        require(len(raw)<=2_000_000,"invalid GDD size")
        out = Reader(data).read(raw.decode("utf-8-sig"),args.command=="infer" or args.expand)
    else:
        out = prior.execute(argparse.Namespace(**dict(vars(args),edition=prior.CURRENT)))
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
        if op=="review":
            command.add_argument("--expand",action="store_true")
    commands.add_parser("open").add_argument("ref")
    commands.add_parser("list")
    try:
        result = execute(parser.parse_args())
        sys.stdout.buffer.write(canonical(result))
        if result.get("status")=="blocked":
            raise SystemExit(2)
    except (OSError,ValueError,RecursionError) as exc:
        parser.exit(1,f"Invalid search: {exc}\n")


if __name__=="__main__":
    main()
