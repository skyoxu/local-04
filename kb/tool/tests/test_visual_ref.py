"""Inventory visual handoff and frozen verification, ADR-0033."""
from copy import deepcopy
from importlib import import_module
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .support import TOOL, cli, digest, read, write
else:
    from support import TOOL, cli, digest, read, write

from local_kb.admin_snapshot import snapshot, validate_root

ROOT = TOOL.parent
REF = "visual.inventory_full@0.1.0"
FOLDER = Path("visual-ref/visual.inventory_full/0.1.0")
SOURCE = ROOT / "entries" / FOLDER
PENDING = "\u5019\u9009\u53c2\u8003\uff0c\u5f53\u524d\u7248\u672c\u89c6\u89c9\u5f85\u9a8c\u8bc1"
plugin = import_module("local_kb.kinds.visual-ref")


class VisualTests(unittest.TestCase):
    def call(self, *args, root=ROOT):
        result = cli(*args, root=root)
        self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
        return json.loads(result.stdout)

    def test_uac_04_formal_visual_count_and_local_source(self):
        from local_kb.admin_stats import stats
        self.assertGreaterEqual(stats(validate_root(ROOT)[0])["counts"]["visual-ref"], 1)
        entry = read(SOURCE / "entry.json")
        entry["provenance"]["path"] = "absent.png"
        with self.assertRaisesRegex(ValueError, "unknown local"):
            plugin.validate(entry)

    def test_uac_04_follow_visual_ref(self):
        term = self.call("query", "--kind", "capability", "--text", "inventory.reject_full")
        ref = term["candidates"][0]["details"]["visual_ref"]
        self.assertEqual(ref, REF)
        opened = self.call("open", ref, "--snapshot", term["snapshot_id"])
        entry = opened["entry"]
        self.assertEqual(entry["visual_status"], PENDING)
        self.assertIn("Local 04", entry["provenance"]["source"])
        media = entry["details"]["media"][0]
        image = (ROOT / entry["path"] / media["path"]).read_bytes()
        self.assertEqual(plugin.png_dimensions(image), (1024, 576))
        self.assertEqual(digest(image), entry["provenance"]["revision"])
        query = self.call("query", "--kind", "visual-ref", "--text", ref.split("@")[0])
        self.assertEqual(query["candidates"][0]["visual_status"], PENDING)
        self.assertEqual(query["candidates"][0]["details"], entry["details"])

    def test_uac_12_required_feedback_and_media(self):
        entry = read(SOURCE / "entry.json")
        for key in ("trigger", "duration_ms", "intensity", "interrupt", "muted", "audio"):
            invalid = deepcopy(entry)
            del invalid["details"]["feedback"][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                plugin.validate(invalid)
        for key in ("resource_slots", "background", "perception_cues", "replacement_conditions",
                    "target_resolution", "media"):
            invalid = deepcopy(entry)
            del invalid["details"][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                plugin.validate(invalid)
        entry["details"]["media"][0]["width"] = 1
        with self.assertRaisesRegex(ValueError, "dimensions"):
            plugin.validate_archive(ROOT, entry)
        entry["details"]["media"][0]["path"] = "other.png"
        with self.assertRaisesRegex(ValueError, "unregistered"):
            plugin.validate(entry)

    def test_uac_12_reject_incomplete_capture_and_ignore_upstream(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(SOURCE, root / "entries" / FOLDER)
            path = root / "verifications" / FOLDER / "VR-20261212-01.json"
            vr = dict(schema="local-kb.verification.v1", engine_version="4.5.1", os="Windows",
                      run_mode="desktop-interactive", evidence_level="repo-verified", result="pass",
                      attachments=[], raw_log="kb/verify/check.log")
            for details in ({}, {"scene": "inventory"}, {"scene": "inventory", "state": "full"}):
                write(path, dict(vr, details=details))
                with self.subTest(details=details), self.assertRaisesRegex(ValueError, "visual"):
                    validate_root(root)
            image = shutil.copyfile(SOURCE / "reference.png", path.with_name("capture.png"))
            vr["attachments"] = [dict(path=image.name, sha256=digest(image.read_bytes()))]
            write(path, dict(vr, details=details))
            with self.assertRaisesRegex(ValueError, "reference"):
                validate_root(root)
            write(path, dict(vr, evidence_level="upstream-claim"))
            old = snapshot(root, "1")["snapshot_id"]
            self.assertEqual(self.call("open", REF, root=root)["entry"]["visual_status"], PENDING)

            # Independent synthetic evidence exists only in this private test catalog.
            from struct import pack
            from zlib import crc32
            def chunk(name, body):
                return pack(">I", len(body)) + name + body + pack(">I", crc32(name + body))

            from zlib import compress
            pixel = (bytes.fromhex("89504e470d0a1a0a") +
                     chunk(b"IHDR", pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) +
                     chunk(b"IDAT", compress(bytes(4))) + chunk(b"IEND", b""))
            image.with_name("isolated.png").write_bytes(pixel)
            write(path.with_name("VR-20261212-02.json"),
                  dict(vr, details={"scene": "test", "state": "black"},
                       attachments=[dict(path="isolated.png", sha256=digest(pixel))]))
            with self.assertRaisesRegex(ValueError, "captured version"):
                validate_root(root)
            bad = pixel[:33] + chunk(b"IDAT", b"damaged") + chunk(b"IEND", b"")
            with self.assertRaisesRegex(ValueError, "raster"):
                plugin.png_dimensions(bad)
            details = dict(scene="test", state="full", reference=REF,
                           entry_sha256=digest((SOURCE / "entry.json").read_bytes()))
            capture = path.with_name("VR-20261212-02.json")
            write(capture, dict(vr, details=details,
                                attachments=[dict(path="isolated.png", sha256=digest(pixel))]))
            with self.assertRaisesRegex(ValueError, "resolution"):
                validate_root(root)
            # A size-matched raster is only a synthetic validator fixture.
            pixels = (pixel[:8] + chunk(b"IHDR", pack(">IIBBBBB", 1024, 576, 8, 2, 0, 0, 0))
                      + chunk(b"IDAT", compress(bytes((1024 * 3 + 1) * 576))) + chunk(b"IEND", b""))
            image.with_name("isolated.png").write_bytes(pixels)
            write(capture, dict(vr, details=details,
                                attachments=[dict(path="isolated.png", sha256=digest(pixels))]))
            snapshot(root, "2")
            self.assertNotIn("visual_status", self.call("open", REF, root=root)["entry"])
            pinned = self.call("open", REF, "--snapshot", old, root=root)["entry"]
            self.assertEqual(pinned["visual_status"], PENDING)
