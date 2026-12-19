"""Capability v2 regression matrix (ADR-0039, ADR-0040). No vault needed for unit tests."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KB = Path(__file__).resolve().parents[2]
original_path = sys.path[:]
sys.path[:0] = [str(KB / "capabilities"), str(KB / "tool")]
try:
    import build as builder
    sys.path.insert(0, str(KB.parent))
    from kb.capabilities.smoke import verify_policy
    from derive import BIN, HAND, SPIRE, Graph, ref
    from layers import CASES, documents, presets
    from reader import REQUEST, Reader, canonical, digest, execute, fingerprint, parse, validate
    from local_kb.catalog import load_catalog
    from local_kb.kinds.capability import validate as validate_capability
finally:
    sys.path[:] = original_path

DECK = "deck-composition-roguelike"
ROUTE = "roguelike-map-routing"
GAME = "map.slay-the-spire/"
OLD = "kbs-07b076cddbbd05bd"


def make_view(directory, mode):
    sources = parse((KB / "gdd/frozen/lock.json").read_bytes())["sources"]
    texts, docs = {}, {}
    legacy = {}
    objects = directory / "objects"
    objects.mkdir(exist_ok=True)

    def add(key, source, value, locator="/"):
        raw = value.encode("utf-8") if isinstance(value, str) else canonical(value)
        sha = digest(raw)
        (objects / sha).write_bytes(raw)
        texts[key] = raw.decode("utf-8")
        docs[key] = dict(key=key, locator=locator, revision=sources[source]["revision"],
                         source=source, sha256=sha)

    for entry in load_catalog(KB, OLD)["entries"]:
        if entry["kind"] != "capability":
            continue
        key = entry["ref"]
        if mode == "evaluation" and key == ref("input.sort_side"):
            continue
        source = next(k for k, s in sources.items() if s["revision"] == entry["provenance"]["revision"])
        legacy[key] = entry
        path, = entry["files"]
        add(key, source, (KB / path).read_bytes().decode("utf-8"), path)
    if mode == "author":
        add("a2z:gdds/small/three_switches.md", "a2z",
            "# Switches\n## Core Flow\nFlow\n## State-Transition Puzzle\nState\n## Puzzle Switches\nSwitch")
        add(BIN, "a2z", "# Example\n## Core Loop\nExample choice.")
    for name in ("inventory_limit", "timed_challenge", "cooldown_time", "shared_resource_pool",
                 "relic_synergy", "parry", "block"):
        add("ogm:data/test/" + name + ".json", "ogm",
            dict(name=name, id=name, category="test", description=name))
    add("genres:/en/generos/roguelike-deckbuilder/", "genres",
        dict(slug="roguelike-deckbuilder", family="test", examples=[]))
    for task, (heading, _, _) in CASES.items():
        add("glb:" + task + "/game/README.md", "glb", "# Sample\n## " + heading + "\nExample.")
    add("gdi:mechanics/parry-counter-attack", "gdi",
        dict(slug="parry-counter-attack", name="Parry", domain="combat", summary="Deflect an attack."))
    mechanics = []
    for name, deps in [(DECK, [HAND, ROUTE]), (ROUTE, []), (HAND, [DECK]), ("relic-passive-synergy", [])]:
        add("gdi:mechanics/" + name, "gdi", dict(slug=name, name=name, domain="test", summary=name))
        mechanics.append(dict(mechanic_slug=name, expression=name, phase="early",
                              weight=5, role="signature", domain="test", depends_on=deps))
    add(SPIRE, "gdi", dict(slug="slay-the-spire", title="test", metadata=dict(quality_tier="curated"),
                           mechanics=mechanics, map_type="game"))
    g = Graph(docs, texts, sources, legacy)
    g.historical()
    g.candidates(validate_capability)
    g.catalog()
    g.maps()
    documents(g)
    presets(g)
    return g.finish(dict(mode=mode, catalog_version="2026.12.1", filter_sha256=fingerprint(mode)))


class CapabilityViews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.author = Reader(make_view(cls.root, "author"), cls.root)
        cls.evaluation = Reader(make_view(cls.root, "evaluation"), cls.root)

    def query(self, text, **kw):
        return self.author.one(dict(command="query", id="a", text=text, **kw))

    def test_t01_old_six_unchanged_and_bad_manifest_rejected(self):
        original = self.author.view
        self.assertEqual(6, len(original["changes"]["preserved"]))
        for key in original["changes"]["preserved"]:
            opened = self.author.reopen(key)
            self.assertEqual("ok", opened["status"])
            entry = opened["node"]["entry"]
            self.assertEqual(next(iter(entry["files"].values())),
                             digest(opened["originals"][0]["text"].encode("utf-8")))
        for mutate in ("duplicate", "broken", "version", "digest", "publish"):
            view = deepcopy(original)
            cap = view["nodes"][ref("card.hand")]
            if mutate == "duplicate":
                view["nodes"]["second"] = cap
            elif mutate == "broken":
                view["edges"][0]["to"] = "unknown"
            elif mutate == "version":
                cap["version"] = "0.1"
            elif mutate == "digest":
                cap["title"] = "changed"
            else:
                cap["lifecycle"] = "published"
                cap["sha256"] = fingerprint({k: v for k, v in cap.items() if k != "sha256"})
            del view["snapshot_id"]
            view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
            with self.assertRaises(ValueError):
                validate(view)

    def test_t01_rehashed_same_version_fails_before_publish(self):
        view = deepcopy(self.author.view)
        ledger = parse((KB / "capabilities/l1-ledger.json").read_bytes())
        key = ref("inventory.reject_full")
        cap = view["nodes"][key]
        self.assertEqual(ledger[key], cap["sha256"])
        cap["summary"] = "Silently edited."
        cap["sha256"] = fingerprint({k: v for k, v in cap.items() if k != "sha256"})
        with self.assertRaisesRegex(ValueError, "changed L1"):
            builder.verify_l1(dict(nodes={key: cap}), ledger)

    def test_t01_late_failure_keeps_delivery_and_success_archives_it(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "live"
            out.mkdir()
            (out / "sample").mkdir()
            previous = out / "sample/bundle.zip"
            previous.write_bytes(b"original")

            def fail(root):
                (root / "sample").mkdir()
                (root / "sample/bundle.zip").write_bytes(b"invalid")
                raise ValueError("last view failed")

            with patch.object(builder, "OUT", out), patch.object(builder, "prepare", fail):
                with self.assertRaisesRegex(ValueError, "last view failed"):
                    builder.build()
            self.assertEqual(b"original", previous.read_bytes())
            stage = Path(tmp) / "stage"
            for name in builder.STAGES:
                (stage / name).mkdir(parents=True)
            for name in ("policy.json", "receipts.json"):
                (stage / name).write_bytes(b"{}")
            (stage / "sample/bundle.zip").write_bytes(b"replacement")
            builder.activate(stage, out)
            self.assertEqual(b"replacement", previous.read_bytes())
            archived, = (out / "history").glob("*/sample/bundle.zip")
            self.assertEqual(b"original", archived.read_bytes())

    def test_t02_mixed_support_is_not_an_alias(self):
        key = ref("definition.o:timed_challenge")
        node = self.author.describe(key)
        self.assertNotIn("Timed binary sorting", node["aliases"])
        self.assertNotIn("\u9650\u65f6\u53cc\u5411\u5f52\u7c7b", node["translations"])
        decision, = [d for d in self.author.view["decisions"] if d["instance"] == key]
        targets = decision["targets"]
        self.assertEqual({ref("time.deadline"), ref("input.timed_sort")}, set(targets))
        self.assertEqual(2, len({t["reason"] for t in targets.values()}))
        self.assertIn(BIN, targets[ref("input.timed_sort")]["parents"])
        for text in ("\u9650\u65f6\u53cc\u5411\u5f52\u7c7b", "Timed binary sorting"):
            for level in ("L1", "L2"):
                self.assertEqual("zero_hit", self.query(text, source="ogm", level=level)["status"])
                self.assertGreater(self.query(text, source="a2z", level=level)["total"], 0)
        for text, source in (("\u9057\u7269\u534f\u540c", "ogm"), ("\u5171\u4eab\u8d44\u6e90\u6c60", "glb"), ("\u624b\u724c\u7ba1\u7406", "gdi")):
            self.assertGreater(self.query(text, source=source)["total"], 0)

    def test_t02_merged_parents_retained(self):
        parents = self.author.describe(ref("run.relic"))["provenance"]
        self.assertEqual(["gdi", "ogm"], [p["source"] for p in parents])
        self.assertEqual(2, sum(d["decision"] == "merged" and ref("run.relic") in d["capabilities"]
                                for d in self.author.view["decisions"]))

    def test_t03_bounded_directed_cycle(self):
        def outgoing(slug):
            reply = self.author.one(dict(id="a", command="relations", ref=ref(GAME + slug),
                                         direction="out", kind="depends_on"))
            return [e["node"]["mechanic_slug"] for e in reply["edges"]]
        self.assertEqual([HAND, ROUTE], outgoing(DECK))
        self.assertEqual([DECK], outgoing(HAND))

    def test_t03_relation_limit_and_paging(self):
        reader = self.author
        query = dict(id="edges", command="relations", ref=ref(GAME + DECK))
        result = reader.one(dict(query, limit=512))
        self.assertEqual(result["total"], len(result["edges"]))
        self.assertEqual(result["edges"][2:], reader.one(dict(query, offset=2))["edges"])
        self.assertEqual("invalid_request", reader.one(dict(query, limit=513))["status"])
        self.assertEqual("invalid_request", self.query("Hand management", limit=51)["status"])

    def test_t04_bilingual_ambiguity_and_context(self):
        for text in ("\u624b\u724c\u7ba1\u7406", "Hand management", "How do I use hand management?", "\u5982\u4f55\u4f7f\u7528\u624b\u724c\u7ba1\u7406\uff1f"):
            self.assertEqual(ref("card.hand"), self.query(text, level="L1")["matches"][0]["node"]["ref"])
            self.assertEqual("L2", self.query(text)["level"])
        self.assertEqual("zero_hit", self.query("\u624b\u724c\u7ba1\u7406", profile="C")["status"])
        self.assertEqual("multiple", self.query("\u683c\u6321", level="L1", limit=1)["status"])
        for novel in ("\u539f\u521b\u5f02\u661f\u501f\u8d37\u65f6\u949f", "999"):
            self.assertEqual("zero_hit", self.query(novel)["status"])

    def test_t05_no_invented_destination(self):
        for level in ("L1", "L2"):
            for phrase, expected in (("\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305", "reject_full"), ("\u80cc\u5305\u6ee1\u65f6\u9500\u6bc1", "destroy_excess")):
                matches = self.query(phrase, level=level)["matches"]
                self.assertTrue(matches[0]["node"]["id"].endswith(expected))
                self.assertEqual(["equivalent", "different_effect"],
                                 [m["comparison"]["relation"] for m in matches[:2]])
                reasons = [m["comparison"]["reason"] for m in matches[:2]]
                if expected == "destroy_excess":
                    self.assertIn("Both explicitly destroy", reasons[0])
                    self.assertIn("only rejects admission", reasons[1])
                else:
                    self.assertIn("destination unknown", reasons[0])
                    self.assertIn("also destroys", reasons[1])
            self.assertEqual("insufficient", self.query("\u80cc\u5305\u5df2\u6ee1", level=level)["comparison"])
            self.assertEqual("insufficient", self.query("\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\u5e76\u90ae\u5bc4", level=level)["comparison"])

    def test_t06_override_is_scoped_and_ephemeral(self):
        override = dict(scope="scene:card_battle", dimension="time", value="real time")
        match = self.query("Turn-based combat", level="L0", override=override)["matches"][0]
        self.assertTrue(match["override"]["differs"])
        for value in ("Turn-based combat", "TURN based combat", match["node"]["summary"]):
            same = self.query("Turn-based combat", level="L0", override=dict(override, value=value))
            self.assertFalse(same["matches"][0]["override"]["differs"])
        self.assertNotIn("override", self.query("Turn-based combat", level="L0")["matches"][0])
        node = self.author.describe(ref(GAME + HAND))
        self.assertEqual({"L0", "L1", "L3"}, {self.author.nodes[k]["level"] for k in node["linked"]})

    def test_t07_visible_cases_and_multicapability(self):
        for task, (_, _, notes) in CASES.items():
            node = self.author.describe(ref("task." + task))
            self.assertEqual(notes, node["review_notes"])
            edges = self.author.one(dict(id="task", command="relations", ref=node["ref"], kind="supports"))
            self.assertEqual({node["pointer"]}, {e["pointer"] for e in edges["edges"]})
            self.assertEqual("L2-L3", node["pointer"])
            self.assertTrue(node["provenance"][0]["key"].endswith("game/README.md"))
        self.assertIn(ref("time.cooldown"), self.author.describe(ref("task.combo_boss"))["linked"])

    def test_t07_switch_puzzle_groups(self):
        query = dict(id="switch", command="relations", ref=ref("gdd.three_switches"), kind="contains")
        groups = self.author.one(query)["edges"]
        self.assertEqual(["Core Flow", "State-Transition Puzzle", "Puzzle Switches"],
                         [edge["node"]["title"] for edge in groups])
        self.assertEqual("id_missing", self.evaluation.one(query)["status"])

    def test_t08_trusted_filter_manifest_required(self):
        policy = dict(parse((KB / "gdd/frozen/exclude-bin-bit.json").read_bytes()), tasks=[], sources=["a2z"])
        for record in parse((KB / "capabilities/receipts.json").read_bytes()):
            if record["mode"] != "evaluation":
                continue
            verify_policy(record, policy)
            for missing_or_changed in (None, dict(policy, sources=[]), dict(policy, tasks=["different"])):
                with self.assertRaises(ValueError):
                    verify_policy(record, missing_or_changed)

    def test_t08_no_direct_mixed_or_reverse_leak(self):
        for name in ("input.sort_side", "input.expiry", "input.timed_sort", "gdd.bin_bit"):
            for command in ("open", "relations"):
                request = dict(id="a", command=command, ref=ref(name))
                self.assertEqual("ok", self.author.one(request)["status"])
                self.assertEqual("id_missing", self.evaluation.one(request)["status"])
        for text in ("bin_bit", "\u5206\u7c7b\u8d85\u65f6\u5224\u5b9a", "\u9650\u65f6\u53cc\u5411\u5f52\u7c7b", "Timed binary sorting"):
            self.assertEqual("zero_hit", self.evaluation.one(dict(id="a", command="query", text=text))["status"])
        self.assertNotIn("input.timed_sort", canonical(self.evaluation.nodes).decode("utf-8"))
        self.assertIn(ref("time.deadline"), self.evaluation.nodes)

    def test_t09_invalid_syntax_precedes_lookup(self):
        for reference in ("a@", "@1.0.0", "one two@1.0.0", "a@@1.0.0", "a@1", "a@01.0.0"):
            for command in ("relations", "open"):
                item = dict(id="bad", command=command, ref=reference)
                self.assertEqual("invalid_request", self.author.one(item)["status"])
        for options in (dict(direction="x"), dict(kind="x"), dict(kind=None), dict(offset=-1)):
            item = dict(id="bad", command="relations", ref=ref("absent"), **options)
            self.assertEqual("invalid_request", self.author.one(item)["status"])

    def test_t09_independent_batch_retry_and_wrong_pins(self):
        reader = self.evaluation
        header = dict(schema=REQUEST, mode="evaluation", snapshot_id=reader.view["snapshot_id"],
                      filter_sha256=reader.view["filter_sha256"])
        items = [dict(id="a", command="query", text="\u683c\u6321", limit=1), dict(id="b", command="query", text="000"),
                 dict(id="c", command="bad"), dict(id="d", command="open", ref="card.hand@9.0.1")]
        batch = reader.run(dict(header, items=items))
        self.assertEqual(["multiple", "zero_hit", "invalid_request", "version_missing"],
                         [r["status"] for r in batch["items"]])
        zero = batch["items"][1]
        self.assertEqual(("all", 10), (zero["source"], zero["limit"]))
        scoped = dict(items[1], source="a2z", limit=3)
        for result in (reader.run(dict(header, **scoped)), reader.run(dict(header, items=[scoped]))["items"][0]):
            self.assertEqual(("zero_hit", "a2z", 3), (result["status"], result["source"], result["limit"]))
            self.assertNotIn("excluded", result)
        for single, item in zip(batch["items"], items):
            retry = reader.run(dict(header, **item))
            self.assertEqual(single, {k: retry[k] for k in single})
        for key, status in (("filter_sha256", "isolation_failed"), ("snapshot_id", "snapshot_missing")):
            reply = reader.run(dict(header, items=items, **{key: "wrong"}))
            self.assertEqual(status, reply["status"])
            self.assertNotIn("items", reply)

    def test_t10_provider_errors_do_not_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = canonical(self.author.view)
            self.assertEqual("no_catalog", execute(root, "author", digest(payload), b"{}")["status"])
            (root / "view.json").write_bytes(payload)
            self.assertEqual("isolation_failed", execute(root, "evaluation", digest(payload), b"{}")["status"])
            self.assertEqual("snapshot_corrupt", execute(root, "author", "0" * 64, b"{}")["status"])
            self.assertEqual("unavailable", Reader(self.author.view, root).reopen(ref("card.hand"))["status"])
