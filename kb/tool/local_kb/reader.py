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


def run(argv):
    fallback = {"command": command_hint(argv)}
    try:
        args = options(argv)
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


def main():
    try:
        data, code = run(sys.argv[1:])
    except Exception:
        fallback = {"command": command_hint(sys.argv[1:])}
        data, code = encode(result(fallback, "invalid_request", reason="internal_error"))
    sys.stdout.buffer.write(data)
    return code
