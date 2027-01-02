"""Fragment-local evidence, scope, and offline errors. ADR-0070, ADR-0071."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from kb.capabilities.l2r1 import query, verify_query


def lookup(reader, text, **options):
    return reader.one(dict(id='test', command='query', text=text, **options))['matches']


def find(rows, suffix):
    return next(row for row in rows if suffix + '@' in row['ref'])


def span(text, proof):
    start, end = proof['input_span']
    return text[start:end]


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = query.Reader('v2.14', 'author')

    def test_prohibition_and_unlock_in_both_orders(self):
        for negative, positive, sep in (
            ('\u7981\u6b62\u7a7a\u4e2d\u8df3\u8dc3', '\u83b7\u5f97\u7fbd\u6bdb\u540e\u53ef\u4ee5\u4e8c\u6bb5\u8df3', '\u3002'),
            ('\u9ed8\u8ba4\u4e0d\u80fd\u4e8c\u6bb5\u8df3', '\u62ff\u5230\u978b\u5b50\u540e\u53ef\u4ee5\u5728\u7a7a\u4e2d\u518d\u8df3\u4e00\u6b21', '\u3002'),
            ('\u4e8c\u6bb5\u8df3\u4e0d\u53ef\u7528', '\u62ff\u5230\u7fbd\u6bdb\u540e\u624d\u53ef\u4ee5\u4e8c\u6bb5\u8df3', '\uff0c'),
            ('\u9ed8\u8ba4\u7981\u6b62\u4e8c\u6bb5\u8df3', '\u5347\u7ea7\u540e\u53ef\u4ee5\u4e8c\u6bb5\u8df3', '\uff0c'),
            ('\u4e8c\u6bb5\u8df3\u9ed8\u8ba4\u5173\u95ed', '\u5347\u7ea7\u540e\u5141\u8bb8\u4e8c\u6bb5\u8df3', ', '),
            ('Double jump is disabled by default', 'after upgrading you can double jump', ', '),
            ('Do not allow a second jump at first', 'Double jump is enabled after the upgrade', '. '),
            ('Double jump is unavailable at first', 'After collecting the feather you can double jump', '\n'),
        ):
            for pair in ((negative, positive), (positive, negative)):
                text = sep.join(pair)
                with self.subTest(text=text):
                    row = find(lookup(self.reader, text), 'o:double_jump')
                    proof = row['comparison']
                    self.assertEqual(span(text, proof), positive)
                    self.assertFalse(proof['negated'])
                    self.assertEqual(proof['relation'], 'related')
                    pieces = proof['fragments']
                    self.assertEqual([span(text, p) for p in pieces], list(pair))
                    statuses = {span(text, p): (p['negated'], p['relation']) for p in pieces}
                    self.assertEqual(statuses[negative], (True, 'insufficient'))
                    self.assertEqual(statuses[positive], (False, 'related'))
                    for item in row['maps']:
                        if item['same_fragment_match']:
                            self.assertEqual(span(text, item['comparison']), positive)

    def test_shared_prohibition_in_comma_lists(self):
        for text, refs in [
            ('This character cannot sprint, dash, or double jump.', ('o:sprint', 'o:dash', 'o:double_jump')),
            ('Disable double jump, dash, and automatic attacks.', ('o:double_jump', 'm:auto_fire')),
            ('Disable the dash, the double jump, and automatic attacks.', ('o:double_jump', 'm:auto_fire')),
            ('This character cannot sprint, dash or double jump.', ('o:sprint', 'o:dash', 'o:double_jump')),
            ('\u7981\u7528\u4e8c\u6bb5\u8df3\uff0c\u51b2\u523a\u548c\u81ea\u52a8\u653b\u51fb\u3002', ('o:double_jump', 'o:dash', 'm:auto_fire')),
            ('\u7981\u7528\u75be\u8dd1\uff0c\u51b2\u523a\u6216\u4e8c\u6bb5\u8df3\u3002', ('o:sprint', 'o:dash', 'o:double_jump')),
        ]:
            rows = lookup(self.reader, text)
            for ref in refs:
                with self.subTest(text=text, ref=ref):
                    row = find(rows, ref)
                    self.assertTrue(row['comparison']['negated'])
                    self.assertEqual(row['comparison']['relation'], 'insufficient')
                    self.assertFalse(any(m['same_fragment_match'] for m in row['maps']))
                    for item in row['maps']:
                        if item['body_match']:
                            self.assertTrue(item['comparison']['negated'])

    def test_comma_predicates_do_not_inherit_a_prohibition(self):
        for text, allowed in [
            ('\u7981\u6b62\u4e8c\u6bb5\u8df3\uff0c\u81ea\u52a8\u653b\u51fb\u9ed8\u8ba4\u5f00\u542f\u3002', '\u81ea\u52a8\u653b\u51fb\u9ed8\u8ba4\u5f00\u542f'),
            ('\u81ea\u52a8\u653b\u51fb\u9ed8\u8ba4\u5f00\u542f\uff0c\u4e8c\u6bb5\u8df3\u9ed8\u8ba4\u5173\u95ed\u3002', '\u81ea\u52a8\u653b\u51fb\u9ed8\u8ba4\u5f00\u542f'),
            ('Disable double jump, the weapon can use automatic attacks.', 'the weapon can use automatic attacks'),
            ('Double jump is disabled, the weapon fires automatically.', 'the weapon fires automatically'),
            ('No double jump, automatic attacks are enabled.', 'automatic attacks are enabled'),
        ]:
            with self.subTest(text=text):
                rows = lookup(self.reader, text)
                self.assertTrue(find(rows, 'o:double_jump')['comparison']['negated'])
                proof = find(rows, 'm:auto_fire')['comparison']
                self.assertEqual(span(text, proof), allowed)
                self.assertFalse(proof['negated'])
                self.assertEqual(proof['relation'], 'related')

        for text in ('\u4e8c\u6bb5\u8df3\u9ed8\u8ba4\u5173\u95ed\uff0c\u51b2\u523a\u6d88\u8017\u4f53\u529b\u3002', 'No double jump, dash costs stamina.'):
            with self.subTest(text=text):
                proof = find(lookup(self.reader, text), 'o:dash')['comparison']
                self.assertFalse(proof['negated'])

    def test_question_is_scoped(self):
        for statement, question in (('\u53ef\u4ee5\u4e8c\u6bb5\u8df3\u3002', '\u662f\u5426\u5e94\u8be5\u589e\u52a0\u4f53\u529b\u6d88\u8017\uff1f'),
                                    ('Double jump is enabled. ', 'Should we add a stamina cost?')):
            for text in (statement + question, question + ' ' + statement.rstrip()):
                with self.subTest(text=text):
                    proof = find(lookup(self.reader, text), 'o:double_jump')['comparison']
                    self.assertEqual(proof['relation'], 'related')
                    self.assertFalse(proof['question'])
                    self.assertNotIn('?', span(text, proof))
        for text in ('\u4e8c\u6bb5\u8df3\uff1f', 'Double jump?', '\u53ef\u4ee5\u4e8c\u6bb5\u8df3\u5417\uff1f', 'Should we allow double jump?'):
            with self.subTest(text=text):
                row = find(lookup(self.reader, text), 'o:double_jump')
                self.assertTrue(row['comparison']['question'])
                self.assertEqual(row['comparison']['relation'], 'insufficient')
                self.assertFalse(any(m['same_fragment_match'] for m in row['maps']))

    def test_disabled_or_removed_does_not_corroborate(self):
        for suffix, inputs in {
            'o:double_jump': ('\u89d2\u8272\u4e0d\u5177\u5907\u4e8c\u6bb5\u8df3\u80fd\u529b', '\u79fb\u9664\u4e8c\u6bb5\u8df3\u529f\u80fd', '\u4e8c\u6bb5\u8df3\u5df2\u88ab\u79fb\u9664', '\u53d6\u6d88\u4e8c\u6bb5\u8df3',
                              'Double jump is prohibited.', 'Double jump is unavailable.',
                              'Double jump was removed.', 'Remove double jump.', 'Double jump is denied.'),
            'm:auto_fire': ('\u5173\u95ed\u81ea\u52a8\u653b\u51fb', '\u73a9\u5bb6\u4e0d\u5e94\u81ea\u52a8\u653b\u51fb', '\u81ea\u52a8\u653b\u51fb\u5df2\u5173\u95ed',
                            'Automatic attacks are turned off.', 'Turn off automatic attacks.', 'Automatic attacks are off.'),
        }.items():
            for text in inputs:
                with self.subTest(text=text):
                    row = find(lookup(self.reader, text), suffix)
                    self.assertTrue(row['comparison']['negated'])
                    self.assertEqual(row['comparison']['relation'], 'insufficient')
                    self.assertFalse(any(m['same_fragment_match'] for m in row['maps']))
                    for item in row['maps']:
                        if item['body_match']:
                            self.assertTrue(item['comparison']['negated'])

    def test_contrast_and_positive_controls(self):
        for text in ('\u7981\u6b62\u4e8c\u6bb5\u8df3\uff0c\u5141\u8bb8\u81ea\u52a8\u653b\u51fb', '\u4e8c\u6bb5\u8df3\u5df2\u5173\u95ed\uff0c\u4f46\u4ecd\u53ef\u81ea\u52a8\u653b\u51fb',
                     'Double jump is prohibited, but automatic attacks are enabled.',
                     'No double jump, automatic attacks are enabled.'):
            with self.subTest(text=text):
                rows = lookup(self.reader, text)
                self.assertTrue(find(rows, 'o:double_jump')['comparison']['negated'])
                self.assertEqual(find(rows, 'm:auto_fire')['comparison']['relation'], 'related')
        for text, slug in [('\u53d6\u6d88\u5728\u5efa\u8ba2\u5355\u5168\u989d\u8fd4\u6b3e', 'c:queue_refund'), ('\u6b66\u5668\u81ea\u52a8\u653b\u51fb\uff0c\u65e0\u9700\u73a9\u5bb6\u9010\u6b21\u89e6\u53d1\u3002', 'm:auto_fire'),
                           ('Weapons fire automatically without pressing a button.', 'm:auto_fire')]:
            self.assertFalse(find(lookup(self.reader, text), slug)['comparison']['negated'])

    def test_operations_and_embedded_conditions_are_not_exclusions(self):
        for text, slug in [
            ('\u53d6\u6d88\u5f53\u524d\u62db\u5f0f\u8f6c\u5165\u4e0b\u4e00\u62db', 'g:combo-chain-system'),
            ('\u79fb\u9664\u961f\u9996\u65f6\u5168\u989d\u9000\u6b3e\u3002', 'c:queue_refund'),
            ('\u5224\u65ad\u5355\u4f4d\u5f53\u524d\u80fd\u5426\u770b\u5230\u6307\u5b9a\u76ee\u6807\u3002', 'o:line_of_sight_detection'),
            ('Remove surface layers to expose buried content.', 'm:excavate'),
        ]:
            with self.subTest(text=text):
                proof = find(lookup(self.reader, text), slug)['comparison']
                self.assertFalse(proof['question'] or proof['negated'])
                self.assertEqual(proof['relation'], 'related')

    def test_reviewed_alternatives_are_local_to_a_complete_statement(self):
        for rule, question in [('\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\u3002', '\u80fd\u5426\u4e8c\u6bb5\u8df3\uff1f'),
                               ('Reject pickup when inventory is full.', 'Should we allow double jump?')]:
            for text in (rule + ' ' + question, question + ' ' + rule):
                with self.subTest(text=text):
                    row = find(lookup(self.reader, text), 'o:inventory_limit')
                    self.assertEqual([v['relation'] for v in row['alternatives']], ['equivalent', 'different_effect'])
                    self.assertTrue(all(span(text, v) == rule[:-1] for v in row['alternatives']))
        for text in ('\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\uff1f', '\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\uff0c\u4f46\u81ea\u52a8\u653e\u5165\u4ed3\u5e93', 'Reject pickup when inventory is full?',
                     'Reject pickup when inventory is full, but send it to storage.'):
            self.assertNotIn('alternatives', find(lookup(self.reader, text), 'o:inventory_limit'))

    def test_different_actors_do_not_supply_a_recovery_rule(self):
        for text in ('\u5efa\u9020\u4e00\u5ea7\u70ae\u5854\u3002\u95ea\u907f\u540e\u51b7\u5374\u4e09\u79d2\u3002', '\u70ae\u5854\u4e0d\u80fd\u79fb\u52a8\u3002\u73a9\u5bb6\u7684\u51b2\u523a\u6709\u51b7\u5374\u65f6\u95f4\u3002',
                     '\u70ae\u5854\u5f00\u706b\uff0c\u4eba\u7269\u51b2\u523a\u8fdb\u5165\u51b7\u5374\u3002', 'Turrets cost 50 gold. The healing spell has a cooldown.',
                     'The turret fires, but the dash has a cooldown.', 'Turrets fire. Dash has a cooldown.'):
            with self.subTest(text=text):
                for channel in ('map', 'auto'):
                    rows = lookup(self.reader, text, channel=channel, scope='atom_attack_cooldown')
                    for row in rows:
                        for item in row['maps']:
                            if item['ref'] == query.evidence_r5.RECOVERY:
                                self.assertFalse(item['body_match'])
                                self.assertEqual(item['comparison']['basis'], 'linked')

    def test_reviewed_recovery_has_its_own_span(self):
        for text, expected, piece in [
            ('\u4ec5\u5f00\u706b\u7684\u70ae\u5854\u8fdb\u5165\u51b7\u5374\u3002\u8981\u6539\u4f24\u5bb3\u5417\uff1f', 'equivalent', '\u4ec5\u5f00\u706b\u7684\u70ae\u5854\u8fdb\u5165\u51b7\u5374'),
            ('Should we allow a dash? All turrets share a cooldown.', 'different_effect',
             'All turrets share a cooldown'),
            ('\u6bcf\u5ea7\u70ae\u5854\u5404\u81ea\u51b7\u5374\u3002\u666e\u901a\u653b\u51fb\u6709\u4e09\u79cd\u3002', 'equivalent', '\u6bcf\u5ea7\u70ae\u5854\u5404\u81ea\u51b7\u5374'),
        ]:
            with self.subTest(text=text):
                row = lookup(self.reader, text, scope='atom_attack_cooldown', channel='map')[0]['maps'][0]
                self.assertEqual(row['comparison']['relation'], expected)
                self.assertEqual(span(text, row['comparison']), piece)
        for text in ['\u6240\u6709\u70ae\u5854\u5171\u4eab\u51b7\u5374\uff0c\u9664\u975e\u5347\u7ea7', 'Only the firing turret enters recovery?',
                     'All turrets share a cooldown unless upgraded.']:
            proof = lookup(self.reader, text, scope='atom_attack_cooldown')[0]['maps'][0]['comparison']
            self.assertNotEqual(proof['basis'], 'reviewed')
            self.assertEqual(proof['relation'], 'insufficient')


class VocabularyErrors(unittest.TestCase):
    def test_missing_and_malformed_word_table(self):
        pin = query.identity('v2.14', 'author')
        request = dict(schema=query.REQUEST, reader_id=pin['reader_id'],
                       items=[dict(command='query', id='a', text='Double jump')])
        # Use an isolated installation. Never remove the working catalog's vocabulary.
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / 'kb'
            scripts = root / 'capabilities/l2r1'
            scripts.mkdir(parents=True)
            for name in (*query.FILES, 'pins-r5.json'):
                if name != 'concepts.psv':
                    (scripts / name).write_bytes((query.HERE / name).read_bytes())
            for name in ('manifest.json', 'v2.14/author/receipt.json', 'l2-r5/author/revision.json',
                         'l2-r5/author/bilingual.json.gz', 'l2-r5/author/bilingual-migration.json'):
                path = root / 'releases' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((query.catalog.RELEASES / name).read_bytes())
            cli = [sys.executable, '-B', '-X', 'utf8', str(scripts / 'query.py'),
                   '--version', 'v2.14', '--mode', 'author']
            for raw, status in ((None, 'snapshot_missing'), (b'bad', 'snapshot_corrupt'),
                                (b'', 'snapshot_corrupt'), (b'\xff', 'snapshot_corrupt'),
                                ((query.HERE / 'concepts.psv').read_bytes(), 'ok')):
                if raw is not None:
                    (scripts / 'concepts.psv').write_bytes(raw)
                for action in (['--identity'], ['--request', '-']):
                    with self.subTest(status=status, action=action):
                        proc = subprocess.run(cli + action, capture_output=True, timeout=25,
                                              input=json.dumps(request).encode('utf-8'))
                        self.assertEqual(proc.returncode, 0 if status == 'ok' else 2, proc.stderr[-300:])
                        self.assertFalse(proc.stderr)
                        out = json.loads(proc.stdout.decode('utf-8'))
                        self.assertEqual(out['status'], status)
                        if status != 'ok':
                            self.assertNotIn('items', out)
                        else:
                            self.assertEqual(out['identity'], pin)
