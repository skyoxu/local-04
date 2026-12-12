"""Lifecycle and verification records are external to archived entries, ADR-0033."""
from datetime import date
import re

from .contracts import digest, parse, require, validate
from .paths import checked, directory, safe_relative


def apply_restoration(root, row, record, path):
    ref = row["ref"]
    sha = record["archive_sha256"]
    entry = parse(checked(root, directory(row) + "/entry.json").read_bytes())
    expected = entry.get("expected_archive_sha256")
    require(row["archive_state"] == "present" and row["files"] and
            row["entry_sha256"] == record["entry_sha256"], f"{ref}: invalid restoration")
    if row["kind"] == "engineering-template":
        require(row["files"] == {directory(row) + "/original.zip": sha}, "invalid template original")
    require(expected is None or expected == sha, f"{ref}: original archive digest mismatch")
    require(record["original_unverified"] == (expected is None), f"{ref}: invalid provenance")
    require("archive_restoration" not in row["details"], f"{ref}: duplicate restore")
    row["details"]["archive_restoration"] = dict(
        decision=path, archive_sha256=sha, original_unverified=record["original_unverified"])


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

    published = set()
    previous = date.min
    decisions = {}
    for _, path in sorted(ordered.items()):
        data = checked(root, path).read_bytes()
        record = parse(data)
        restoring = isinstance(record, dict) and record.get("schema") == "local-kb.restore.v1"
        validate(record, "restore" if restoring else "decision", path)
        day = date.fromisoformat(record["date"])
        require(day >= previous, f"{path}: out-of-order decision date")
        previous = day
        row = rows.get(record["ref"])
        require(row, f"{path}: unknown local entry")
        if restoring:
            require(row["ref"] not in published, "cannot publish before restoration")
            apply_restoration(root, row, record, path)
            decisions[path] = digest(data)
            continue
        before, after = record["from_status"], record["to_status"]
        require(before == row["lifecycle"] and (before, after) in {
            ("candidate", "published"), ("candidate", "retired"), ("published", "retired")
        }, f"{path}: illegal transition")
        require(after != "published" or row["archive_state"] == "present",
                f"{path}: cannot publish missing archive")
        if after == "published":
            published.add(row["ref"])
        row["lifecycle"] = after
        decisions[path] = digest(data)
    return decisions


def check_visual_record(root, parent, row, record):
    if (row["kind"] not in {"visual-ref", "module"} or record["result"] != "pass" or
            record["evidence_level"] != "repo-verified" or
            record["run_mode"] not in {"desktop-interactive", "visual-capture"}):
        return
    from importlib import import_module
    plugin = import_module(".kinds.visual-ref", __package__)
    details = record.get("details", {})
    plugin.text_fields(details, ("scene",))
    require(any(plugin.filled(details.get(k)) for k in ("state", "input")),
            "visual capture requires state or input")
    images = [a for a in record["attachments"] if a["path"].lower().endswith(".png")]
    require(images, "visual capture requires PNG attachment")
    references = set(row["files"].values())
    if row["kind"] == "module":
        require(details.get("entry_sha256") == row["entry_sha256"], "wrong captured version")
        require(directory(row) + "/" + details["scene"] in row["files"], "unknown capture scene")
        if row["ref"] == "ui.score_display@0.1.0":
            require(details.get("state") == "SCORE  7" and details["scene"] == "example/score_host.tscn",
                    "wrong score capture state")
    for item in images:
        require(item["sha256"] not in references, "reference is not a new capture")
        size = plugin.png_dimensions(checked(root, parent + "/" + item["path"]).read_bytes())
        if row["kind"] == "visual-ref":
            require(details.get("entry_sha256") == row["entry_sha256"], "wrong captured version")
            require(details.get("reference") == row["ref"], "wrong visual reference")
            require("%dx%d" % size == row["details"]["target_resolution"], "wrong visual resolution")
        if row["ref"] == "ui.score_display@0.1.0":
            require(size == (800, 450), "unexpected score viewport")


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
        check_visual_record(root, parent, row, record)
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
