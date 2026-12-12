"""Integer scoring and stable tiebreaks from ADR-0033 section 5a."""
import json
import re

ID_BONUS = 1000
ALIAS_BONUS = 300
MIN_COVERAGE = 50


# Copied from scripts/python/_knowledge_locator_core.py:tokens. Keep this tool standalone.
def tokens(query: str) -> list[str]:
    parts = re.findall(r"[a-z0-9]+(?:[._:-][a-z0-9]+)*|[\u3400-\u9fff]+", query.casefold())
    result: list[str] = []
    for part in parts:
        values = [part]
        if re.fullmatch(r"[\u3400-\u9fff]+", part) and len(part) > 2:
            values += [part[index:index + 2] for index in range(len(part) - 1)]
        for value in values:
            if value and value not in result:
                result.append(value)
    return result


def matches(facets, filters):
    for key, choices in filters.items():
        if key not in facets:
            return False
        value = facets[key]
        if isinstance(value, list):
            if not set(value).intersection(choices):
                return False
        elif (value if isinstance(value, str) else json.dumps(value)) not in choices:
            return False
    return True


def score(row, text, terms):
    if not terms:
        return 0, ["filtered"], []
    fields = [row["id"], row["title"], row["summary"], *row["aliases"]]
    searchable = "\n".join(fields).casefold()
    matched = [term for term in terms if term in searchable]
    coverage = 100 * len(matched) // len(terms)
    exact = text == row["id"]
    alias = any(text == item.casefold().strip() for item in row["aliases"])
    if not exact and not alias and coverage < MIN_COVERAGE:
        return None
    reasons = []
    if exact:
        reasons.append("exact_id")
    if alias:
        reasons.append("alias")
    if matched:
        reasons.append("tokens")
    return coverage + exact * ID_BONUS + alias * ALIAS_BONUS, reasons, matched


def order(match):
    row, (points, _, _) = match
    version = tuple(-int(part) for part in row["version"].split("."))
    return -points, row["archive_state"] != "present", row["kind"], row["id"], version
