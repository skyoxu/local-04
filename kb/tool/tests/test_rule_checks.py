"""Adversarial cases for the local rule experiments. ADR-0040/0043/0044/0045."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v224"))
from behavior224 import compare, disjoint
from evidence223 import prepare, combine
from atoms222 import features, atoms


def voting(text, lines):
    rows = prepare(text, "en")[0]
    parts = [dict(line=n, final=["x"], routes=[dict(dense=["x"], lexical=[])]) for n in lines]
    return combine(parts, rows, text, "independent")[0]


class BoundaryTests(unittest.TestCase):
    def test_strict_endpoint_containment_both_orders(self):
        for a, b, value in [("=5", "<10", False), (">3", "=5", False), ("<10", "=10", True),
                            (">10", "=10", True), ("=2", "!=2", True), ("=1", "!=2", False),
                            ("!=2", "<2", False), (">=5%", "<5%", True)]:
            with self.subTest(a=a, b=b):
                self.assertIs(value, disjoint(a, b))
                self.assertIs(value, disjoint(b, a))

    def test_guard_binding_on_equal_and_not_equal(self):
        for op in ("!=", "\u2260"):
            q = "If energy " + op + " 5 player gains health"
            self.assertIn("condition/!=5", features(atoms(q)))
            self.assertEqual(["condition"], compare(q, "If energy == 5 player gains health")["conflicts"])
            self.assertEqual([], compare(q, "If speed == 5 player gains health")["conflicts"])

    def test_opposite_near_duplicates_remain_independent(self):
        q = "If energy != 5 the player gains health after every turn while running at full speed"
        actual = voting(q + "\n" + q.replace("!=", "=="), [1, 2])
        self.assertEqual([1, 2], actual["lines"])

    def test_recipient_binding(self):
        for a, b, c in [("Player cannot attack allies", "Player attacks enemies", "Player attacks allies"),
                        ("\u73a9\u5bb6\u4e0d\u80fd\u653b\u51fb\u961f\u53cb", "\u73a9\u5bb6\u653b\u51fb\u654c\u4eba", "\u73a9\u5bb6\u653b\u51fb\u961f\u53cb")]:
            self.assertEqual([], compare(a, b)["conflicts"])
            self.assertEqual(["polarity"], compare(a, c)["conflicts"])
        self.assertEqual([], compare("Player cannot attack towers", "Player attacks enemies")["conflicts"])

    def test_continuation_does_not_gain_extra_votes(self):
        text = "Player gains health\nThen player recovers health every turn\nThen player heals health"
        self.assertEqual([1], voting(text, [1, 2, 3])["lines"])
        self.assertEqual([1], voting(text, [1, 3])["lines"])

    def test_omitted_repeat_is_not_budget(self):
        text = "Player gains energy\nPLAYER GAINS ENERGY!\nEnemy gains energy"
        rows, plans, _, audit = prepare(text, "en")
        for key in ("diverse", "supplement"):
            self.assertEqual("duplicate", plans[key][1][1])
            self.assertEqual([dict(line=2, reason="duplicate")], audit["overlap"][key]["scan_only"])

    def test_growth_bounded_by_original_budget(self):
        text = "\n".join("Players gain energy above " + str(i) for i in range(25))
        _, plans, _, _ = prepare(text, "en")
        for step in ("line", "diverse", "supplement"):
            self.assertEqual(24, len(plans[step][0]))
            self.assertEqual(1, plans[step][1].count("budget"))

    def test_comparator_is_not_markup_or_negative(self):
        for term in ("at least", "no less than", ">=", "\u2265"):
            signals = features(atoms("If energy " + term + " 5 player gains health"))
            self.assertIn("condition/>=5", signals)
            self.assertNotIn("negative/no", signals)

    def test_progressive_aspect_is_not_negation(self):
        self.assertNotIn("negative/no", features(atoms("\u80fd\u91cf\u4e0d\u65ad\u6d88\u8017")))
        self.assertEqual([], compare("\u80fd\u91cf\u4e0d\u65ad\u6d88\u8017", "\u80fd\u91cf\u6301\u7eed\u6d88\u8017")["conflicts"])
        self.assertIn("negative/no", features(atoms("\u80fd\u91cf\u4e0d\u6d88\u8017")))

    def test_transition_is_not_a_repeat(self):
        sample = "Player gains 5 health\nThen player loses 10 health"
        self.assertEqual([1, 2], voting(sample, [1, 2])["lines"])
        self.assertEqual([1, 2], voting(sample.replace("loses", "gains"), [1, 2])["lines"])

    def test_structure_breaks_a_real_tie(self):
        sample = "Player jumps\n- Enemy gains health"
        rows, _, _, _ = prepare(sample, "en")
        parts = [dict(line=n, final=keys, routes=[dict(dense=keys, lexical=[])])
                 for n, keys in enumerate((["x", "y"], ["y", "x"]), 1)]
        self.assertEqual("x", combine(parts, rows, sample, "independent")[0]["id"])
        self.assertEqual("y", combine(parts, rows, sample, "structure")[0]["id"])

    def test_actor_and_effect_changes_block_chaining(self):
        text = "Player gains health\nThen enemy recovers health\nThen enemy loses health"
        rows, _, _, _ = prepare(text, "en")
        self.assertIsNone(rows[1]["link"])
        self.assertIsNone(rows[2]["link"])

    def test_distinguish_only_with_a_resolved_condition(self):
        q = "Player gains energy if health > 3"
        self.assertFalse(compare(q, "Player gains energy if health > 1")["conflicts"])
        self.assertFalse(compare(q, "Player gains energy if health < 10")["conflicts"])

    def test_no_positive_cross_clause_or_contrast(self):
        cases = [
            ("Player gains health", "Player gains energy. Enemy loses health."),
            ("\u73a9\u5bb6\u6062\u590d\u751f\u547d", "\u73a9\u5bb6\u6062\u590d\u80fd\u91cf\u3002\u654c\u4eba\u5931\u53bb\u751f\u547d\u3002"),
            ("Player attacks enemies", "Player attacks allies but never attacks enemies"),
            ("Player cannot attack allies", "Player attacks enemies"),
        ]
        for a, b in cases:
            with self.subTest(x=a, y=b):
                self.assertEqual(0, compare(a, b)["adjustment"])
                self.assertGreater(compare(a, a)["adjustment"], 0)

    def test_bound_synonym_is_one_vote_but_conditions_are_not(self):
        text = ("Player recovers 5 health\nPlayer restores 5 health\n"
                "Player restores 5 health at dawn\nPlayer restores 5 health at dusk")
        self.assertEqual([1, 3, 4], voting(text, [1, 2, 3, 4])["lines"])
        rows, plans, _, _ = prepare(text, "en")
        self.assertEqual("duplicate", plans["diverse"][1][1])
        self.assertEqual([1, 3, 4], [r["line"] for r in plans["supplement"][0]])
        text = "\u73a9\u5bb6\u6062\u590d5\u751f\u547d\n\u73a9\u5bb6\u589e\u52a05\u751f\u547d\n\u73a9\u5bb6\u589e\u52a06\u751f\u547d"
        self.assertEqual("duplicate", prepare(text, "zh")[1]["diverse"][1][1])
        self.assertEqual("selected", prepare(text, "zh")[1]["diverse"][1][2])

    def test_changed_body_or_exit_invalidates_seal(self):
        import tempfile
        from verify224 import check_files, artifact
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            body, stamp = folder / "a.jsonl", folder / "a.exit"
            body.write_bytes(b"sealed")
            stamp.write_bytes(b"receipt")
            expected = {"a": dict(body=artifact(body), exit=artifact(stamp))}
            check_files(folder, expected)
            for path in (stamp, body):
                old = path.read_bytes()
                path.write_bytes(b"modified")
                with self.assertRaisesRegex(ValueError, "trial files changed"):
                    check_files(folder, expected)
                path.write_bytes(old)

    def test_continuation_follows_a_duplicated_middle(self):
        text = "Player gains health\nPlayer gains health\nThen player gains health every turn"
        self.assertEqual([1], voting(text, [1, 3])["lines"])
        self.assertEqual([1], voting(text, [1, 2, 3])["lines"])

    def test_independent_transition_between_action_and_effect(self):
        text = "Player draws cards\nThen player loses cards"
        self.assertEqual([1, 2], voting(text, [1, 2])["lines"])

    def test_event_side_is_material(self):
        q = "Before each combat round the player restores 5 health"
        self.assertEqual([1, 2], voting(q + "\n" + q.replace("Before", "After"), [1, 2])["lines"])

    def test_unparsed_attack_object_is_inconclusive(self):
        self.assertEqual([], compare("\u73a9\u5bb6\u4e0d\u80fd\u653b\u51fb\u5efa\u7b51", "\u8fd1\u6218\u653b\u51fb\u3002\u8fd1\u6218\u89d2\u8272\u9760\u8fd1\u654c\u4eba\u65f6\u9020\u6210\u4f24\u5bb3\u3002")["conflicts"])
        self.assertEqual([], compare("Players cannot attack buildings", "Attack")["conflicts"])
        self.assertEqual(["polarity"], compare("Player cannot jump", "Player jumps")["conflicts"])

    def test_omitted_argument_cannot_bridge_different_amounts(self):
        text = "Player gains 10 health\nThen player gains health\nThen player gains 20 health"
        self.assertEqual([1, 3], voting(text, [1, 3])["lines"])

    def test_partial_binding_cannot_veto_a_possible_match(self):
        rule = "\u73a9\u5bb6\u4e0d\u80fd\u79fb\u52a8"
        self.assertFalse(compare("\u73a9\u5bb6\u53ef\u4ee5\u79fb\u52a8\u3002\u73a9\u5bb6\u4e0d\u80fd\u79fb\u52a8\u6216\u653b\u51fb\u3002", rule)["conflicts"])
        self.assertFalse(compare("\u73a9\u5bb6\u53ef\u4ee5\u79fb\u52a8\u955c\u5934\u3002", rule)["conflicts"])
        self.assertEqual(["polarity"], compare("\u73a9\u5bb6\u53ef\u4ee5\u79fb\u52a8", rule)["conflicts"])

    def test_broad_category_does_not_merge_distinct_actions(self):
        text = "Player unlocks cards\nPlayer activates cards"
        _, plans, _, _ = prepare(text, "en")
        self.assertEqual(["selected", "selected"], plans["diverse"][1])
        self.assertEqual([1, 2], voting(text, [1, 2])["lines"])

    def test_nominal_title_is_not_an_explicit_predicate(self):
        self.assertEqual([], compare("Player cannot block",
                                     "Sliding Block. Move blocks to open paths.")["conflicts"])

    def test_different_explicit_frequency_remains_independent(self):
        text = "Player gains health every turn\nThen player gains health every battle"
        self.assertIsNone(prepare(text, "en")[0][-1]["link"])
        self.assertEqual([1, 2], voting(text, [1, 2])["lines"])
        text = "\u73a9\u5bb6\u6bcf\u56de\u5408\u6062\u590d\u751f\u547d\n\u7136\u540e\u73a9\u5bb6\u6bcf\u573a\u6218\u6597\u6062\u590d\u751f\u547d"
        self.assertIsNone(prepare(text, "zh")[0][-1]["link"])

    def test_reserved_position_does_not_prove_a_swap(self):
        text = "\n".join("When player attacks enemy loses health if energy < " + str(i)
                         for i in range(23)) + "\nPlayers draw cards"
        _, plans, _, audit = prepare(text, "en")
        self.assertEqual(plans["diverse"], plans["supplement"])
        self.assertEqual([], audit["added"])
        self.assertEqual([], audit["removed"])

    def test_empty_middle_cannot_bridge_incompatible_cadence(self):
        rows = prepare("Player gains health every turn\nThen player gains health\n"
                       "Then player gains health every battle", "en")[0]
        self.assertEqual(1, rows[1]["link"])
        self.assertIsNone(rows[-1]["link"])

    def test_ordered_marker_does_not_change_behavior(self):
        text = "1. Player gains 5 health\n2. Player gains 5 health\n3. Player gains 6 health"
        rows, plans, _, _ = prepare(text, "en")
        self.assertEqual([1, 3], [r["line"] for r in plans["supplement"][0]])
        self.assertEqual([1, 3], voting(text, [1, 2, 3])["lines"])
        self.assertEqual("2. Player gains 5 health", text[rows[1]["start"]:rows[1]["end"]])

    def test_unbound_nominal_action_is_not_permission(self):
        for a, b in [("Player cannot jump", "Double Jump"), ("Player never moves", "Move"),
                     ("\u73a9\u5bb6\u4e0d\u80fd\u8df3\u8dc3", "\u8fde\u7eed\u8df3\u8dc3")]:
            self.assertEqual(0, compare(a, b)["adjustment"])
        self.assertEqual(["polarity"], compare("Player cannot jump", "Player jumps")["conflicts"])

    def test_condition_subject_is_not_a_recipient(self):
        for query, definition in [
                ("Player cannot attack towers when enemies approach", "Player attacks enemies"),
                ("Player never attacks objects if allies exist", "Player attacks allies"),
                ("\u73a9\u5bb6\u4e0d\u80fd\u653b\u51fb\u5efa\u7b51\u5f53\u654c\u4eba\u9760\u8fd1", "\u73a9\u5bb6\u653b\u51fb\u654c\u4eba")]:
            self.assertEqual(0, compare(query, definition)["adjustment"])
        self.assertEqual(["polarity"], compare("Player never attacks allies when enemies approach",
                                               "Player attacks allies")["conflicts"])

    def test_qualifiers_survive_continuation(self):
        for left, right in [("at dawn", "at dusk"), ("inside the gate", "outside the gate")]:
            text = f"Player gains health {left}\nThen player gains health {right}"
            self.assertEqual([1, 2], voting(text, [1, 2])["lines"])
        self.assertEqual([1], voting("Player gains health at dawn\nThen player gains health at dawn",
                                     [1, 2])["lines"])

    def test_unit_is_part_of_the_quantity(self):
        for suffix in ["\uff05", "%", " %"]:
            text = f"\u73a9\u5bb6\u6062\u590d10\u751f\u547d\n\u7136\u540e\u73a9\u5bb6\u6062\u590d10{suffix}\u751f\u547d"
            self.assertIsNone(prepare(text, "zh")[0][1]["link"])
        text = "\u73a9\u5bb6\u6062\u590d10%\u751f\u547d\n\u7136\u540e\u73a9\u5bb6\u6062\u590d10\uff05\u751f\u547d"
        self.assertEqual(1, prepare(text, "zh")[0][1]["link"])

    def test_implied_cadence_is_part_of_duplicate_identity(self):
        text = ("Player gains health every turn\nThen player gains health\n"
                "Player gains health every battle\nThen player gains health\n"
                "Then player gains health every battle")
        rows = prepare(text, "en")[0]
        self.assertEqual([1, 1, 3, 3, 3], [row["root"] for row in rows])
        self.assertEqual([2, 4], voting(text, [2, 4])["lines"])
        self.assertEqual([1, 3], voting(text, [1, 2, 3, 4, 5])["lines"])
