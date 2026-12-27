"""Version boundaries and ranking after releasing a false constraint. ADR-0064."""
import unittest

from local_kb.scope_reader import Reader
from local_kb.scope_source import scope


class TestReactivatedScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader(scope())

    def test_exclusion_inventory(self):
        for note in ("Excluded: items, trade, betting, online multiplayer, tutorial.",
                     "Not included: shop, furniture, online multiplayer.",
                     "\u4e0d\u5305\u542b\uff1a\u5546\u5e97\u3001\u5b58\u6863\u3001\u591a\u4eba\u8054\u673a\u3001\u6559\u7a0b\u3002",
                     "Excluded features: shops, custom roles, virtual reality."):
            out = self.reader.read("Take stones from a pile.\n"+note)
            self.assertEqual([],out["document"]["scope"]["current"],note)
            self.assertFalse({"network_authority","vr"} & set(out["gaps"]),note)

    def test_exclusion_stops(self):
        for note in ("Excluded: items, trade. Online multiplayer is available.",
                     "Excluded: items, trade, but online multiplayer is supported.",
                     "Excluded: items, trade, online multiplayer required.",
                     "\u4e0d\u5305\u542b\uff1a\u5546\u5e97\u3001\u5b58\u6863\u3002\u652f\u6301\u591a\u4eba\u8054\u673a\u3002",
                     "\u4e0d\u5305\u542b\uff1a\u5546\u5e97\u3001\u5b58\u6863\uff0c\u4f46\u652f\u6301\u591a\u4eba\u8054\u673a\u3002"):
            self.assertIn("network_authority",self.reader.read(note)["gaps"],note)

    def test_reopened_specific_genre(self):
        text = ("# Overview\nA match-3 puzzle game.\n"
                "Rewarding puzzle-solving experience.\n"
                "## Core Match-3 System\nScoring depends on matches.\n"
                "## Future vision\nVirtual reality.")
        for expand in (False,True):
            out = self.reader.read(text,expand)
            self.assertNotIn("vr",out["gaps"])
            self.assertEqual("cascade",out["loops"][0])
