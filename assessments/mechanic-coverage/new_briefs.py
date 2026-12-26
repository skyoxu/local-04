"""Supplemental post-freeze design briefs, separate from third-party data. ADR-0056."""
import argparse
from pathlib import Path

from design_holdout import assess, readers
from semantic_replay import digest, parse, replay, require, save

PIN = "b00299bbf712c441886b71df91945464a67988789d4739059b8e83b28e49bb81"


def evaluate():
    editions = readers()
    raw = (replay.HERE/"new-briefs.json").read_bytes()
    require(digest(raw) == PIN, "briefs drift")
    records = parse(raw)
    texts = [r["body"] for r in records]
    require(len(set(texts)) == len(records) == 16, "duplicate brief")
    result = assess(editions, texts, records)
    for version in result.values():
        version["abstained"] = [not a["loops"] for r, a in zip(records, version["rows"])
                                if not r["loops"]]
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("--output", type=Path, required=True)
    target = cli.parse_args().output
    require(not target.exists(), "existing output")
    report = evaluate()
    save(target, report)
    for edition, row in report.items():
        print(edition, row["totals"], row["abstained"])
