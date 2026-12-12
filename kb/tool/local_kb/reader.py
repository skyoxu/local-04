"""Offline, read-only CLI dispatch (ADR-0033 and ADR-0034)."""
from pathlib import Path
import sys

from .catalog import load_catalog
from .query import query
from .reopen import reopen
from .request import options, parse_request
from .result import encode, result


def resolve(root, request):
    pin = request.get("snapshot")
    try:
        catalog = load_catalog(root, pin)
    except Exception as exc:
        status = "snapshot_missing" if pin else "no_catalog"
        reason = status if isinstance(exc, FileNotFoundError) else "snapshot_corrupt"
        return result(request, status, reason=reason)
    if request["command"] == "query":
        return query(request, catalog)
    return reopen(root, request, catalog)


def command_hint(argv):
    return next((arg for arg in argv if arg in {"open", "query"}), "open")


def run(argv, *, recipe=False, debug=False):
    fallback = {"command": command_hint(argv)}
    try:
        if (recipe or debug) and any(arg.split("=", 1)[0] == "--kind" for arg in argv):
            raise ValueError("kind_override")
        args = options(argv)
        if recipe or debug:
            if not (args["ref"] or "").strip():
                raise ValueError("target_empty")
            args["kind"] = ["recipe" if recipe else "troubleshooting"]
            if debug:
                if args["text"] is not None:
                    raise ValueError("request_conflict")
                args["text"] = args.pop("ref")
        fallback["command"] = args["command"]
        request, root, log = parse_request(args)
    except ValueError as exc:
        return encode(result(fallback, "invalid_request", reason=str(exc)))
    data, code = encode(resolve(root, request))
    if log:
        try:
            Path(log).write_bytes(data)
        except (ValueError, OSError):
            print("Warning: cannot write log.", file=sys.stderr)
    return data, code


def main(*, recipe=False, debug=False):
    argv = sys.argv[1:]
    if recipe or debug:
        argv = ["open" if recipe else "query", *argv]
    try:
        data, code = run(argv, recipe=recipe, debug=debug)
    except Exception:
        fallback = {"command": command_hint(argv)}
        data, code = encode(result(fallback, "invalid_request", reason="internal_error"))
    sys.stdout.buffer.write(data)
    return code
