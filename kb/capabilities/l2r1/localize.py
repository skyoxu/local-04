"""Attach translations to the pinned R4 graph without changing source nodes (ADR-0066/0067/0068)."""

from hashlib import sha256
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent


def require(value, message):
    if not value:
        raise ValueError(message)


def translate(graph, level, row, encode):
    ref, digest, language, title, summary = row.split("|")
    original = graph["nodes"].get(ref)
    require(original and original["level"] == level, "Invalid translation target: " + ref)
    require(ref not in graph["zh"], "Duplicate translation: " + ref)
    source = {field: original[field] for field in ("title", "summary")}
    require(sha256(encode(list(source.values()))).hexdigest() == digest, "Source changed: " + ref)
    translated = dict(title=title, summary=summary)
    require(language in {"en", "zh"}, "Unknown language")
    if language == "en":
        graph["en"][ref] = translated
        graph["zh"][ref] = source
    else:
        graph["zh"][ref] = translated


def extend(graph, encode):
    nodes = graph["nodes"]
    graph["en"] = {}
    # Some existing L1 records also exist in evaluation, without the author-only support edges.
    previous = dict(row.split("|") for row in (HERE / "l1-zh-r4.psv").read_text(encoding="utf-8").splitlines())
    refs = {k for k, v in nodes.items() if v["level"] in ("L1", "L3")}
    for ref in refs:
        item = nodes[ref]
        if item["level"] == "L1" and item["id"] in previous and ref not in graph["zh"]:
            graph["zh"][ref] = dict(title=item["translations"][0], summary=previous[item["id"]])
    groups = ("shared", "author") if graph["mode"] == "author" else ("shared",)
    for level in ("L1", "L3"):
        for group in groups:
            path = HERE / f"{level.lower()}-{group}-r5.psv"
            for row in path.read_text(encoding="utf-8").splitlines():
                translate(graph, level, row, encode)
    require(refs <= graph["zh"].keys(), "Incomplete bilingual coverage")
    for ref in refs:
        english = graph["en"].get(ref, nodes[ref])
        chinese = graph["zh"][ref]
        for field in ("title", "summary"):
            require(re.search("[a-zA-Z]", english[field]) and not re.search("[\u4e00-\u9fff]", english[field]),
                    "Invalid English: " + ref)
            require(re.search("[\u4e00-\u9fff]", chinese[field]), "Invalid Chinese: " + ref)
