"""Pinned archive and dependency integrity checks, ADR-0033 section 5b."""
from .contracts import digest, parse, require, validate
from .paths import checked, directory, files_for
from .result import result


def verify_file(root, path, expected, report):
    try:
        data = checked(root, path).read_bytes()
    except FileNotFoundError:
        report(path, "file_missing")
    except (ValueError, OSError):
        report(path, "file_unreadable")
    else:
        if digest(data) == expected:
            return data
        report(path, "digest_mismatch")
    return None


def verify_archive(root, row, report):
    if row["archive_state"] == "missing":
        report("", "archive_missing")
        return None
    path = directory(row) + "/entry.json"
    data = verify_file(root, path, row["entry_sha256"], report)
    body = None
    for name, expected in row["files"].items():
        content = verify_file(root, name, expected, report)
        if row["kind"] == "recipe" and name == directory(row) + "/body.md":
            body = content
    if data is None:
        return None
    try:
        entry = parse(data)
        validate(entry, "entry")
        require(directory(entry) == directory(row) and entry["archive_state"] == "present" and
                files_for(entry) == row["files"] and entry["dependencies"] == row["dependencies"],
                "catalog mismatch")
        if body is not None:
            entry["body"] = body.decode("utf-8")
            require(entry["body"].strip(), "empty recipe body")
        return entry
    except Exception:
        report(path, "entry_invalid")
        return None


def inspect_graph(root, ref, rows):
    active, done, retired, missing = set(), set(), set(), set()
    original = None
    stack = [(ref, False)]
    while stack:
        current, leaving = stack.pop()
        if leaving:
            done.add(current)
            active.remove(current)
        elif current in active:
            missing.add((current, "", "dependency_cycle"))
        elif current not in rows:
            missing.add((current, "", "dependency_missing"))
        elif current not in done:
            row = rows[current]
            if current != ref and row["lifecycle"] == "retired":
                retired.add(current)
            entry = verify_archive(root, row, lambda p, r: missing.add((current, p, r)))
            if current == ref:
                original = entry
            active.add(current)
            stack.append((current, True))
            stack.extend((dep, False) for dep in reversed(row["dependencies"]))
    issues = [dict(ref=r, path=p, reason=why) for r, p, why in sorted(missing)]
    return original, sorted(retired), issues


def visual_status(row):
    if row["visual_verification_required"] and not any(
            v["result"] == "pass" and v["evidence_level"] == "repo-verified" and
            v["run_mode"] in {"desktop-interactive", "visual-capture"}
            for v in row["verification_summary"]):
        return "\u5019\u9009\u53c2\u8003\uff0c\u5f53\u524d\u7248\u672c\u89c6\u89c9\u5f85\u9a8c\u8bc1"
    return None


def reopen(root, request, catalog):
    ref = request["ref"]
    rows = {row["ref"]: row for row in catalog["entries"]}
    registered = next((row for row in rows.values() if row["id"] == ref.split("@")[0]), None)
    if not registered:
        return result(request, "id_missing", catalog, missing=[])
    if "kind" in request and registered["kind"] not in request["kind"]:
        return result(request, "invalid_request", catalog, reason="kind_mismatch")
    if ref not in rows:
        return result(request, "version_missing", catalog, missing=[])
    row = rows[ref]
    try:
        original, retired, missing = inspect_graph(root, ref, rows)
    except Exception:
        missing = [dict(ref=ref, path=directory(row) + "/entry.json", reason="entry_invalid")]
    if missing:
        return result(request, "unavailable", catalog, lifecycle=row["lifecycle"], missing=missing)
    entry = {k: row[k] for k in ("ref", "kind", "lifecycle", "files", "entry_sha256",
                                 "verification_summary")}
    entry.update(path=directory(row), provenance=original["provenance"], license=original["license"],
                 retired=row["lifecycle"] == "retired", retired_dependencies=retired)
    if original["details"]:
        entry["details"] = original["details"]
    if row["kind"] == "module" and "module_contract" in row.get("details", {}):
        entry["details"] = row["details"]
    if row["kind"] == "type-guide" and "design" in row.get("details", {}):
        entry["details"] = dict(row["details"], aliases=row["aliases"])
    if row["kind"] == "capability" and original["details"]:
        entry["details"] = dict(original["details"], aliases=original["aliases"])
    if row["kind"] == "light-preset" and original["details"]:
        entry["details"] = dict(original["details"], pinned_dependencies=row["dependencies"])
    if "body" in original:
        entry["details"] = dict(original["details"], dependencies=row["dependencies"],
                                body=original["body"])
    if restored := row.get("details", {}).get("archive_restoration"):
        entry.setdefault("details", {})["archive_restoration"] = restored
    if status := visual_status(row):
        entry["visual_status"] = status
    return result(request, "ok", catalog, entry=entry)
