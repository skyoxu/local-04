"""Screen local GDD text or check explicit draft bindings. ADR-0053."""
import argparse
from pathlib import Path
import sys

from local_kb.contracts import canonical, parse, require
from local_kb.inference_source import prepare
from local_kb.screening import assemble, infer


def check(data, request):
    require(isinstance(request, dict) and set(request) <= {"members","phases","bindings"},
            "invalid composition request")
    items = data["items"]
    refs = {item["ref"]: key for key, item in items.items()}
    selected = request.get("members")
    require(isinstance(selected, list) and selected and
            all(isinstance(r, str) and r in refs for r in selected), "unknown fixed member")
    return assemble(data, [refs[r] for r in selected], request.get("phases"), request.get("bindings"))


def execute(args):
    data = prepare()
    header = {k: data[k] for k in ("version", "manifest_sha256", "inference_sha256",
                                   "inference_version", "h2_eligible")}
    if args.command == "infer":
        raw = args.path.read_bytes()
        require(0 < len(raw) <= 2_000_000, "invalid GDD size")
        text = raw.decode("utf-8-sig")
        require(text.strip() and "\x00" not in text, "invalid GDD")
        result = infer(data, text)
        result["references"] = {k: data["items"][k]["ref"] for k in result["related"]+result["loops"]}
        result["guide_refs"] = {k: data["guides"][k]["ref"] for k in result["guides"]}
    elif args.command == "check":
        result = check(data, parse(args.path.read_bytes()))
    elif args.command == "open":
        refs = {v["ref"]: v for v in [*data["items"].values(), *data["guides"].values()]}
        require(args.ref in refs, "unknown version")
        result = dict(record=refs[args.ref])
    else:
        result = dict(items={k:v["ref"] for k,v in data["items"].items()},
                      guides={k:v["ref"] for k,v in data["guides"].items()})
    return dict(header, **result)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    cmd = parser.add_subparsers(dest="command", required=True)
    for command in ("infer", "check"):
        cmd.add_parser(command).add_argument("path", type=Path)
    cmd.add_parser("open").add_argument("ref")
    cmd.add_parser("list")
    try:
        response = execute(parser.parse_args())
        sys.stdout.buffer.write(canonical(response))
        if response.get("status") == "blocked":
            raise SystemExit(2)
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(1, f"Invalid draft: {exc}\n")


if __name__ == "__main__":
    main()
