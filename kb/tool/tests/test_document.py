"""Full manuscript retrieval contracts. ADR-0059."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from .support import cli, parse
else:
    from support import cli, parse

from local_kb.document_source import document
from local_kb.document import Reader
from local_kb.pairing import proposal
from mechanic_infer import check


class DocumentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = document()
        cls.reader = Reader(cls.data)

    def infer(self, text, expanded=True):
        return self.reader.read(text, expanded)

    def test_tail_after_noise_and_unknown_key(self):
        text = ("# Story\n" + "A quiet village by the river.\n"*520
                + "## 4. Core Mechanics\nChoose a reply to change the ending.")
        result = self.infer(text)
        self.assertEqual(result["loops"][0], "branch_choice")
        trace = result["document"]["promoted"]["branch_choice"]
        self.assertGreater(trace["start"], 14000)
        for e in trace["evidence"]:
            self.assertEqual(e["term"],text[e["offset"]:e["offset"]+len(e["term"])])
        self.assertFalse(result["h2_eligible"])

    def test_chinese_and_markdown_offsets(self):
        text = ("# \u5267\u60c5\r\n\u6536\u96c6\u661f\u661f\u3002\r\n"*430 +
                "## 3. \u6838\u5fc3\u73a9\u6cd5\r\n\u6307\u9488\u81ea\u52a8\u6446\u52a8\uff0c\u70b9\u51fb\u6309\u94ae\u505c\u4e0b\u3002")
        out = self.infer(text)
        self.assertEqual(out["loops"][0], "timing")
        self.assertEqual(out["document"]["scanned"],len(text))

    def test_context_and_negation(self):
        for t in ["# Art Direction\nDraw a hero who fires arrows and jumps across platforms.",
                  "## Technical requirements\nRun the build. Rotate the tile in the icon.",
                  "## Story\nThe hero jumps across a gap and shoots a missile.",
                  "## Mechanics\n```text\nJump between platforms.\n```",
                  "## Rules\nDo not jump between platforms.",
                  "## Core loop\nThe characters never fire rockets."]:
            with self.subTest(text=t):
                self.assertFalse(self.infer(t)["loops"])

    def test_rerank_replaces_weak_full_list(self):
        t = ("Rhythm, memory and puzzles with geometry.\n"
             + "A quiet room with a shelf.\n"*95
             + "## Controls\nJump between platforms.\n## Core gameplay\nLeap over a gap.")
        out = self.infer(t)
        self.assertEqual(out["loops"][0], "platform_jump")
        self.assertEqual(len(out["document"]["prior_loops"]), 3)
        self.assertLessEqual(len(out["loops"]),3)
        self.assertEqual([s["root"] for s in out["suggestions"]],
                         [out["references"][n] for n in out["loops"]])
        self.assertTrue(out["retrieval"]["needs_clarification"])
        self.assertFalse(out["h2_eligible"])

    def test_conflict_and_ambiguity(self):
        t = ("## Controls\nUse virtual reality to aim.\n"+"More notes.\n"*190 +
             "## Rules\nJump over gaps between platforms.")
        a = self.infer(t)
        self.assertIn("vr",a["gaps"])
        self.assertFalse(a["pairings"])
        self.assertTrue(all(not s["settlement"] for s in a["suggestions"]))
        t = "## Core gameplay\nDefend against waves with free aim and a path network."
        a = self.infer(t)
        self.assertNotIn("waves",a["references"])
        self.assertFalse(a["pairings"])

    def test_legacy_review_boundary(self):
        t = "A solitary sentry watches the road. Escape its gaze."
        self.assertNotIn("pursuit",self.infer(t,False)["loops"])
        self.assertIn("pursuit",self.infer(t)["loops"])

    def test_new_cli_and_old_replay(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"test.md"
            p.write_text("## Controls\nJump over a gap.",encoding="utf-8")
            for edition in ("1.5.0","1.4.0"):
                q = cli("--edition",edition,"infer",str(p),root=None,script="mechanic_document.py")
                self.assertEqual(q.returncode,0,q.stderr)
                self.assertEqual(parse(q.stdout)["inference_version"],edition)
            p.write_bytes(b"a\x00b")
            self.assertNotEqual(cli("review",str(p),script="mechanic_document.py",root=None).returncode,0)

    def test_late_blockers_and_unset(self):
        t = "## Gameplay\nJump between platforms.\n"+"More text.\n"*900
        a = self.infer(t+"## Technical\nRequires networked multiplayer.")
        self.assertIn("network_authority",a["gaps"])
        self.assertEqual(a["status"],"partial")
        for draft in a["suggestions"]:
            for key in ("settlement","initialize","destroy"):
                self.assertFalse(draft[key])
        self.assertFalse(a["pairings"])
        late = "## Input\nNo jumping across gaps.\n"
        self.assertFalse(self.infer("## Art\n"+"Notes.\n"*1200+late)["loops"])

    def test_promoted_versions_and_evidence(self):
        t = "## Art\n"+"Notes.\n"*1200+"## Controls\nDefend against waves with free aim."
        a = self.infer(t)
        self.assertIn("waves",a["loops"])
        self.assertEqual(a["references"]["waves"],a["selected_variants"]["waves"])
        self.assertIn(a["references"]["waves"],a["conditions"])
        for item in a["suggestions"]:
            self.assertFalse(item["h2_eligible"])
            rebuilt = check(self.data,dict(members=item["members"]))
            self.assertEqual(rebuilt["status"],item["status"])
        for pair in a["pairings"]:
            self.assertEqual(proposal(self.data,pair["request"]),pair)

    def test_manifest_and_support(self):
        original = Path.read_bytes
        def drift(path):
            self.assertFalse({"artifacts","logs","assessments"} & set(path.parts))
            b = original(path)
            return b+b" " if path.name == "actions.json" else b
        with patch.object(Path,"read_bytes",drift):
            with self.assertRaises(ValueError):
                document()
        for text in ("## Gameplay\nGather coins to upgrade equipment.",
                     "## Rules\nCollect materials to craft items."):
            out = self.infer(text)
            self.assertTrue(all(self.data["items"][k]["role"] == "loop" for k in out["loops"]))

    def test_invalid_size_and_rescan(self):
        with self.assertRaises(ValueError):
            self.infer("x"*2_000_001)
        text = "## Player actions\nDefend against a wave of enemies."
        before = self.infer(text)
        self.infer("## Story\nDefend against a wave of enemies.")
        self.assertEqual(before,self.infer(text))

    def test_weak_overview_and_repeated_actions(self):
        t = ("## Overview\nRhythm, memory and puzzle.\n"
             + "Quiet.\n"*280+"## Gameplay Loop\nJump between platforms to score.\n"
             + "## Controls\nLeap over a gap.")
        self.assertEqual(self.infer(t)["loops"][0],"platform_jump")

    def test_tail_linked_evidence_stays_inside_one_paragraph(self):
        start = "## Technical\n"+"Implementation work.\n"*400+"## Rules\n"
        linked = "A solitary sentry watches the road. Escape its gaze."
        cross = start + linked
        a = self.infer(cross)
        self.assertIn("pursuit",a["loops"])
        self.assertNotIn("pursuit",self.infer(cross,False)["loops"])
        self.assertNotIn("pursuit",self.infer(cross.replace(". Escape",".\n\nEscape"))["loops"])
        self.assertNotIn("pursuit",self.infer(cross.replace("Escape","Never escape"))["loops"])

    def test_intro_is_not_a_reserved_slot(self):
        text = ("## High Concept\nA puzzle with rhythm and memory.\n"
                + "Notes.\n"*420 + "## Core gameplay\nJump from ledge to ledge.\n"
                + "## Controls\nJump over a pit and land on the next platform.\n")
        self.assertIn("platform_jump",self.infer(text)["loops"])

    def test_technical_and_narrative_titles_do_not_contaminate_rules(self):
        note = "## Art\nDecorate the menu with bullets.\n## Rules\n"
        text = note + "Shoot arrows at a target.\n## Story\nA runner jumps across rooftops."
        out = self.infer(text)
        self.assertIn("projectile",out["loops"])
        self.assertNotIn("platform_jump",out["loops"])
        self.assertTrue(out["document"]["suppressed_chars"])
