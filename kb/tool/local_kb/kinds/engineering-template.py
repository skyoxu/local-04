"""Guidance is a document, not a runtime template (ADR-0033)."""
from ..contracts import require


def validate(entry):
    if entry["maturity"] == "guidance":
        require(entry["archive_state"] == "present" and
                [f["path"] for f in entry["files"]] == ["body.md"],
                "engineering guidance requires only body.md")


def validate_archive(root, entry):
    from ..admin_template import ORIGINALS, TEMPLATE, verify_registered

    if entry["id"] == TEMPLATE:
        require(entry["version"] in ORIGINALS, "unregistered template version")
        verify_registered(root, entry)
