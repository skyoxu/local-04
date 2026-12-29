"""Regression tests for model and measurement boundaries. ADR-0040/0045."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capabilities/v216"))


class MeasurementTests(unittest.TestCase):
    def test_mask_and_logits(self):
        from unittest.mock import MagicMock
        from rerank216 import base, BGE
        for size in ((1, 8, 384), (12, 1, 384), (12, 8, 350)):
            with self.assertRaises(ValueError):
                base.check_hidden(size, (12, 8))
        base.check_hidden((12, 8, 384), (12, 8))
        model = BGE.__new__(BGE)
        model.np = MagicMock()
        model.session = MagicMock()
        for size in ((6,), (1, 6), (6, 2)):
            model.session.run.return_value = [SimpleNamespace(shape=size)]
            with self.assertRaises(ValueError):
                model.batch([[1, 2]] * 6)

    def test_comparable_processes(self):
        from compare216 import measurements, latency
        env = dict(platform="x", python="3", cpu="fixture", threads=3, cpu_count=6, tokenizer_parallelism="false")
        timing = dict(wall_ms=1.5, cpu_ms=0.0)
        rows = [dict(timing=timing)]
        report = dict(env, index=timing, reranker=timing, warmup=timing, bge=True, rows=rows,
                      peak_mib=120.0, latency=latency(rows))
        measurements(report, env)
        zero = [dict(timing=dict(timing, wall_ms=0))]
        with self.assertRaises(ValueError):
            measurements(dict(report, rows=zero, latency=latency(zero)), env)
        for patch in (dict(cpu_count=4), dict(cpu="other"), dict(peak_mib=None),
                      dict(peak_mib=0), dict(index=dict(timing, cpu_ms=-1)),
                      dict(warmup=dict(timing, wall_ms=float("inf")))):
            with self.assertRaises(ValueError):
                measurements(dict(report, **patch), env)

    def test_recall_vs_ranking_and_controls(self):
        from compare216 import judge, summary
        nodes = {"x": dict(id="a"), "link": dict(id="target", level="L1")}
        view = dict(nodes=nodes, edges=[{"from": "x", "to": "link", "kind": "supports"}])
        ids = list("bcdefghijkl") + ["a"]
        labels, rows = [], []
        for i in range(24):
            source = "zh" if i < 12 else "en"
            labels.append(dict(i=i, support=int(i % 12 < 7), target="target"))
            for part in ("natural", "control"):
                rank = 3 if part == "control" else (11 if source == "zh" else 1)
                picks = ids[:rank-1] + ["a"] + ids[rank-1:-1]
                rows.append(dict(i=i, source=source, part=part, visible=True,
                                 pre=ids, picks=picks[:10]))
        judge(view, ids, rows, labels)
        self.assertEqual(summary(rows)["pre30"], 14)
        self.assertEqual(summary(rows)["control_top"], [0, 14, 14])
        self.assertEqual(summary(rows, "zh")["top"], [0, 0, 0])
        self.assertEqual(summary(rows, "en")["top"], [7, 7, 7])
        with self.assertRaises(ValueError):
            judge(view, ids, rows, labels)

    def test_timing_clocks_and_percentiles(self):
        from unittest.mock import patch
        from benchmark216 import sample, latency
        with patch("benchmark216.time.perf_counter", side_effect=[10, 10.25]), \
                patch("benchmark216.time.process_time", side_effect=[5, 5.5]):
            value, timing = sample(lambda: 17)
        self.assertEqual((value, timing), (17, dict(wall_ms=250.0, cpu_ms=500.0)))
        samples = [dict(timing=dict(wall_ms=n, cpu_ms=2*n)) for n in range(20, 0, -1)]
        self.assertEqual(latency(samples), dict(wall_ms=dict(mean=10.5, p50=10, p95=19),
                                                cpu_ms=dict(mean=21, p50=20, p95=38)))

    def test_replay_order_version_and_similarity(self):
        from copy import deepcopy
        from compare216 import PAIRED, base, checked, identity
        ids = [str(i) for i in range(30)]
        refs = [s+"@1" for s in ids]
        view = dict(catalog_version="1", definitions_zh=refs,
                    nodes={ref: dict(id=key) for key, ref in zip(ids, refs)})
        rows = [dict(mode="author", snapshot="f", lang="en", i=1, source="zh", part=k,
                     visible=True, dense=ids, similarities=[1.0]*30, lexical=[], pre=ids,
                     logits=None, final=list(ids), picks=ids[:10], refs=refs, catalog_version="1")
                for k in ("natural", "control")]
        report = dict(arm="dense", lang="en", protocol=base.PROTOCOL, paired=PAIRED, threads=3,
                      sources=identity(), bge=None, snapshot="f", index_hash="index", rows=rows)
        before = dict(visible=True, picks=ids[:10], best=1.0)
        group = dict(rows=[before]*2, index_hash="index")
        prior = dict(snapshot="f", groups=dict(summary=dict(en=group)))
        query = dict(i=1, source="zh", natural="yes", control="no")
        def verify(data):
            checked(data, "dense", "en", prior, [query], [], ids, lambda text: [text], rows, view)
        verify(report)
        for field in ("final", "refs", "similarities"):
            altered = deepcopy(report)
            values = altered["rows"][0][field]
            if field == "final":
                values[10], values[11] = values[11], values[10]
            elif field == "refs":
                values[11] = "11@2"
            else:
                values[-1] = 0.9
            with self.assertRaises(ValueError):
                verify(altered)

    def test_score_drift_without_rank_change(self):
        from trial216 import replay
        empty = dict.fromkeys("mode lang snapshot catalog_version i source part dense similarities lexical pre refs final picks visible".split())
        row = dict(empty, logits=[4.0, 3.0])
        replay([row], [dict(row)])
        with self.assertRaises(ValueError):
            replay([row], [dict(row, logits=[5.0, 4.0])])

    def test_incomplete_run(self):
        import tempfile
        from trial216 import verified_workers
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "measure"
            folder.mkdir()
            (folder / "complete.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                verified_workers(Path(tmp))
