"""Offline retrieval contracts, ADR-0040/0045. No model dependencies."""
from pathlib import Path
import subprocess
import sys
import unittest

CAPS = Path(__file__).resolve().parents[2] / "capabilities"
sys.path[:0] = [str(CAPS / name) for name in ("v215", "v216")]


class RetrievalComparison(unittest.TestCase):
    def test_words_and_boundaries(self):
        from hybrid215 import terms
        self.assertEqual(terms("Tick, TICK!", "en"), ["tick", "tick"])
        self.assertCountEqual(terms("计时，结束", "zh"), ["计", "时", "计时", "结", "束", "结束"])
        for lang, query in [("de", "word"), ("en", "中文"), ("zh", "text"), ("zh", "")]:
            with self.assertRaises(ValueError):
                terms(query, lang)

    def test_positive_only_and_length(self):
        from hybrid215 import BM25
        b = BM25(["one", "one two", "one", "two two"], "en")
        self.assertEqual(b.rank("one"), [0, 2, 1])
        self.assertEqual(b.rank("three"), [])
        self.assertEqual(b.rank("two"), [3, 1])

    def test_reciprocal_rank(self):
        from hybrid215 import fuse
        self.assertEqual(fuse([4, 2, 1], []), [4, 2, 1])
        self.assertEqual(fuse([0, 1, 2], [2, 1, 0]), [0, 2, 1])
        self.assertEqual(fuse([3, 2], [4, 2]), [2, 3, 4])
        self.assertEqual(len(fuse(list(range(30)), list(range(30, 60)))), 30)

    def test_snapshot_scope(self):
        # The published generations use the same module name for different readers.
        # Load the same graph as the command-line consumer in a fresh interpreter.
        snippet = '''
import sys
sys.path.insert(0, sys.argv[1])
from hybrid215 import catalog
from pathlib import Path
assert Path(sys.modules["reader"].__file__).resolve() == Path(sys.argv[1]).parent / "v23/reader.py"
for language in ("zh", "en"):
    _, ids, texts = catalog("author", language)
    _, sub, subtexts = catalog("evaluation", language)
    assert len(set(ids)) == len(texts) == 515
    assert len(set(sub)) == len(subtexts) == 491
    assert set(sub) < set(ids)
'''
        subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", snippet,
                        str(CAPS / "v215")], check=True)

    def test_reorder_only(self):
        from rerank216 import reorder
        self.assertEqual(reorder([4, 2, 9], [-1, 3, 3]), [2, 9, 4])
        for scores in ([], [1, 2], [1, 2, float("nan")], [0, float("inf"), 1]):
            with self.assertRaises(ValueError):
                reorder([4, 2, 9], scores)

    def test_model_not_optional_on_rerank(self):
        from rerank216 import BGE
        with self.assertRaises(FileNotFoundError):
            BGE(CAPS / "missing")

    def test_sorted_batches_restore_input_positions(self):
        from types import SimpleNamespace
        from rerank216 import BGE
        model = BGE.__new__(BGE)
        lengths = [4, 2, 3, 5, 8, 1, 6, 7]
        data = [SimpleNamespace(ids=[n]*n, overflowing=False) for n in lengths]
        model.tok = SimpleNamespace(encode_batch=lambda pairs: data)
        model.batch = lambda tokens: [seq[0] for seq in tokens]
        self.assertEqual(model.score("test", lengths), lengths)
        data[0].overflowing = True
        with self.assertRaises(ValueError):
            model.score("test", lengths)

    def test_bad_model_identity(self):
        import tempfile
        from rerank216 import BGE
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/"tokenizer.json").write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                BGE(Path(temp))

    def test_exclusive_arm_and_inference(self):
        from types import SimpleNamespace
        from rerank216 import search, validate
        for arm, folder in (("dense", "bge"), ("hybrid-bge", None)):
            with self.assertRaises(ValueError):
                validate(SimpleNamespace(arm=arm, bge=folder))
        dense = list(range(30))
        pre = [33, 31] + dense[1:29][::-1]
        ids = [str(i) for i in range(40)]
        idx = SimpleNamespace(ids=ids, texts=["item" + i for i in ids], refs={i: i+"@1" for i in ids},
                              view=dict(snapshot_id="sample", mode="evaluation", catalog_version="test"),
                              lang="en", recall=lambda q: (dense, [33, 31], pre, [1.0] * 30))
        def score(query, passages):
            self.assertEqual(passages, ["item" + str(i) for i in pre])
            return [int(text[4:]) for text in passages]
        row = search(idx, "sample", SimpleNamespace(score=score))
        expected = [str(i) for i in sorted(pre, reverse=True)]
        self.assertEqual(row["logits"], pre)
        self.assertEqual(row["final"], expected)
        self.assertEqual(row["picks"], expected[:10])
        self.assertEqual(row["refs"], [i+"@1" for i in row["final"]])
        self.assertEqual(row["catalog_version"], "test")
        self.assertEqual(search(idx, "sample")["picks"], [str(i) for i in pre[:10]])
