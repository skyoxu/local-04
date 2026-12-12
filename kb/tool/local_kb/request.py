"""Normalize logical requests separately from host-only options, ADR-0033."""
import argparse
import json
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


def options(argv):
    parser = Parser(prog="local-kb", allow_abbrev=False)
    parser.add_argument("command", choices=["open", "query"])
    parser.add_argument("ref", nargs="?")
    for name in ("kb-root", "log", "snapshot", "request", "text", "scope"):
        parser.add_argument("--" + name, action=Once)
    parser.add_argument("--kind", action="append")
    parser.add_argument("--filter", action="append")
    parser.add_argument("--limit", action=Once, type=int)
    parser.add_argument("--include-retired", action="store_true", default=None)
    env = schema("request")["properties"]["env"]["properties"]
    for field, rule in env.items():
        flag = "--" + field.replace("_", "-")
        if rule["type"] == "array":
            parser.add_argument(flag, action="append")
        elif rule["type"] == "boolean":
            parser.add_argument(flag, action=Once, type=str.lower, choices=["true", "false"])
        else:
            parser.add_argument(flag, action=Once)
    return vars(parser.parse_intermixed_args(argv))


def parse_request(args):
    root, log = kb_root(args.pop("kb_root")), args.pop("log")
    stdin = args.pop("request")
    request = {k: v for k, v in args.items() if v is not None}
    if stdin is not None:
        require(stdin == "-" and set(request) == {"command"}, "request_conflict")
        try:
            body = parse(sys.stdin.buffer.read())
            require(isinstance(body, dict) and body.pop("schema", "") == "local-kb.request.v1" and
                    body.get("command") == request["command"], "request_conflict")
            request = body
        except Exception as exc:
            raise ValueError("request_conflict") from exc
    else:
        if "filter" in request:
            filters = {}
            for value in request.pop("filter"):
                key, sep, item = value.partition("=")
                require(key.strip() and sep, "filter_malformed")
                filters.setdefault(key.strip(), []).append(item)
            request["filters"] = filters
        env = {}
        for key, rule in schema("request")["properties"]["env"]["properties"].items():
            if key in request:
                value = request.pop(key)
                env[key] = value == "true" if rule["type"] == "boolean" else value
        if env:
            request["env"] = env
    normalize(request)
    return request, root, log


def normalize(request):
    fields = schema("request")["properties"]
    query = request["command"] == "query"
    allowed = set(fields) - {"schema", "ref"} if query else {"command", "kind", "snapshot", "ref"}
    require(set(request) <= allowed, "request_conflict")
    if not query:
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
        require(query or len(kinds) == 1, "request_conflict")
        request["kind"] = sorted(set(kinds))
    if "snapshot" in request:
        pin = request["snapshot"]
        require(isinstance(pin, str) and re.fullmatch(fields["snapshot"]["pattern"], pin),
                "snapshot_id_malformed")
    try:
        validate(dict(request, schema="local-kb.request.v1"), "request")
        # Reject unpaired JSON surrogate escapes before emitting UTF-8.
        json.dumps(request, ensure_ascii=False).encode("utf-8")
    except ValueError as exc:
        raise ValueError("request_conflict") from exc
    if query:
        request.setdefault("scope", "public")
        request.setdefault("include_retired", False)
        require(request.setdefault("limit", 20) >= 1, "limit_invalid")
        filters = request.setdefault("filters", {})
        require(all(k.strip() for k in filters), "filter_malformed")
        request["filters"] = {k: sorted(set(v)) for k, v in filters.items()}
