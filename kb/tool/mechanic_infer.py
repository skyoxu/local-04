"""Screen local GDD text or check explicit draft bindings. ADR-0053."""
import argparse
from pathlib import Path
import sys

from local_kb.contracts import canonical, parse, require
from local_kb.inference_source import prepare
from local_kb.screening import assemble
from local_kb.adaptation import conditions, explicit, policy_route
from local_kb.pairing import proposal
from local_kb.hybrid import infer
from local_kb.mechanic_review import screen
from local_kb.hybrid_source import hybrid
from local_kb.semantic_source import semantic
from local_kb.pairing_source import latest
from local_kb.adaptation_source import current


def check(data, request):
    if isinstance(request, dict) and "policy" in request:
        return proposal(data, request)
    require(isinstance(request, dict) and set(request) <= {"members","phases","bindings"},
            "invalid composition request")
    selected = request.get("members")
    require(isinstance(selected, list) and all(isinstance(r, str) for r in selected),
            "invalid member list")
    data = explicit(data, selected)
    items = data["items"]
    refs = {item["ref"]: key for key, item in items.items()}
    require(selected and all(r in refs for r in selected), "unknown fixed member")
    draft = assemble(data, [refs[r] for r in selected], request.get("phases"), request.get("bindings"))
    if "variants" in data:
        draft["conditions"] = conditions(data, selected)
        policy_route(data, draft)
    return draft


def execute(args):
    data = {"1.0.0": prepare, "1.1.0": current, "1.2.0": latest, "1.3.0": semantic, "1.4.0": hybrid}[args.edition]()
    header = {k: data[k] for k in ("version", "manifest_sha256", "inference_sha256",
                                   "inference_version", "h2_eligible")}
    if args.command in ("infer", "review"):
        raw = args.path.read_bytes()
        require(0 < len(raw) <= 2_000_000, "invalid GDD size")
        text = raw.decode("utf-8-sig")
        require(text.strip() and "\x00" not in text, "invalid GDD")
        result = (screen(data, text, args.expand) if args.command == "review" else infer(data, text))
        if "references" not in result:
            result["references"] = {k: data["items"][k]["ref"] for k in result["related"]+result["loops"]}
        result["guide_refs"] = {k: data["guides"][k]["ref"] for k in result["guides"]}
    elif args.command == "check":
        result = check(data, parse(args.path.read_bytes()))
    elif args.command == "open":
        refs = {v["ref"]: v for v in [*data["items"].values(), *data["guides"].values()]}
        refs.update({r: dict(v, ref=r) for r, v in data.get("variants", {}).items()})
        require(args.ref in refs, "unknown version")
        result = dict(record=refs[args.ref])
    else:
        result = dict(items={k:v["ref"] for k,v in data["items"].items()},
                      guides={k:v["ref"] for k,v in data["guides"].items()})
        if "variants" in data:
            result["variants"] = {r: v["base"] for r, v in data["variants"].items()}
        if "pairs" in data:
            result["policies"] = data["pairs"]
    return dict(header, **result)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--edition", choices=("1.0.0", "1.1.0", "1.2.0", "1.3.0", "1.4.0"), default="1.4.0")
    cmd = parser.add_subparsers(dest="command", required=True)
    for command in ("infer", "check"):
        cmd.add_parser(command).add_argument("path", type=Path)
    review = cmd.add_parser("review", allow_abbrev=False)
    review.add_argument("path", type=Path)
    review.add_argument("--expand", action="store_true")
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
