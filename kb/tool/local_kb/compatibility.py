"""Assess each tool operation without silently hiding incompatible options."""
import re

from .matching import matches


def tool_facets(row, filters):
    """Keep conditions on the same operation. Never fuse two unrelated operations."""
    facets = row["facets"]
    if row["kind"] != "tool" or not filters:
        return facets
    details = row.get("details", {})
    base = details.get("requirements", {})
    extras = details.get("operation_requirements", {})
    ops = facets.get("operation")
    if not isinstance(ops, list) or not isinstance(base, dict) or not isinstance(extras, dict):
        return facets
    if not ({"desktop", "plugin", "dotnet_editor"} | set(base) |
            {k for op in extras.values() if isinstance(op, dict) for k in op}) & filters.keys():
        return facets
    selected = []
    for operation in ops:
        extra = extras.get(operation, {})
        if not isinstance(extra, dict):
            continue
        conditions = {**facets, **base, **extra, "operation": operation}
        if "desktop_conditions" in details:
            conditions["desktop"] = operation in details["desktop_conditions"]
        if matches(conditions, filters):
            selected.append(operation)
    return dict(facets, operation=selected) if selected else None


def operation_key(text):
    # Preserve meaningful symbols such as the hash in C#.
    return re.sub(r"[^\w#+]", "", text.casefold())


def version(value):
    if isinstance(value, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", value):
        parts = tuple(int(n) for n in value.split("."))
        return parts + (0,) * (3 - len(parts))
    return None


def satisfies(key, supplied, expected):
    if key.endswith("_version"):
        actual, minimum = version(supplied), version(expected)
        return actual is not None and minimum is not None and actual >= minimum
    values = expected if isinstance(expected, list) else [expected]
    actual = supplied if isinstance(supplied, list) else [supplied]
    return any(str(value).casefold() == str(item).casefold() for value in actual for item in values)


def diagnose(requirements, env):
    missing, unmet = [], []
    for key, expected in sorted(requirements.items()):
        if key not in env:
            missing.append(key)
        elif not satisfies(key, env[key], expected):
            unmet.append(key)
    return {"compatibility": "unmet_conditions" if unmet else
            "needs_verification" if missing else "applicable",
            "missing_conditions": missing, "unmet_conditions": unmet,
            "requirements": requirements}


def assess(row, details, request):
    env = request.get("env", {})
    configured = details.get("requirements", {})
    required = dict(configured) if isinstance(configured, dict) else {}
    # A list of supported languages can check a declared environment without
    # making language mandatory for a language-independent operation.
    for key in ("language", "os"):
        if key == "language" and row["kind"] == "tool" and details.get("supported_languages"):
            if key in env:
                required.setdefault(key, details["supported_languages"])
            continue
        choices = details.get(key, row["facets"].get(key))
        if choices:
            required.setdefault(key, choices)
    per_op = details.get("operation_requirements", {})
    operations = row["facets"].get("operation", details.get("operations", []))
    operations = [operations] if isinstance(operations, str) else operations
    requested = request["filters"].get("operation", [])
    by_operation = {}
    for op in operations if isinstance(operations, list) else []:
        if not isinstance(op, str) or (requested and op not in requested):
            continue
        extra = per_op.get(op) if isinstance(per_op, dict) else None
        by_operation[op] = diagnose({**required, **(extra if isinstance(extra, dict) else {})}, env)
    key = operation_key(request.get("text", ""))
    selected = next((op for op in by_operation if operation_key(op) == key), None)
    if selected is None and key:
        # Prefer the longest named operation inside a natural-language query.
        named = [op for op in by_operation if len(operation_key(op)) >= 2 and operation_key(op) in key]
        selected = max(named, key=lambda op: len(operation_key(op)), default=None)
    # Repeated facet values are alternatives. Report the best supported operation,
    # keeping each independent diagnosis available to the caller.
    if by_operation and selected not in by_operation:
        priority = {"applicable": 0, "needs_verification": 1, "unmet_conditions": 2}
        selected = min(by_operation, key=lambda op: priority[by_operation[op]["compatibility"]])
    assessment = by_operation[selected].copy() if by_operation else diagnose(required, env)
    installed = {name.casefold() for name in env.get("installed_tool", [])}
    if details.get("reference_only"):
        assessment["compatibility"] = "reference_only"
        for info in by_operation.values():
            info["compatibility"] = "reference_only"
    readiness = "readable"
    if row["kind"] == "tool" and not details.get("reference_only"):
        identities = {row[k].casefold() for k in ("id", "ref", "title")}
        readiness = "installed" if identities & installed else "installable"
    if row["kind"] == "tool" and details.get("evidence_level") == "upstream-claim":
        assessment["evidence"] = {"upstream": "upstream-claim",
                                  "local_installation": "caller-reported" if readiness == "installed" else None,
                                  "project_verification": None}
    return dict(assessment, readiness=readiness, by_operation=by_operation)
