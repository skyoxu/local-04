"""Offline GDD separation, ADR-0039 and the ADR-0037 fixed v1 boundary."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

GDD = Path(__file__).resolve().parents[2] / "gdd"
sys.path.insert(0, str(GDD))
try:
    from projection import SOURCES, fingerprint, project, export
    from read_view import canonical, digest, parse, run
finally:
    sys.path.pop(0)


def entry(key, source="ogm", parents=(), group=None, sha=None, access="reference"):
    return dict(key=key, source=source, task=key, group=group or key, revision="fixed",
                kind="material", title=key, summary="token", aliases=[key], locator=key,
                sha256=sha or digest(key.encode()), access=access, parents=list(parents))


def seal(rows):
    sources = {s: {"revision": "fixed", "notice_sha256": digest(b"license")} for s in SOURCES}
    splits = dict(train=[], dev=[], blind=[], regression=["held"])
    return dict(sources=sources, sources_sha256=fingerprint(sources), splits=splits,
                inventory_sha256=fingerprint(rows), splits_sha256=fingerprint(splits),
                history_reviewed=False, incomplete=False, snapshot_id="pinned", catalog_version="catalog")


def exclusions(lock, **kw):
    data = dict(schema="local-gdd.exclusions.v1", blind=[], tasks=[], sources=["a2z"], samples=[],
                purpose="drill", **{k: lock[k] for k in ("snapshot_id", "inventory_sha256", "splits_sha256")})
    data.update(kw)
    return data


class GDDViews(unittest.TestCase):
    def setUp(self):
        self.rows = [
            entry("held", "a2z"), entry("alias", "glb", group="held"),
            entry("mirror", "glb", sha=digest(b"held")), entry("summary", "glb", ["mirror"]),
            entry("translation", "glb", ["summary"]), entry("mixed", "glb", ["translation", "allowed"]),
            entry("allowed"), entry("answers", "a2z", access="scoring"),
            entry("from-answer", "glb", ["answers"]),
            entry("copy", "glb", sha=digest(b"answers")),
        ]
        self.lock = seal(self.rows)
        self.policy = exclusions(self.lock)

    def test_source_task_and_duplicate_then_transitive_exclusion(self):
        for policy in (self.policy, exclusions(self.lock, sources=[], tasks=["held"]),
                       exclusions(self.lock, sources=[], samples=["alias"])):
            selected, _ = project(self.rows, self.lock, "evaluation", policy)
            self.assertEqual(["allowed"], [r["key"] for r in selected])
        selected, _ = project(self.rows, self.lock, "author")
        self.assertNotIn(b"answer", canonical(selected))
        self.assertNotIn("copy", [row["key"] for row in selected])
        grading, _ = project(self.rows, self.lock, "scoring")
        self.assertEqual(["answers"], [r["key"] for r in grading])

    def test_exclusion_precedes_scoring_and_limit(self):
        visible, _ = project(self.rows, self.lock, "evaluation", self.policy)
        from read_view import query
        result = query(dict(mode="evaluation", rows=visible), {"text": "token", "limit": 1})
        self.assertEqual(("hit", 1, False), (result["status"], result["searched"], result["truncated"]))
        self.assertEqual("allowed", result["candidates"][0]["key"])
        self.assertNotIn(b"held", canonical(result))

    def test_invalid_or_unproven_filter_rejected(self):
        for change in ({"sources": []}, {"purpose": "independent"}, {"inventory_sha256": "stale"},
                       {"blind": ["held"]}, {"samples": ["ghost"]}, {"unknown": 1},
                       {"tasks": ["ghost"]}, {"snapshot_id": "history"}, {"splits_sha256": "old"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                project(self.rows, self.lock, "evaluation", dict(self.policy, **change))
        with self.assertRaises(ValueError):
            project(self.rows, self.lock, "evaluation")
        for change in ({"source": "unknown"}, {"parents": ["missing"]},
                       {"parents": ["held"]}, {"revision": "new"}):
            rows = deepcopy(self.rows)
            rows[0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                project(rows, seal(rows), "evaluation", self.policy)

    def test_known_history_stays_out_of_blind_and_pending_does_not_run(self):
        lock = deepcopy(self.lock)
        lock["splits"]["blind"] = ["held"]
        lock["history_reviewed"] = True
        lock["splits_sha256"] = fingerprint(lock["splits"])
        policy = exclusions(lock, purpose="independent", blind=["held"], sources=[])
        with self.assertRaises(ValueError):
            project(self.rows, lock, "evaluation", policy)
        lock["splits"]["regression"] = []
        lock["splits_sha256"] = fingerprint(lock["splits"])
        policy = exclusions(lock, purpose="independent", blind=["held"], sources=[])
        visible, _ = project(self.rows, lock, "evaluation", policy)
        self.assertEqual(["allowed"], [r["key"] for r in visible])
        lock["incomplete"] = True
        with self.assertRaises(ValueError):
            project(self.rows, lock, "evaluation", policy)

    def test_offline_bundle_pins_and_fail_closed(self):
        with TemporaryDirectory() as temp:
            base = Path(temp)
            folder = base / "vault"
            (folder / "objects").mkdir(parents=True)
            (folder / "licenses").mkdir()
            (folder / "licenses/ogm").write_bytes(b"license")
            (folder / "inventory.json").write_bytes(canonical(self.rows))
            (folder / "lock.json").write_bytes(canonical(self.lock))
            path = base / "policy.json"
            path.write_bytes(canonical(self.policy))
            output = base / "clean"
            params = folder, "evaluation", output, fingerprint(self.lock), path
            with self.assertRaises(ValueError):
                export(*params, "bad")
            with self.assertRaises(FileNotFoundError):
                export(*params, fingerprint(self.policy))
            self.assertFalse(output.exists())
            sha = digest(b"allowed")
            (folder / "objects" / sha).write_bytes(b"allowed")
            info = export(*params, fingerprint(self.policy))
            self.assertEqual({sha}, {p.name for p in (output / "objects").iterdir()})
            self.check_view(output, info)

    def check_view(self, output, info):
        request = dict(schema="local-gdd.request.v1", id="1", mode="evaluation", snapshot_id="pinned",
                       filter_sha256=info["filter_sha256"], command="open", key="allowed")

        def expect(status, code, **changes):
            body = dict(request, **changes)
            if body["command"] == "batch":
                del body["key"]
            obj, actual = run(output, info["view_sha256"], "evaluation", canonical(body))
            self.assertEqual((status, code), (obj["status"], actual))
            return obj

        expect("ok", 0)
        expect("id_missing", 4, key="held")
        expect("isolation_failed", 6, mode="author")
        expect("isolation_failed", 6, filter_sha256="wrong", command="batch", items=[])
        expect("snapshot_missing", 3, snapshot_id="different")
        expect("invalid_request", 2, extra="invalid")
        obj = expect("batch", 0, command="batch", items=[{"id": "valid", "command": "query",
                     "text": "token"}, {"id": "invalid", "command": "open"}])
        self.assertEqual(["hit", "invalid_request"], [item["status"] for item in obj["items"]])
        body = output / "objects" / digest(b"allowed")
        body.write_bytes(b"wrong")
        expect("snapshot_corrupt", 3)
        body.unlink()
        expect("unavailable", 4)
        (output / "view.json").write_bytes(b"{}")
        expect("snapshot_corrupt", 3)
        (output / "view.json").unlink()
        expect("no_catalog", 3)

    def test_frozen_inventory_balance_and_no_new_capabilities(self):
        frozen = GDD / "frozen"
        pins = parse((frozen / "retrieval.json").read_bytes())
        data = (frozen / "records.jsonl").read_bytes()
        self.assertEqual(digest(data), pins["records_sha256"])
        rows = [json.loads(x) for x in data.splitlines()]
        lock = parse((frozen / "lock.json").read_bytes())
        self.assertEqual(fingerprint(lock), pins["lock_sha256"])
        self.assertEqual(set(lock["counts"]), SOURCES)
        self.assertEqual(len(lock["splits"]["regression"]), 100)
        self.assertFalse(lock["splits"]["blind"])
        for source, counts in lock["counts"].items():
            records = [r for r in rows if r["source"] == source and r["kind"] == "material"
                       and r["locator"] != "@context"]
            self.assertEqual(len(records), counts["total"])
            for state in ("searchable", "locator", "duplicate", "unfinished"):
                self.assertEqual(sum(r["status"] == state for r in records), counts[state])
        caps = [r for r in rows if r["kind"] == "capability"]
        self.assertEqual(len(caps), 6)
        policy = (frozen / "exclude-bin-bit.json").read_bytes()
        self.assertEqual(digest(policy), pins["policy_sha256"])

    def test_result_and_exclusion_examples(self):
        if __package__:
            from .support import validate
        else:
            from support import validate
        contracts = GDD / "contracts"
        result = parse((contracts / "result.v1.schema.json").read_bytes())
        policy = parse((contracts / "exclusions.v1.schema.json").read_bytes())
        spec = parse((contracts / "request.v1.schema.json").read_bytes())
        validate(parse((GDD / "frozen/exclude-bin-bit.json").read_bytes()), policy)
        for mode in ("author", "evaluation"):
            response = parse((GDD / "examples" / (mode + "-expected.json")).read_bytes())
            req = parse((GDD / "examples" / (mode + "-request.json")).read_bytes())
            validate(req, spec["oneOf"][2])
            validate(dict(response, elapsed_us=0), result)
            self.assertEqual(response["filter_sha256"], req["filter_sha256"])
            self.assertTrue(response["items"][1]["truncated"])
            self.assertEqual("multiple", response["items"][1]["status"])

    def test_no_guess_from_related_alias(self):
        from read_view import query
        row = entry("example")
        row.update(example_text="exact phrase", relation="equivalent", aliases=["exact phrase", "other"])
        view = dict(rows=[row], mode="author")
        exact = query(view, dict(text="exact phrase"))
        other = query(view, dict(text="other"))
        self.assertEqual(exact["candidates"][0]["comparison"], "equivalent")
        self.assertNotEqual(other["candidates"][0]["comparison"], "equivalent")
