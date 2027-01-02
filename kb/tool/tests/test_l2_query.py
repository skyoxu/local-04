"""Behavioral retrieval and independent map evidence. ADR-0040, ADR-0067, ADR-0070."""
import unittest

from kb.capabilities.l2r1.query import Reader


class Retrieval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader('v2.14', 'author')

    def search(self, text, **kw):
        return self.reader.one(dict(command='query', id='probe', text=text, **kw))

    def first(self, text, **kw):
        return self.search(text, **kw)['matches'][0]

    def test_paraphrases(self):
        cases = {
            'o:double_jump': ['\u89d2\u8272\u5728\u7a7a\u4e2d\u8fd8\u80fd\u518d\u8df3\u4e00\u6b21', 'Jump again while airborne.',
                              '\u79bb\u5f00\u5730\u9762\u540e\u8fd8\u53ef\u4ee5\u518d\u53d1\u52a8\u4e00\u6b21\u8df3\u8dc3\u3002\u5229\u7528\u989d\u5916\u4e00\u6b21\u8d77\u8df3\u8c03\u6574\u7a7a\u4e2d\u8def\u7ebf\u3002'],
            'm:auto_fire': ['\u6b66\u5668\u81ea\u52a8\u653b\u51fb\uff0c\u65e0\u9700\u73a9\u5bb6\u9010\u6b21\u89e6\u53d1\u3002', 'Weapons fire automatically at enemies.',
                            '\u73a9\u5bb6\u4e0d\u9700\u8981\u6bcf\u6b21\u6309\u952e\uff0c\u6b66\u5668\u4f1a\u81ea\u52a8\u653b\u51fb\u654c\u4eba'],
            'm:energy_card': ['\u51fa\u724c\u9700\u8981\u6d88\u8017\u80fd\u91cf', 'Playing cards costs energy.'],
            'm:strike_range': ['\u76ee\u6807\u5728\u653b\u51fb\u8303\u56f4\u5185\u624d\u80fd\u51fa\u624b', 'Only attack if the target is within range.'],
            'o:inventory_limit': ['\u80cc\u5305\u5df2\u6ee1\u65f6\uff0c\u7269\u54c1\u7559\u5728\u539f\u5730\u3002', 'The inventory is full.'],
            'o:wall_jump': ['\u78b0\u5230\u5899\u58c1\u540e\u53ef\u4ee5\u8e6c\u5899\u8d77\u8df3', 'Leap off a wall.'],
        }
        for slug, phrases in cases.items():
            for text in phrases:
                with self.subTest(text=text):
                    row = self.first(text)
                    self.assertTrue(row['ref'].startswith('definition.' + slug + '@'), row['ref'])
                    self.assertTrue(row['candidate_only'])
                    self.assertIn('definition', row['paths'])

    def test_body_only_map_search(self):
        for text in ('\u53d6\u5f97\u7b2c\u4e8c\u7ebf\u5708\u540e\u53ef\u4e8c\u6bb5\u8df3\uff0c\u63a5\u89e6\u5730\u9762\u6216\u5899\u9762\u91cd\u7f6e\u6b21\u6570\u3002',
                     'Second Coil unlocks a second jump that resets on ground or wall contact.'):
            row = self.first(text, channel='map')
            self.assertEqual(row['paths'], ['map'])
            instance = row['maps'][0]
            self.assertEqual(instance['scope'], 'afterglow')
            self.assertEqual(instance['definition'], row['ref'])
            self.assertEqual(instance['comparison']['basis'], 'body')
            self.assertEqual(instance['pointer'], 'L59-L84')
            self.assertEqual(instance['provenance'][0]['source'], 'a2z')
            self.assertEqual(row['comparison']['strength'], 'reference')
        row = self.first('Nightmare bosses guard dream keys for next worlds.', channel='map')
        self.assertEqual(row['maps'][0]['scope'], '40-winks')
        self.assertEqual(row['maps'][0]['quality'], 'curated')
        self.assertIn('zh', row['maps'][0])

    def test_two_channels_and_scope(self):
        row = self.first('Second Coil unlocks a second jump that resets on ground or wall contact.')
        self.assertEqual(row['paths'], ['definition', 'map'])
        self.assertEqual(row['maps'][0]['scope'], 'afterglow')
        self.assertEqual(self.search('\u4e8c\u6bb5\u8df3', scope='chroma_bastion')['matches'], [])
        self.assertEqual(self.search('Double Jump', scope='nonexistent')['matches'], [])
        self.assertFalse(self.first('\u4f4e\u91cd\u529b\u533a\u57df')['maps'])
        self.assertEqual(self.first('\u4e8c\u6bb5\u8df3', channel='definition')['paths'], ['definition'])
        self.assertEqual(self.first('\u7a7a\u4e2d\u518d\u8df3')['ref'], self.first('Double Jump')['ref'])

    def test_template_and_paging(self):
        title = 'Boss-Gated Progression'
        row = self.first(title, channel='definition', map_limit=1)
        self.assertEqual(row['maps'][0]['quality'], 'curated')
        self.assertGreater(row['available_maps'], row['selected_maps'])
        again = self.first(title, channel='definition', map_limit=1, map_offset=row['next_map_offset'])
        self.assertNotEqual(row['maps'][0]['ref'], again['maps'][0]['ref'])
        self.assertEqual(again['maps'][0]['quality'], 'curated')
        row = self.first(title, scope='007-agent-under-fire')
        self.assertEqual(row['maps'][0]['quality'], 'template')

    def test_polarity_and_no_guessing(self):
        for text in ('\u4e0d\u80fd\u4e8c\u6bb5\u8df3', 'Do not allow a double jump', '\u7981\u6b62\u81ea\u52a8\u653b\u51fb', 'No automatic attacks'):
            row = self.first(text)
            self.assertEqual(row['comparison']['relation'], 'insufficient')
            self.assertTrue(row['comparison']['negated'])
        for text in ('inventory full', '\u80cc\u5305\u5df2\u6ee1\u65f6\u7269\u54c1\u7559\u5728\u539f\u5730'):
            self.assertEqual(self.first(text)['comparison']['relation'], 'insufficient')
        for text in ('zzqvmxx', '!!!', 'the and a', '\u4eca\u5929\u5929\u6c14\u6674\u6717'):
            self.assertEqual(self.search(text)['status'], 'zero_hit')

    def test_recovery_contrast_is_scoped(self):
        for term, expected in [('Only the firing turret enters recovery.', 'equivalent'),
                               ('\u4ec5\u5f00\u706b\u7684\u70ae\u5854\u8fdb\u5165\u51b7\u5374\u3002', 'equivalent'),
                               ('\u6240\u6709\u70ae\u5854\u5171\u4eab\u51b7\u5374', 'different_effect'),
                               ('All turrets share a cooldown.', 'different_effect')]:
            row = self.first(term, scope='atom_attack_cooldown')
            self.assertIn('cooldown_time@', row['ref'])
            self.assertEqual(row['maps'][0]['comparison']['relation'], expected)
            self.assertNotEqual(row['comparison']['relation'], 'equivalent')

    def test_inventory_alternatives(self):
        for term in ('\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305', 'Reject pickup when inventory is full'):
            row = self.first(term)
            self.assertEqual(row['comparison']['relation'], 'insufficient')
            self.assertEqual({v['ref'].split('@')[0]: v['relation'] for v in row['alternatives']},
                             {'inventory.reject_full': 'equivalent', 'inventory.destroy_excess': 'different_effect'})
        self.assertNotIn('alternatives', self.first('\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\u4f46\u81ea\u52a8\u653e\u5165\u4ed3\u5e93'))

    def test_relations(self):
        title = self.first('Boss-Gated Progression')['ref']
        items = self.reader.one(dict(id='r', command='relations', ref=title, direction='in',
                                     kind='prerequisites', limit=2))
        self.assertGreater(items['total'], 0)
        for edge in items['relations']:
            self.assertEqual(edge['to'], title)
            self.assertEqual(edge['kind'], 'prerequisites')
            self.assertTrue(edge['pointer'])
            self.assertEqual(edge['source']['key'], edge['key'])
            self.assertTrue(edge['candidate_only'])
            self.assertTrue(edge['neighbor']['zh']['title'])
        ref = 'map.007-agent-under-fire/decoupled-aim-control@0.1.0'
        items = self.reader.one(dict(id='r', command='relations', ref=ref, direction='out'))
        self.assertTrue(items['relations'])
        self.assertEqual(items['relations'][0]['quality'], 'template')
        self.assertEqual(items['relations'][0]['kind'], 'depends_on')

    def test_negation_is_local(self):
        for text in ('\u4e0d\u80fd\u4e8c\u6bb5\u8df3\uff0c\u4f46\u5141\u8bb8\u81ea\u52a8\u653b\u51fb\u3002', 'Do not double jump, but allow automatic attacks.'):
            rows = self.search(text)['matches']
            proofs = {m['zh']['title']: m['comparison'] for m in rows}
            self.assertEqual(proofs['\u4e8c\u6bb5\u8df3']['relation'], 'insufficient')
            self.assertEqual(proofs['\u81ea\u52a8\u653b\u51fb']['relation'], 'related')
            self.assertLessEqual(proofs['\u4e8c\u6bb5\u8df3']['input_span'][1], proofs['\u81ea\u52a8\u653b\u51fb']['input_span'][0])
        rows = self.search('\u51fb\u4e2d\u540e\u7acb\u523b\u6263\u8840\u3002\u9053\u5177\u5728\u53e6\u4e00\u5904\u6bcf\u79d2\u5237\u65b0\u3002')['matches']
        for row in rows:
            self.assertFalse({'effect:damage', 'condition:periodic'} <= set(row['comparison'].get('signals', [])))

    def test_comparisons_and_short_terms(self):
        for text in ('Only the firing turret enters recovery?', '\u6240\u6709\u70ae\u5854\u5171\u4eab\u51b7\u5374\uff0c\u9664\u975e\u5347\u7ea7'):
            row = self.first(text, scope='atom_attack_cooldown')['maps'][0]
            self.assertEqual(row['comparison']['relation'], 'insufficient')
        self.assertIn('wall_jump@', self.first('\u89e6\u5899\u540e\u518d\u8df3\u4e00\u6b21')['ref'])
        self.assertIn('double_jump@', self.first('\u4e8c\u8fde\u8df3')['ref'])
        self.assertIn('auto_target@', self.first('\u9760\u8fd1\u540e\u81ea\u52a8\u9501\u5b9a\u654c\u4eba')['ref'])
        self.assertIn('auto_fire@', self.first('\u6b66\u5668\u4f1a\u81ea\u5df1\u5411\u654c\u4eba\u5c04\u51fb')['ref'])
        self.assertIn('reload@', self.first('\u5b50\u5f39\u6253\u5149\u540e\u8981\u88c5\u5f39')['ref'])
        self.assertIn('damage_over_time@', self.first('\u8e29\u5230\u5ca9\u6d46\u6bcf\u79d2\u6263\u8840')['ref'])
        self.assertIn('variable_jump_height@', self.first('\u6309\u4f4f\u8df3\u8dc3\u952e\u8d8a\u4e45\u8df3\u5f97\u8d8a\u9ad8')['ref'])
        self.assertIn('card-draw-hand-management@', self.first('\u6bcf\u56de\u5408\u5f00\u59cb\u65f6\u62bd\u4e00\u5f20\u724c\u3002')['ref'])
        self.assertEqual(self.first('\u80cc\u5305')['comparison']['relation'], 'insufficient')
        self.assertEqual(self.first('\u81ea\u52a8\u62fe\u53d6\u7269\u54c1')['comparison']['relation'], 'insufficient')
        self.assertFalse(any('dash@' in m['ref'] for m in self.search('\u81ea\u52a8\u5f00\u706b')['matches']))

    def test_independent_evidence(self):
        row = self.first('A newly attached part starts firing immediately.', channel='map')
        self.assertEqual(row['paths'], ['map'])
        self.assertTrue(row['maps'][0]['body_match'])
        self.assertFalse(row['maps'][0]['same_fragment_match'])
        mention = self.first('\u7a7a\u4e2d\u53ef\u4ee5\u518d\u8df3\u4e00\u6b21')
        self.assertTrue(mention['maps'][0]['same_fragment_match'])
        row = self.first('Boss-Gated Progression', scope='007-agent-under-fire')
        self.assertFalse(row['maps'][0]['same_fragment_match'])
        self.assertEqual(self.first('\u5669\u68a6\u9996\u9886\u5b88\u62a4\u7740\u901a\u5f80\u4e0b\u4e00\u4e2a\u4e16\u754c\u7684\u94a5\u5319',
                                    channel='map')['maps'][0]['scope'], '40-winks')

    def test_template_body_without_known_game(self):
        text = 'Low TTK raises stakes on mistakes.'
        for channel in ('auto', 'map'):
            row = self.first(text, channel=channel, map_limit=1)
            self.assertIn('depletable-health-pool@', row['ref'])
            self.assertEqual(row['maps'][0]['summary'], text)
            self.assertTrue(row['maps'][0]['body_match'])
            self.assertEqual(row['maps'][0]['quality'], 'curated')
        name = 'Decoupled Aim Control'
        row = self.first(name, channel='definition')
        self.assertTrue(all(m['quality'] == 'curated' for m in row['maps']))
        retrieved = self.first(row['summary'], channel='map', map_limit=1)
        self.assertEqual(retrieved['ref'], row['ref'])
        self.assertTrue(retrieved['maps'][0]['body_match'])
        self.assertEqual(retrieved['maps'][0]['quality'], 'template')
        self.assertFalse(retrieved['maps'][0]['same_fragment_match'])
        self.assertGreater(retrieved['available_maps'], retrieved['selected_maps'])
