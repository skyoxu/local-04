"""Cross-check receipt sets and export every line's disposition. ADR-0044/0065."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from inputs220 import digest, panel, require, save, source
from whole220 import pick
from document_score220 import run_all
from native220 import exercise


def trace(text, lang, row):
    selected, reasons = pick(text, lang)
    require(len(reasons) == row["lines"] and dict(Counter(reasons)) == row["counts"],
            "line counts changed")
    for choice, response in zip(selected, row["passages"], strict=True):
        require(all(response[key] == value for key, value in choice.items()), "wrong positions")
    offset, lines = 0, []
    for raw, reason in zip(text.splitlines(keepends=True), reasons, strict=True):
        lines.append([offset, offset+len(raw), reason])
        offset += len(raw)
    require(offset == len(text), "partial coverage")
    return lines


def edition(reply):
    require(reply["version"] == "4.0.0", "wrong mechanism data")


def audit(native, documents, model):
    raw_summary = (native / "complete.json").read_bytes()
    exercise(native, False)
    require(raw_summary == (native / "complete.json").read_bytes(), "changed native summary")
    entries = json.loads(raw_summary)["rows"]
    verified = run_all(documents, model, False)
    summary = (documents / "complete.json").read_bytes()
    require(json.loads(summary) == verified, "changed document summary")
    records, counts = {}, defaultdict(Counter)
    readers = {"native": digest(raw_summary), "documents": digest(summary)}
    for lang in ("zh", "en"):
        def outputs(arm):
            raw = (documents / (arm + "-" + lang + ".jsonl")).read_bytes()
            require(digest(raw) == verified["results"][arm][lang]["output"], "changed document bytes")
            return raw.splitlines()

        for (group, item), left, right in zip(panel(lang), outputs("selective"),
                                              outputs("adaptive"), strict=True):
            prefix = f"{lang}-{group}-{item['i']}"
            kind = item.get("kind", "unclassified")
            raw = source(item)
            text = raw.decode("utf-8-sig")
            statuses = {}
            for number, mode in enumerate(("rules", "expanded")):
                tag = prefix + "-" + str(number)
                data = (native / (tag + ".json")).read_bytes()
                require(digest(data) == entries[tag]["digest"], "changed native bytes")
                reply = json.loads(data)
                edition(reply)
                require(reply["presentation"]["view"] == mode, "view mismatch")
                statuses[mode] = reply["status"]
                counts["/".join((lang, kind, mode))][reply["status"]] += 1
            a, b = json.loads(left), json.loads(right)
            require(a["sha256"] == b["sha256"] == digest(raw), "source mismatch")
            lines = trace(text, lang, a)
            require(lines == trace(text, lang, b), "incompatible scan")
            records[prefix] = dict(sha256=digest(raw), kind=kind, native=statuses, lines=lines)
    require(len(records) == 120, "incomplete audit")
    return dict(version="4.0.0", readers=readers, counts=counts, records=records)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("native", type=Path)
    cli.add_argument("documents", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    result = audit(args.native, args.documents, args.model)
    save(args.output, result)
    print(dict(result["counts"]))
