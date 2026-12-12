"""Visual reference media and feedback checks, ADR-0033 sections 1 and 5b."""
import re
from struct import unpack
from zlib import crc32

from ..contracts import require
from ..paths import checked, directory


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def text_fields(details, fields):
    for key in fields:
        require(isinstance(details, dict) and filled(details.get(key)), f"visual requires {key}")


def validate(entry):
    require(entry.get("visual_verification_required"), "visual_verification_required must be true")
    details = entry["details"]
    text_fields(details, ("background", "scope", "replacement_conditions", "target_resolution"))
    require(re.fullmatch("[1-9][0-9]*x[1-9][0-9]*", details["target_resolution"]),
            "invalid visual target resolution")
    cues = details.get("perception_cues")
    require(isinstance(cues, list) and cues and all(map(filled, cues)), "missing perception cues")
    slots = details.get("resource_slots")
    require(isinstance(slots, dict) and slots and all(map(filled, slots)) and
            all(map(filled, slots.values())), "invalid visual resource slots")
    feedback = details.get("feedback")
    text_fields(feedback, ("trigger", "intensity", "interrupt", "muted", "audio"))
    duration = feedback.get("duration_ms")
    require(type(duration) is int and duration > 0, "invalid visual duration")
    media = details.get("media")
    require(isinstance(media, list) and media, "visual media required")
    files = {item["path"]: item["sha256"] for item in entry["files"]}
    for image in media:
        text_fields(image, ("path", "format", "sha256"))
        require(image["format"] == "PNG" and image["path"].lower().endswith(".png"),
                "expected PNG reference")
        require(all(type(image.get(k)) is int and image[k] > 0 for k in ("width", "height")),
                "invalid visual size")
        if entry["archive_state"] == "present":
            require(files.get(image["path"]) == image["sha256"], "unregistered visual media")
    source = entry["provenance"]
    if source.get("path") in files and not source.get("url"):
        require(source["revision"] == files[source["path"]], "local illustration digest mismatch")


def png_dimensions(data):
    require(data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"), "invalid PNG header")
    offset = 8
    payload = False
    while offset + 12 <= len(data):
        size = int.from_bytes(data[offset:offset + 4], "big")
        end = offset + 8 + size
        chunk = data[offset + 4:offset + 8]
        require(end + 4 <= len(data) and
                crc32(data[offset + 4:end]) == int.from_bytes(data[end:end + 4], "big"),
                "invalid PNG chunk")
        offset = end + 4
        if chunk == b"IDAT" and size:
            payload = True
        if chunk == b"IEND":
            require(payload and not size and offset == len(data), "invalid PNG data")
            return unpack(">II", data[16:24])
    raise ValueError("incomplete PNG")


def validate_archive(root, entry):
    if entry["archive_state"] == "present":
        for image in entry["details"]["media"]:
            path = checked(root, directory(entry) + "/" + image["path"])
            require(png_dimensions(path.read_bytes()) == (image["width"], image["height"]),
                    "PNG dimensions disagree with visual media")
