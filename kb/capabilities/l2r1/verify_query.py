"""Offline audit of retained bilingual query bindings and coverage. ADR-0040, ADR-0070, ADR-0071."""
import argparse
from collections import Counter
import json
from time import perf_counter

if __package__:
    from . import query
else:
    import query

BASES = tuple('v2.' + str(n) for n in range(6, 15))
MODES = ('author', 'evaluation')
PINS = query.catalog.RELEASES / 'l2-query-v1.json'


def expected():
    return {v + '/' + m: query.identity(v, m) for v in BASES for m in MODES}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def definition_checks(reader, counts):
    search = reader.search
    for ref in search.index.titles:
        for locale, data in [('en', search.nodes), ('zh', search.graph['zh'])]:
            for field in ('title', 'summary'):
                hits = reader.one(dict(command='query', id='term', channel='definition',
                                       text=data[ref][field], limit=50, map_limit=1))
                rank = [h['ref'] for h in hits['matches']]
                check(ref in rank, (ref, field, locale, rank[:3]))
                counts['definition_' + field + '_' + locale] += 1
                counts['first_' + field + '_' + locale] += ref == rank[0]


def instance_checks(reader, counts):
    search = reader.search
    for ref, parent in search.index.targets.items():
        node = search.nodes[ref]
        for locale, data in [('en', search.nodes), ('zh', search.graph['zh'])]:
            if ref not in data:
                continue
            hits = reader.one(dict(command='query', id='body', channel='map', scope=node['scope'],
                                   text=data[ref]['summary'], limit=50, map_limit=1))
            rows = [row for row in hits['matches'] if row['ref'] == parent]
            check(len(rows) == 1 and rows[0]['paths'] == ['map'], (ref, locale, 'missing parent'))
            found = rows[0]['maps'][0]
            check(found['ref'] == ref and found['quality'] == node['quality'] and found['body_match'],
                  (ref, locale, 'wrong map'))
            counts['map_' + locale] += 1
    for ref in search.index.titles:
        available, chosen = search.select(ref, None)
        quality = {search.nodes[k]['quality'] for k in search.index.instances.get(ref, ())}
        if available:
            expected_quality = 'curated' if 'curated' in quality else 'template'
            check({search.nodes[k]['quality'] for k in chosen} == {expected_quality}, ref)
        else:
            counts['without_map'] += 1


def unscoped_checks(reader, counts):
    search = reader.search
    for locale, data in [('en', search.nodes), ('zh', search.graph['zh'])]:
        groups = {}
        for ref, parent in search.index.targets.items():
            if ref in data:
                key = data[ref]['summary']
                groups.setdefault(key, {}).setdefault(parent, set()).add(search.nodes[ref]['quality'])
        for text, targets in groups.items():
            rows = reader.one(dict(command='query', id='map', channel='map', text=text, limit=50, map_limit=1))
            observed = {r['ref']: r['maps'][0] for r in rows['matches']}
            for parent, qualities in targets.items():
                check(parent in observed, (parent, locale, 'unscoped parent'))
                expected_quality = 'curated' if 'curated' in qualities else 'template'
                check(observed[parent]['quality'] == expected_quality, (parent, locale, 'unscoped tier'))
            counts['unscoped_' + locale] += 1


def relation_checks(reader, counts):
    search = reader.search
    for root, outgoing in search.links.items():
        for side, edge in outgoing:
            check(root == edge['from' if side == 'out' else 'to'], 'Bad direction')
            check(edge['key'] in search.graph['documents'] and edge['pointer'], 'Bad origin')
            check(all(search.nodes[edge[k]]['level'] == 'L2' for k in ('from', 'to')), 'Non-L2 edge')
            if side == 'out':
                counts[edge['kind']] += 1
    for kind in query.search_r5.KINDS:
        check(counts[kind] > 0, kind)


def evidence_checks(reader, counts):
    """Use mechanisms present in both modes. Do not borrow examples from author."""
    for lang, tests in (
        ('zh', ('\u7981\u6b62\u7a7a\u4e2d\u8df3\u8dc3\u3002\u83b7\u5f97\u7fbd\u6bdb\u540e\u53ef\u4ee5\u4e8c\u6bb5\u8df3\u3002', '\u53ef\u4ee5\u4e8c\u6bb5\u8df3\u3002\u662f\u5426\u5e94\u8be5\u589e\u52a0\u4f53\u529b\u6d88\u8017\uff1f',
                '\u89d2\u8272\u4e0d\u5177\u5907\u4e8c\u6bb5\u8df3\u80fd\u529b', '\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\u3002\u80fd\u5426\u4e8c\u6bb5\u8df3\uff1f',
                '\u5efa\u9020\u4e00\u5ea7\u70ae\u5854\u3002\u95ea\u907f\u540e\u51b7\u5374\u4e09\u79d2\u3002', '\u6bcf\u5ea7\u70ae\u5854\u5404\u81ea\u51b7\u5374\u3002', '\u6240\u6709\u70ae\u5854\u5171\u4eab\u51b7\u5374\u3002')),
        ('en', ('Double jump is unavailable at first. After collecting the feather you can double jump.',
                'Double jump is enabled. Should we add a stamina cost?', 'Double jump is prohibited.',
                'Reject pickup when inventory is full. Should we allow double jump?',
                'Turrets cost 50 gold. The healing spell has a cooldown.',
                'Each turret has its own cooldown.', 'All turrets share a cooldown.')),
    ):
        def lookup(index, **options):
            counts['evidence_' + lang] += 1
            return reader.one(dict(command='query', id='rule', text=tests[index], **options))['matches']

        for index in range(3):
            row = next(h for h in lookup(index) if 'o:double_jump@' in h['ref'])
            proof = row['comparison']
            check(proof['negated'] == (index == 2) and not proof['question'], tests[index])
            check(proof['relation'] == ('insufficient' if index == 2 else 'related'), tests[index])
            if index == 0:
                first, second = proof['fragments']
                check(first['negated'] and first['relation'] == 'insufficient', tests[index])
                check(second['input_span'] == proof['input_span'] and not second['negated'], tests[index])
            if index == 2:
                check(not any(m['same_fragment_match'] for m in row['maps']), tests[index])
        row = next(h for h in lookup(3) if 'o:inventory_limit@' in h['ref'])
        check([v['relation'] for v in row['alternatives']] == ['equivalent', 'different_effect'], tests[3])
        options = dict(scope='atom_attack_cooldown', channel='map')
        check(not any(m['ref'] == query.evidence_r5.RECOVERY for h in lookup(4, **options)
                      for m in h['maps']), tests[4])
        for index, relation in ((5, 'equivalent'), (6, 'different_effect')):
            item = lookup(index, **options)[0]['maps'][0]
            check(item['ref'] == query.evidence_r5.RECOVERY and item['body_match']
                  and item['comparison']['relation'] == relation, tests[index])


def audit(version, mode, pin):
    start = perf_counter()
    reader = query.Reader(version, mode, pin['reader_id'])
    search = reader.search
    counts = Counter(counterexamples=len(reader.examples))
    check(('a2z' in search.graph['sources']) == (mode == 'author'), 'Scope mismatch')
    if mode == 'evaluation':
        check(not any(k.startswith('a2z:') for k in search.graph['documents']), 'Unexpected source')
        check(not any(k.startswith('map.a2z/') for k in search.index.targets), 'Unexpected map')
    evidence_checks(reader, counts)
    definition_checks(reader, counts)
    instance_checks(reader, counts)
    unscoped_checks(reader, counts)
    relation_checks(reader, counts)
    return dict(version=version, mode=mode, reader_id=pin['reader_id'],
                seconds=round(perf_counter() - start, 2), counts=dict(counts))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--full', action='store_true')
    cli.add_argument('--print-pins', action='store_true')
    args = cli.parse_args()
    if args.print_pins:
        print(json.dumps(expected(), sort_keys=True, indent=2))
        return
    pins = json.loads(PINS.read_text(encoding='utf-8'))
    check(pins == expected() and len({v['reader_id'] for v in pins.values()}) == 18, 'Pin mismatch')
    for v in BASES:
        for m in MODES:
            pin = pins[v + '/' + m]
            if args.full:
                result = audit(v, m, pin)
            else:
                reader = query.Reader(v, m, pin['reader_id'])
                result = dict(version=v, mode=m, reader_id=pin['reader_id'], examples=len(reader.examples))
            print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
