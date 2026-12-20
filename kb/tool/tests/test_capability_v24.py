"""Control tests for isolated evidence and continuation. ADR-0044."""
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2] / "capabilities/v24"


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    result = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {path.stem: result}):
        spec.loader.exec_module(result)
    return result


with patch.dict(sys.modules, senses=module(ROOT.parent / "v23/senses.py")):
    evidence = module(ROOT / "evidence.py")


def effects(text, cross=True):
    return {item.name: item for item in evidence.observations(text, cross)}


class BoundedEvidence(unittest.TestCase):
    def test_frozen_controls(self):
        raw = (ROOT / "controls.psv").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), "4f3df97e456962073bc33302a93a18c1ade38723951cf6d8c308f7b670c6c92b")
        self.assertEqual(len(raw.splitlines()), 67)

    def test_dose_and_cadence(self):
        answer = effects("Acid drains 6 hit points per turn.")
        self.assertEqual(answer["definition.o:damage_over_time"].strength, "strong")
        self.assertNotIn("definition.o:health", answer)

    def test_health_is_not_periodicity(self):
        answer = effects("Contact costs the player 1 HP once.")
        self.assertEqual(answer["definition.o:health"].strength, "reference")
        self.assertNotIn("definition.o:damage_over_time", answer)

    def test_same_effect(self):
        text = "Toxin damages the guard.\nThis effect repeats every 250 ms."
        fact = effects(text)["definition.o:damage_over_time"]
        self.assertEqual(fact.lines, (1, 2))
        self.assertIn("every 250 ms", fact.signals)
        self.assertTrue(fact.proof()["candidate_only"])

    def test_barriers(self):
        first = "Toxin damages a guard.\n"
        for tail in ("\nThis effect ticks every second.", "This effect ticks every second to another party.",
                     "The enemy acts every second.", "In town this effect ticks every second.",
                     "This effect never ticks every second.", "This effect heals every second.",
                     "This effect ticks every second except at night.", "This effect blinks once every second.",
                     "The same guard earns points every turn."):
            with self.subTest(tail=tail):
                self.assertNotIn("definition.o:damage_over_time", effects(first + tail))

    def test_subject_switch(self):
        text = "The player loses HP and the enemy heals every second."
        self.assertNotIn("definition.o:damage_over_time", effects(text))

    def test_explicit_recovery_restriction(self):
        text = "The weapon cannot fire again for three seconds."
        self.assertIn("definition.o:cooldown_time", effects(text))

    def test_protection_and_enemy_actions(self):
        for text in ("Enemy arrows harm a teammate.", "Armor reduces damage from shots for teammates."):
            self.assertNotIn("definition.o:friendly_fire", effects(text))
        self.assertIn("definition.o:friendly_fire", effects("Our attacks hurt teammates."))

    def test_profile(self):
        text = "目标中毒后每秒损失三点生命。"
        self.assertFalse(effects(text, False))
        self.assertIn("definition.o:damage_over_time", effects(text))

    def test_no_inference_from_direction(self):
        self.assertNotIn("definition.o:gravity", effects("The arrow faces the center."))
        weak = effects("An inward force pulls the player toward the center.")
        self.assertEqual(weak["definition.o:gravity"].strength, "reference")

    def test_numbered_actor(self):
        first = "Guard 71 suffers poison damage.\n"
        tail = "Guard 71 repeats this loss every turn."
        self.assertEqual(effects(first + tail)["definition.o:damage_over_time"].lines, (1, 2))
        self.assertNotIn("definition.o:damage_over_time", effects(first + tail.replace("71", "72")))

    def test_resource_role(self):
        self.assertIn("definition.o:reload", effects("Insert ammo into the magazine."))
        self.assertIn("definition.o:oxygen", effects("Oxygen drains underwater."))
        self.assertNotIn("definition.o:oxygen", effects("An oxygen icon is shown underwater."))
        self.assertIn("definition.o:durability", effects("The sword loses durability on each hit."))
