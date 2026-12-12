"""Lifecycle and verification records are external to archived entries, ADR-0033."""
from datetime import date
import re

from .contracts import digest, parse, require, validate
from .paths import checked, directory, safe_relative


def apply_decisions(root, files, rows):
    ordered = {}
    for path in files:
        if not path.startswith("decisions/") or path == "decisions/.keep":
            continue
        match = re.fullmatch(r"decisions/DR-([0-9]{4,})\.json", path)
        require(match, f"{path}: invalid decision filename")
        number = int(match[1])
        require(number not in ordered, f"{path}: duplicate decision number")
        ordered[number] = path

    previous = date.min
    decisions = {}
    for _, path in sorted(ordered.items()):
        data = checked(root, path).read_bytes()
        record = parse(data)
        validate(record, "decision", path)
        day = date.fromisoformat(record["date"])
        require(day >= previous, f"{path}: out-of-order decision date")
        previous = day
        row = rows.get(record["ref"])
        require(row, f"{path}: unknown local entry")
        before, after = record["from_status"], record["to_status"]
        require(before == row["lifecycle"] and (before, after) in {
            ("candidate", "published"), ("candidate", "retired"), ("published", "retired")
        }, f"{path}: illegal transition")
        require(after != "published" or row["archive_state"] == "present",
                f"{path}: cannot publish missing archive")
        row["lifecycle"] = after
        decisions[path] = digest(data)
    return decisions


def read_verifications(root, files, rows):
    owners = {directory(row).replace("entries/", "verifications/", 1): row for row in rows.values()}
    unused = {p for p in files if p.startswith("verifications/") and p != "verifications/.keep"}
    for path in sorted(unused):
        parent, name = path.rsplit("/", 1)
        match = re.fullmatch(r"VR-([0-9]{8})-[0-9]{2,}\.json", name)
        if not match:
            continue
        date.fromisoformat(match[1])
        require(parent in owners, f"{path}: unknown local entry")
        row = owners[parent]
        data = checked(root, path).read_bytes()
        record = parse(data)
        validate(record, "verification", path)
        log = record.get("raw_log")
        if log is not None or record["evidence_level"] == "repo-verified":
            require(log, f"{path}: raw_log required")
            safe_relative(log)
        unused.discard(path)
        row["verifications"].append({"path": path, "sha256": digest(data)})
        row["verification_summary"].append({key: record[key] for key in (
            "engine_version", "os", "run_mode", "evidence_level", "result")})
        for item in record["attachments"]:
            attachment = parent + "/" + item["path"]
            require(attachment in files and
                    digest(checked(root, attachment).read_bytes()) == item["sha256"],
                    f"{attachment}: missing or changed verification attachment")
            row["verifications"].append(dict(item, path=attachment))
            unused.discard(attachment)
    require(not unused, f"unclaimed verification files: {sorted(unused)}")
