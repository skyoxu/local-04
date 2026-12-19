"""Offline GDD view reader. ADR-0039. No admin imports or fallback to a live catalog."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter_ns

REQUEST = "local-gdd.request.v1"
RESULT = "local-gdd.result.v1"
VIEW = "local-gdd.view.v1"
SHA = r"[0-9a-f]{64}"
MAX_BATCH = 32
CODES = {"ok": 0, "hit": 0, "multiple": 0, "zero_hit": 0, "batch": 0,
         "invalid_request": 2, "no_catalog": 3, "snapshot_missing": 3,
         "snapshot_corrupt": 3, "id_missing": 4, "version_missing": 4,
         "unavailable": 4, "isolation_failed": 6, "reader_error": 7}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return sha256(value).hexdigest()


def check(condition):
    if not condition:
        raise ValueError("invalid")


def pairs(items):
    obj = dict(items)
    check(len(obj) == len(items))
    return obj


def parse(data):
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=pairs)
    canonical(obj)
    return obj


def label(value, length=160):
    return type(value) is str and 0 < len(value) <= length and value.strip() == value


def read_view(directory, expected, mode):
    if not re.fullmatch(SHA, expected):
        return None, "isolation_failed"
    try:
        raw = (directory / "view.json").read_bytes()
    except FileNotFoundError:
        return None, "no_catalog"
    except OSError:
        return None, "unavailable"
    if digest(raw) != expected:
        return None, "snapshot_corrupt"
    try:
        view = parse(raw)
        check(view["schema"] == VIEW and view["mode"] == mode)
        check(re.fullmatch(SHA, view["filter_sha256"]))
        check(digest(canonical(view["rows"])) == view["index_sha256"])
        check(len({r["key"] for r in view["rows"]}) == len(view["rows"]))
        return view, None
    except (ValueError, KeyError, TypeError, RecursionError):
        return None, "isolation_failed"


def tokens(text):
    seen = {}
    for part in re.findall(r"[a-z0-9]+(?:[._:-][a-z0-9]+)*|[\u3400-\u9fff]+", text.casefold()):
        seen[part] = True
        if len(part) > 2 and "\u3400" <= part[0] <= "\u9fff":
            for i in range(len(part) - 1):
                seen[part[i:i + 2]] = True
    return list(seen)


def rank(row, text, terms):
    exact = text == row["key"].casefold()
    alias = text in (a.casefold() for a in row["aliases"])
    fields = "\n".join([row["key"], row["title"], *row["aliases"], row["summary"]]).casefold()
    hits = [term for term in terms if term in fields]
    coverage = 100 * len(hits) // max(1, len(terms))
    if not exact and not alias and coverage < 50:
        return None
    reasons = [key for key, ok in (("exact_id", exact), ("alias", alias), ("tokens", hits)) if ok]
    return dict(row, score=coverage + exact * 1000 + alias * 300, reasons=reasons, matched=hits)


def query(view, item):
    check(set(item) <= {"id", "command", "text", "limit", "kind"})
    check(view["mode"] != "scoring" and label(item.get("text"), 1024))
    kind = item.get("kind", "all")
    limit = item.get("limit", 10)
    check(kind in ("all", "material", "capability") and type(limit) is int and 1 <= limit <= 50)
    text = item["text"].casefold()
    terms = tokens(text)
    rows = [r for r in view["rows"] if kind in ("all", r["kind"])]
    hits = [m for r in rows if (m := rank(r, text, terms))]
    hits.sort(key=lambda m: (-m["score"], m["key"]))
    for hit in hits:
        relation = hit.get("relation")
        # Editorial equivalence only applies to the specific quoted phrase.
        if text == hit.get("example_text", "").casefold() and relation in ("equivalent", "new_rule"):
            hit["comparison"] = "equivalent" if relation == "equivalent" else "different_effect"
        else:
            hit["comparison"] = "related" if hit["score"] >= 100 else "insufficient"
    status = "multiple" if len(hits) > 1 else "hit" if hits else "zero_hit"
    return dict(status=status, candidates=hits[:limit], truncated=len(hits) > limit, searched=len(rows))


def opened(view, item, directory):
    check(set(item) == {"id", "command", "key"} and label(item["key"], 512))
    key = item["key"]
    row = next((r for r in view["rows"] if r["key"] == key), None)
    if row is None:
        same = "@" in key and any(r["kind"] == "capability" and
                                  r["key"].partition("@")[0] == key.partition("@")[0]
                                  for r in view["rows"])
        return dict(status="version_missing" if same else "id_missing")
    sha = row["sha256"]
    check(re.fullmatch(SHA, sha))
    try:
        data = (directory / "objects" / sha).read_bytes()
        if digest(data) != sha:
            return dict(status="snapshot_corrupt")
        return dict(status="ok", entry=row, body=data.decode("utf-8"))
    except (OSError, UnicodeError):
        return dict(status="unavailable")


def single(view, item, directory):
    result = dict(id=None, status="invalid_request")
    if not isinstance(item, dict) or not label(item.get("id")):
        return result
    result["id"] = item["id"]
    try:
        if item.get("command") == "query":
            result.update(query(view, item))
        elif item.get("command") == "open":
            result.update(opened(view, item, directory))
    except (ValueError, TypeError, KeyError):
        pass
    return result


def dispatch(view, request, directory):
    check(isinstance(request, dict))
    base = {"schema", "mode", "snapshot_id", "filter_sha256", "id", "command"}
    if view["mode"] == "evaluation" and not {"filter_sha256", "mode", "snapshot_id"} <= request.keys():
        return dict(status="isolation_failed")
    check(base <= request.keys() and request["schema"] == REQUEST and label(request["id"]))
    if request["mode"] != view["mode"] or request["filter_sha256"] != view["filter_sha256"]:
        return dict(status="isolation_failed")
    if request["snapshot_id"] != view["snapshot_id"]:
        return dict(status="snapshot_missing")
    if request["command"] == "batch":
        check(set(request) == base | {"items"} and isinstance(request["items"], list))
        items = request["items"]
        check(1 <= len(items) <= MAX_BATCH)
        return dict(status="batch", items=[single(view, item, directory) for item in items])
    return single(view, {k: v for k, v in request.items() if k not in base - {"id", "command"}}, directory)


def run(directory, expected, mode, data):
    start = perf_counter_ns()
    response = dict(schema=RESULT, id=None, status="invalid_request", mode=mode)
    try:
        request = parse(data)
        check(isinstance(request, dict))
        if label(request.get("id")):
            response["id"] = request["id"]
        view, error = read_view(directory, expected, mode)
        if error:
            response["status"] = error
        else:
            response.update({k: view[k] for k in ("snapshot_id", "catalog_version",
                                                  "index_sha256", "filter_sha256", "sources_sha256")})
            response.update(dispatch(view, request, directory))
    except (TypeError, ValueError, RecursionError):
        pass
    except Exception:
        response = dict(schema=RESULT, id=None, mode=mode, status="reader_error")
    response["elapsed_us"] = (perf_counter_ns() - start) // 1000
    return response, CODES[response["status"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["author", "evaluation", "scoring"], required=True)
    parser.add_argument("--view-sha256", required=True)
    args = parser.parse_args()
    obj, code = run(Path(__file__).resolve().parent, args.view_sha256, args.mode, sys.stdin.buffer.read())
    sys.stdout.buffer.write(canonical(obj) + b"\n")
    sys.exit(code)
