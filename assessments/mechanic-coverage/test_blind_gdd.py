"""Blind protocol tests using local synthetic fixtures only. ADR-0058."""
import unittest
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind_gdd as b


class BlindTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.text = "Jump across moving platforms.\nLand before the timer expires."
        self.data = {"items": {"jump": {"role":"loop"}, "hud": {"role":"support"}},
                     "guides": {"platformer": {}}}
        self.row = dict(loops=["jump"], guides=["platformer"], evidence=["moving platforms"])
        self.docs = {"123": self.text}

    def test_no_overlap_or_mirror(self):
        block = " ".join("term%d" % i for i in range(200))
        self.assertTrue(b.overlap(block.upper(), [block]))
        self.assertTrue(b.overlap(block+" a short appendix", [block]))
        self.assertTrue(b.overlap("intro "+block+" end", [block]))
        self.assertFalse(b.overlap("not the same document at all", [block]))

    def test_label_integrity(self):
        self.assertEqual(b.validate_rows({"123":self.row},self.docs,self.data)["123"]["loops"], ["jump"])
        for delta in [dict(loops=["hud"]), dict(evidence=["invalid"]), dict(guides=["bogus"]),
                      dict(loops=["jump","jump"]), dict(evidence=[]), dict(loops=[], guides=[])]:
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                b.validate_rows({"123":dict(self.row,**delta)},self.docs,self.data)
        with self.assertRaises(ValueError):
            b.validate_rows({},self.docs,self.data)

    def test_lock_mismatch(self):
        p = self.root/"answers.json"
        b.save(p, {"test":1})
        with self.assertRaises(ValueError):
            b.checked(p,"a"*64)
        self.assertEqual(b.checked(p,b.digest(p.read_bytes())), {"test":1})
        with self.assertRaises(FileExistsError):
            b.save(p,{})

    def test_independent_roles(self):
        a = dict(reviewer="a", kind="human", batch="pin", rows={"123":self.row})
        c = dict(a,reviewer="b")
        self.assertEqual(b.agree([a,c],"pin",self.docs,self.data),a["rows"])
        for alt in (a,dict(c,kind="pilot"),dict(c,batch="changed"),
                    dict(c,rows={"123":dict(self.row,loops=[])})):
            with self.subTest(alt=alt), self.assertRaises(ValueError):
                b.agree([a,alt],"pin",self.docs,self.data)
        with self.assertRaises(ValueError):
            b.agree([a],"pin",self.docs,self.data)

    def test_legacy_source(self):
        with self.assertRaises(ValueError):
            b.source_check("https://raw.githubusercontent.com/NJU-LINK/GameLogicBench-Tasks/x/a.md")
        b.source_check("https://github.com/example/games/blob/abc/gdd.md")

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            b.document(self.text.encode())
        with self.assertRaises(ValueError):
            b.document(b"x"*4000+b"\0")

    def test_packet_non_disclosure_and_tamper(self):
        text = "A moving platform across a gap.\n"*65
        body = text.encode()
        key = b.digest(body)
        packet = self.root/"packet"
        catalog = {"guides":["platformer"],"loops":{"jump":"Jump"}}
        manifest = dict(reader=b.READER,scorer=b.digest(Path(b.__file__).read_bytes()),
                        catalog=b.digest(b.canonical(catalog)),sources={key:{}})
        b.save(self.root/"manifest.json",manifest)
        pin = b.digest(b.canonical(manifest))
        b.save(packet/"catalog.json",catalog)
        p = packet/(key+".txt")
        p.write_bytes(body)
        self.assertEqual(b.load_batch(self.root,pin),{key:text})
        p.write_bytes(body+b"tamper")
        with self.assertRaises(ValueError):
            b.load_batch(self.root,pin)
        p.write_bytes(body)
        (packet/"catalog.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            b.load_batch(self.root,pin)

    def test_repeated_source_and_spoofed_hash(self):
        body = ("Title and detailed gameplay.\n"*70).encode()
        (self.root/"a.md").write_bytes(body)
        item = dict(project="Demo",file="a.md",license="demo",revision="v1",
                    url="https://example.org/demo",coverage="Example",sha256=b.digest(body))
        with self.assertRaises(ValueError):
            b.collect(self.root,[item,dict(item,project="Mirror")],[])
        with self.assertRaises(ValueError):
            b.collect(self.root,[dict(item,sha256="1"*64)],[])


if __name__ == "__main__":
    unittest.main()
