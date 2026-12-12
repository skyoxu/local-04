"""Normalize logical requests separately from host-only options, ADR-0033."""
import argparse
import re
import sys

from .contracts import parse, require, schema, validate
from .paths import kb_root


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("request_conflict")


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        require(getattr(namespace, self.dest, None) is None, "request_conflict")
        setattr(namespace, self.dest, values)


def parse_request(argv):
    parser = Parser(prog="local-kb", allow_abbrev=False)
    parser.add_argument("command", choices=["open", "query"])
    parser.add_argument("ref", nargs="?")
    for name in ("kb-root", "log", "snapshot", "request"):
        parser.add_argument("--" + name, action=Once)
    parser.add_argument("--kind", action="append")
    args = parser.parse_intermixed_args(argv)
    request = {"command": args.command}
    if args.request is not None:
        require(args.request == "-" and args.ref is None and args.kind is None and
                args.snapshot is None, "request_conflict")
        try:
            body = parse(sys.stdin.buffer.read())
            require(isinstance(body, dict) and body.pop("schema", "") == "local-kb.request.v1" and
                    body.get("command") == args.command and
                    set(body) <= {"command", "ref", "kind", "snapshot"}, "request_conflict")
            request.update(body)
        except Exception as exc:
            raise ValueError("request_conflict") from exc
    else:
        for key in ("ref", "kind", "snapshot"):
            if getattr(args, key) is not None:
                request[key] = getattr(args, key)
    normalize(request)
    return request, kb_root(args.kb_root), args.log


def normalize(request):
    fields = schema("request")["properties"]
    if request["command"] == "open":
        ref = request.get("ref")
        require(isinstance(ref, str) and re.fullmatch(fields["ref"]["pattern"], ref),
                "ref_malformed")
    elif "kind" not in request:
        raise ValueError("kind_required")
    if "kind" in request:
        values = request["kind"]
        require(isinstance(values, list) and values and all(isinstance(k, str) for k in values),
                "unknown_kind")
        kinds = [k.strip() for group in values for k in group.split(",")]
        require(all(k in fields["kind"]["items"]["enum"] for k in kinds), "unknown_kind")
        require(request["command"] != "open" or len(kinds) == 1, "request_conflict")
        request["kind"] = sorted(set(kinds))
    if "snapshot" in request:
        pin = request["snapshot"]
        require(isinstance(pin, str) and re.fullmatch(fields["snapshot"]["pattern"], pin),
                "snapshot_id_malformed")
    require(request["command"] == "open", "request_conflict")
    validate(dict(request, schema="local-kb.request.v1"), "request")
