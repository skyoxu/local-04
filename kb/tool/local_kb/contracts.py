"""Strict subset of JSON Schema and canonical JSON, ADR-0033."""
from functools import cache
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TYPES = {str: "string", int: "integer", float: "number", bool: "boolean",
         list: "array", dict: "object", type(None): "null"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def _finite(value):
    number = float(value)
    require(math.isfinite(number), "invalid number")
    return number


def parse(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                      parse_float=_finite, parse_constant=_finite)


def canonical(value, compact=False):
    style = {"separators": (",", ":")} if compact else {"indent": 2}
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, **style)
    return (text if compact else text + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


@cache
def schema(name):
    return parse((ROOT / "contracts" / f"local-kb-{name}.v1.schema.json").read_bytes())


def validate(value, specification, path="$"):
    rule = schema(specification) if isinstance(specification, str) else specification
    allowed = rule.get("type", [])
    if isinstance(allowed, str):
        allowed = [allowed]
    actual = TYPES[type(value)]
    if allowed:
        require(actual in allowed or (actual == "integer" and "number" in allowed),
                f"{path}: expected {allowed}")
    if "const" in rule:
        require(value == rule["const"], f"{path}: invalid constant")
    if "enum" in rule:
        require(value in rule["enum"], f"{path}: invalid choice")
    if isinstance(value, str) and "pattern" in rule:
        pattern = rule["pattern"]
        match = re.fullmatch if pattern.startswith("^") else re.search
        require(match(pattern, value), f"{path}: invalid format")
    if isinstance(value, dict):
        for name in rule.get("required", []):
            require(name in value, f"{path}.{name}: required")
        for name, item in value.items():
            child = rule.get("properties", {}).get(name, rule.get("additionalProperties", True))
            require(child is not False, f"{path}.{name}: unknown field")
            if child is not True:
                validate(item, child, f"{path}.{name}")
    if isinstance(value, list):
        require(len(value) >= rule.get("minItems", 0), f"{path}: too few items")
        if "items" in rule:
            for i, item in enumerate(value):
                validate(item, rule["items"], f"{path}[{i}]")
