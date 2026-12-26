"""Validate scoring and corpus boundaries without any archive dependency. ADR-0056."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from local_kb.contracts import digest, parse

ASSESSMENT = Path(__file__).resolve().parents[3]/"assessments/mechanic-coverage"
sys.path.insert(0, str(ASSESSMENT))
try:
    import design_holdout
    import gdi_audit
    import transfer
    from semantic_replay import predict
finally:
    sys.path.remove(str(ASSESSMENT))


class AssessmentTests(unittest.TestCase):
    def test_unknown_ground_truth_has_no_denominator(self):
        score = transfer.score(dict(loops=["melee"], guides=["rpg", "fighting"]),
                               dict(loops=[], guides=["fighting"]))
        self.assertEqual(score, dict(guide=True, first_guide=False, loop=None, first_loop=None))

    def test_all_inputs_and_links_frozen(self):
        raw = (ASSESSMENT/"gdi-review.json").read_bytes()
        self.assertEqual(digest(raw), gdi_audit.AUDIT)
        rows = parse(raw)
        self.assertEqual(len(set(row["id"] for row in rows)), 152)
        self.assertEqual(sum(len(row["loops"]) for row in rows), 43)
        labels = (ASSESSMENT/"design-holdout.json").read_bytes()
        self.assertEqual(digest(labels), design_holdout.PIN)
        items = parse(labels)["labels"]
        self.assertEqual(len(set(row["input"] for row in items)), 51)
        self.assertEqual(sum(bool(row["loops"]) for row in items), 37)
        self.assertEqual(sum(bool(row["guides"]) for row in items), 41)
        self.assertTrue(all(set(row) == {"input", "source", "loops", "guides"} for row in items))

    def test_invalid_data_refused_before_prediction(self):
        with self.assertRaises(ValueError):
            design_holdout.population(b"invalid", [])
        with self.assertRaises(ValueError):
            predict({}, ["  "])
        with self.assertRaises(ValueError):
            gdi_audit.checked([])

    def test_only_anonymous_text_and_projection_reach_worker(self):
        baseline, candidate = gdi_audit.readers()
        self.assertEqual(baseline["items"], candidate["items"])
        self.assertFalse(set(candidate) & {"cases", "labels", "outputs", "review", "gdi"})
        with patch("semantic_replay.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stderr = b""
            run.return_value.stdout = b'[{"h2_eligible": false}]'
            predict(candidate, ["one turn"])
            args = parse(run.call_args.kwargs["input"])
            self.assertEqual(args, {"data": candidate, "texts": ["one turn"]})
