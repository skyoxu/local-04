"""Visual reference media and feedback checks, ADR-0033 sections 1 and 5b."""
import re
from struct import unpack
from zlib import crc32, decompressobj, error as ZlibError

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
    if not source.get("url") and entry["archive_state"] == "present":
        require(source.get("path") in {m["path"] for m in media}, "unknown local illustration")
        require(source["revision"] == files[source["path"]], "local illustration digest mismatch")


def png_dimensions(data):
    require(len(data) >= 45 and data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"), "invalid PNG header")
    offset = 8
    width, height, depth, color, compression, method, interlace = unpack(">IIBBBBB", data[16:29])
    require(depth == 8 and color in (0, 2, 4, 6) and not (compression or method or interlace),
            "expected noninterlaced 8-bit grayscale, RGB or RGBA PNG")
    stride = 1 + width * {0: 1, 2: 3, 4: 2, 6: 4}[color]
    expected = height * stride
    require(width and height and expected <= 67108864, "invalid or oversized PNG raster")
    payload = bytearray()
    while offset + 12 <= len(data):
        size = int.from_bytes(data[offset:offset + 4], "big")
        end = offset + 8 + size
        chunk = data[offset + 4:offset + 8]
        require(end + 4 <= len(data) and
                crc32(data[offset + 4:end]) == int.from_bytes(data[end:end + 4], "big"),
                "invalid PNG chunk")
        require(chunk in {b"IHDR", b"IDAT", b"IEND", b"PLTE"} or chunk[0] & 32,
                "unsupported critical PNG chunk")
        require(offset == 8 or chunk != b"IHDR", "duplicate PNG header")
        offset = end + 4
        if chunk == b"IDAT" and size:
            payload.extend(data[end - size:end])
        if chunk == b"IEND":
            require(payload and not size and offset == len(data), "invalid PNG data")
            stream = decompressobj()
            try:
                raster = stream.decompress(payload, expected + 1)
            except ZlibError as exc:
                raise ValueError("corrupt PNG raster") from exc
            require(stream.eof and not stream.unused_data and len(raster) == expected and
                    all(code <= 4 for code in raster[::stride]), "invalid PNG scanlines")
            return width, height
    raise ValueError("incomplete PNG")


def validate_archive(root, entry):
    if entry["archive_state"] == "present":
        for image in entry["details"]["media"]:
            path = checked(root, directory(entry) + "/" + image["path"])
            require(png_dimensions(path.read_bytes()) == (image["width"], image["height"]),
                    "PNG dimensions disagree with visual media")
