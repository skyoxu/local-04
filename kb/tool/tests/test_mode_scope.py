"""Mixed and deferred hard requirements. ADR-0064."""
import unittest

from local_kb.scope_reader import Reader
from local_kb.scope_source import scope


class TestModeScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(scope())

    def test_mixed_modes(self):
        text = ("# Gameplay\n## Single-player mode\nPlayers aim and shoot bullets at targets.\n"
                "## Online multiplayer\nPlayers type words to destroy falling letters.\n")
        for expand in (False,True):
            out = self.reader.read(text,expand)
            self.assertEqual("offline",out["document"]["scope"]["view"])
            self.assertIn("network_authority",out["gaps"])
            self.assertIn("projectile",out["loops"])
            self.assertNotIn("typing",out["loops"])
            self.assertFalse(out["pairings"] or out.get("hybrid",{}).get("added"))
            for s in out["suggestions"]:
                self.assertFalse(s["settlement"] or s["initialize"] or s["destroy"])

    def test_pure_online(self):
        for title in ("# Online multiplayer","\u591a\u4eba\u8054\u673a\u4e92\u52a8","\u591a\u4eba\u5728\u7ebf\uff0c\u5fc5\u987b\u8054\u673a"):
            out = self.reader.read(title+"\n| M1 \u5355\u673a\u50cf\u7d20\u7248 | \u5f00\u53d1\u9636\u6bb5 |")
            self.assertIn("network_authority",out["gaps"])
            self.assertEqual("whole",out["document"]["scope"]["view"])

    def test_roadmap(self):
        for fragment in ("## Future vision\n### Goals\nVirtual reality and netcode",
                         "Optional online multiplayer","Online multiplayer (future release)",
                         "## \u8fdc\u671f\u529f\u80fd\n### \u591a\u4eba\u8054\u673a\n\u8054\u673a\u540c\u6b65","| \u591a\u4eba\u8054\u673a\uff08\u5408\u4f5c\uff09 | \u8fdc\u671f |",
                         "\u672c\u671f\u4e0d\u652f\u6301\u591a\u4eba\u8054\u673a","No online multiplayer"):
            out = self.reader.read("# Core gameplay\nJump over platforms.\n"+fragment)
            self.assertFalse({"vr","network_authority"} & set(out["gaps"]),fragment)

    def test_current_overrides(self):
        for fragment in ("## Future plans\nNetcode\n## Current mode\nOnline multiplayer",
                         "Optional cosmetics, online multiplayer required",
                         "Optional online multiplayer. Network authority is required.",
                         "\u8fdc\u671f\u89c4\u5212\uff0c\u5f53\u524d\u7248\u672c\u5fc5\u987b\u591a\u4eba\u8054\u673a","\u591a\u4eba\u8054\u673a\u5fc5\u9700\uff0c\u53ef\u9009\u76ae\u80a4"):
            out = self.reader.read(fragment)
            self.assertIn("network_authority",out["gaps"],fragment)

    def test_negated_mode_and_explicit_present(self):
        for local in ("No offline mode","\u4e0d\u652f\u6301\u5355\u673a\u6a21\u5f0f","Single-player mode is unavailable"):
            out = self.reader.read("Online multiplayer required. "+local)
            self.assertEqual("whole",out["document"]["scope"]["view"])
        for absent in ("Current version does not support online multiplayer",
                       "\u5f53\u524d\u7248\u672c\u4e0d\u652f\u6301\u591a\u4eba\u8054\u673a","## Optional features\nOnline multiplayer"):
            out = self.reader.read("Core gameplay\n"+absent)
            self.assertNotIn("network_authority",out["gaps"])

    def test_timeline_and_offset(self):
        text = ("\u5355\u673a\u6e38\u620f\uff0c\u5f53\u524d\u53ef\u7528\u3002\r\n\u4fbf\u4e8e\u590d\u73b0\u4e0e\u8054\u673a\u540c\u6b65\u3002\r\n"
                "- [ ] \u591a\u4eba\u8054\u673a\u7ec6\u5316\u8bbe\u8ba1\uff08\u8fdc\u671f\uff09\r\n\u6b63\u786e\u8f93\u5165\u76ee\u6807\u5b57\u7b26\u53ef\u4ee5\u5145\u80fd\u3002")
        out = self.reader.read(text)
        self.assertNotIn("network_authority",out["gaps"])
        for e in out["document"]["roles"]["matches"]["typing"]["evidence"]:
            self.assertTrue(text.startswith(e["term"],e["offset"]))
        self.assertIn("network_authority",self.reader.read(text+"\n\u5fc5\u987b\u652f\u6301\u591a\u4eba\u8054\u673a")["gaps"])

    def test_vr_keeps_precedence(self):
        out = self.reader.read("\u5355\u673a\u6a21\u5f0f\u53ef\u73a9\uff0c\u652f\u6301\u591a\u4eba\u8054\u673a\uff0c\u5fc5\u987b\u4f69\u6234\u5934\u663e\u3002")
        self.assertEqual(set(out["gaps"]) & {"vr","network_authority"},{"vr","network_authority"})
        self.assertEqual("whole",out["document"]["scope"]["view"])
