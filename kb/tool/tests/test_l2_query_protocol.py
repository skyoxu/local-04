"""Regression checks on the fixed R5 request protocol. ADR-0040, ADR-0069, ADR-0070."""
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from kb.capabilities.l2r1 import query, verify_query


class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = query.Reader('v2.14', 'author')
        cls.pin = cls.reader.identity['reader_id']
        cls.body = dict(schema=query.REQUEST, reader_id=cls.pin, items=[
            dict(id='cn', command='query', text='\u7a7a\u4e2d\u518d\u8df3'),
            dict(id='en', command='query', text='Double jump'),
            dict(id='direct', command='open', ref='definition.o:double_jump@0.1.1'),
            dict(id='not-found', command='query', text='xxxyyyzzz'),
            dict(id='missing', command='open', ref='definition.o:double_jump@9.9.9'),
        ])

    def cli(self, body):
        return subprocess.run([sys.executable, '-B', '-X', 'utf8', str(query.HERE / 'query.py'),
                               '--version', 'v2.14', '--mode', 'author', '--request', '-'],
                              input=json.dumps(body, ensure_ascii=False).encode('utf-8'),
                              capture_output=True, timeout=30)

    def test_transport(self):
        result = self.cli(self.body)
        self.assertEqual(result.returncode, 0, result.stdout[:150])
        self.assertEqual(result.stderr, b'')
        reply = json.loads(result.stdout)
        self.assertEqual(reply, self.reader.run(self.body))
        self.assertEqual([m['id'] for m in reply['items']], [m['id'] for m in self.body['items']])
        zh, en, opened, missing, unknown = reply['items']
        self.assertEqual(zh['matches'][0]['ref'], en['matches'][0]['ref'])
        self.assertEqual(opened['node']['ref'], zh['matches'][0]['ref'])
        self.assertEqual(opened['node']['sha256'], en['matches'][0]['sha256'])
        self.assertEqual(missing['status'], 'zero_hit')
        self.assertEqual(unknown['status'], 'ref_missing')

    def test_pin_before_query(self):
        other = query.identity('v2.10', 'author')['reader_id']
        self.assertNotEqual(other, self.pin)
        reply = self.cli(dict(self.body, reader_id=other))
        self.assertEqual(reply.returncode, 2)
        self.assertEqual(json.loads(reply.stdout), dict(schema=query.RESULT, status='reader_mismatch'))
        with self.assertRaisesRegex(query.RequestError, 'reader_mismatch'):
            query.Reader('v2.14', 'evaluation', self.pin)
        with self.assertRaisesRegex(query.RequestError, 'reader_mismatch'):
            query.Reader('v2.6', 'author', other)
        with self.assertRaisesRegex(ValueError, 'Unknown version'):
            query.Reader('v2.25', 'author')

    def test_invalid_batch_is_atomic(self):
        base = self.body['items'][0]
        for bad in [dict(base, text=' '), dict(base, text='a'*1025), dict(base, text='\ud800'),
                    dict(base, id=''), dict(base, scope=None), dict(base, command='change'),
                    dict(base, offset=-1), dict(base, map_offset=0.5), dict(base, map_limit=True),
                    dict(base, level='L3'), dict(base, filter_sha256='alternate'), dict(base, kind='related'),
                    dict(base, channel='raw'), dict(base, examples=1), dict(base, limit=51),
                    dict(command='relations', id='bad', ref='x', direction='other'),
                    dict(command='open', id='bad', ref='x', text='unexpected')]:
            with self.subTest(bad=bad), self.assertRaises(query.RequestError):
                self.reader.run(dict(self.body, items=[self.body['items'][1], bad]))
        with patch.object(self.reader, '_one', side_effect=AssertionError('Partial batch')):
            for body in [dict(self.body, extra='x'), dict(self.body, schema='v3'),
                         dict(self.body, items=[base] * 2), dict(self.body, items=[]),
                         dict(self.body, items=[dict(base, id=str(i)) for i in range(33)]),
                         dict(self.body, items=[dict(base, id=str(i), limit=50, map_limit=50) for i in range(2)])]:
                with self.assertRaises(query.RequestError):
                    self.reader.run(body)
        for raw in (b'\xff', b'{', b'{"id":1,"id":2}', b' ' * (query.MAX_BYTES + 1)):
            with self.assertRaises(query.RequestError):
                query.parse(raw)

    def test_scope_and_source(self):
        reader = query.Reader('v2.6', 'evaluation')
        self.assertNotEqual(reader.identity['reader_id'], self.pin)
        for ref in ['definition.m:auto_fire@1.1.0', 'map.a2z/afterglow/double_jump@1.1.0',
                    'task.atom_attack_cooldown@0.2.0', 'claim.inventory.reject@0.2.0']:
            for op in ('open', 'relations'):
                self.assertEqual(reader.one(dict(command=op, ref=ref, id='x'))['status'], 'ref_missing')
        for text in ['\u4e8c\u6bb5\u8df3', 'Double Jump']:
            result = reader.one(dict(command='query', text=text, id='x'))
            self.assertTrue(result['matches'])
            self.assertFalse(result['matches'][0]['maps'])
            self.assertEqual(reader.one(dict(command='query', text=text, scope='afterglow',
                                             id='x'))['status'], 'zero_hit')

    def test_optional_examples(self):
        ref = next(iter(self.reader.examples))
        plain = self.reader.one(dict(command='open', ref=ref, id='x'))['node']
        full = self.reader.one(dict(command='open', ref=ref, id='x', examples=True))['node']
        examples = full.pop('counterexamples')
        self.assertEqual(full, plain)
        self.assertEqual(examples['definition_sha256'], plain['sha256'])
        self.assertEqual(examples['parents'], plain['parents'])
        for example in examples['examples']:
            self.assertTrue(example['description']['zh'])
            self.assertTrue(example['description']['en'])
            self.assertEqual(example['origin'], 'constructed')
        bad = dict(self.reader.identity, zip_sha256='0'*64)
        with self.assertRaisesRegex(ValueError, 'digest'):
            query.evidence_r5.examples('v2.14', 'author', self.reader.search.graph, bad)

    def test_all_bindings(self):
        pins = json.loads(verify_query.PINS.read_text(encoding='utf-8'))
        self.assertEqual(verify_query.expected(), pins)
        self.assertEqual(len(set(p['reader_id'] for p in pins.values())), 18)
        for key, pin in pins.items():
            with self.subTest(key=key):
                rd = query.Reader(*key.split('/'), expected=pin['reader_id'])
                items = rd.run(dict(self.body, items=self.body['items'][:2], reader_id=pin['reader_id']))['items']
                self.assertEqual(items[0]['matches'][0]['ref'], items[1]['matches'][0]['ref'])
                self.assertEqual('a2z' in rd.search.graph['sources'], pin['mode'] == 'author')
                self.assertTrue(rd.examples)

    def test_relations_are_local_and_reversible(self):
        search = self.reader.search
        for kind in query.search_r5.KINDS:
            edge = next(e for e in search.graph['edges'] if e['kind'] == kind)
            for side, parent, child in [('out', 'from', 'to'), ('in', 'to', 'from')]:
                query_item = dict(id='probe', command='relations', direction=side,
                                  ref=edge[parent], kind=kind, limit=1)
                rows = []
                while True:
                    page = self.reader.one(query_item)
                    rows += page['relations']
                    if page['next_offset'] is None:
                        break
                    query_item['offset'] = page['next_offset']
                self.assertEqual(len(rows), page['total'])
                self.assertIn(edge[child], {r['neighbor']['ref'] for r in rows})
                for row in rows:
                    self.assertEqual(row['direction'], side)
                    self.assertEqual(row['kind'], kind)
                    self.assertEqual(row[parent], edge[parent])
                    self.assertEqual(row['source']['key'], row['key'])
                    self.assertIn('license', row['source'])
                    self.assertIn('pointer', row)

    def test_stable_definition_paging(self):
        opts = dict(id='x', command='query', text='\u80cc\u5305')
        whole = self.reader.one(dict(opts, limit=50))
        self.assertGreater(whole['total'], 1)
        seen = []
        for i in range(whole['total']):
            reply = self.reader.one(dict(opts, limit=1, offset=i))
            self.assertEqual(reply['status'], 'multiple')
            seen.append(reply['matches'][0]['ref'])
        self.assertEqual(seen, [v['ref'] for v in whole['matches']])
        self.assertEqual(len(seen), len(set(seen)))

    def test_result_is_a_snapshot(self):
        result = self.reader.run(self.body)
        result['identity']['reader_id'] = 'other'
        result['items'][0]['matches'][0]['zh']['title'] = 'changed'
        result['items'][0]['matches'][0]['parents'].clear()
        fresh = self.reader.run(self.body)
        self.assertEqual(fresh['identity']['reader_id'], self.pin)
        self.assertNotEqual(fresh['items'][0]['matches'][0]['zh']['title'], 'changed')
        self.assertTrue(fresh['items'][0]['matches'][0]['parents'])

    def test_legacy_terms_in_both_languages(self):
        for name in ('behaviors', 'creative', 'translations'):
            table = query.HERE.parent / 'v25' / (name + '.psv')
            for line in table.read_text(encoding='utf-8').splitlines():
                fields = line.split('|')
                slug = fields[0] if name == 'translations' else 'c:' + fields[0]
                for phrase in (fields[1:3] if name == 'translations' else fields[5:7]):
                    row = self.reader.one(dict(command='query', text=phrase, id='term'))['matches'][0]
                    self.assertTrue(row['ref'].startswith('definition.' + slug + '@'), row['ref'])
