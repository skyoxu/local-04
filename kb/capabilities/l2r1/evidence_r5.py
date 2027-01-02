"""Provenance, reviewed contrasts and opt-in examples. ADR-0040, ADR-0045, ADR-0070, ADR-0071."""
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import re
from zipfile import ZipFile

if __package__:
    from . import catalog, fragments, recall
    from .recall import norm
else:
    import catalog
    import fragments
    import recall
    from recall import norm


def examples(version, mode, graph, identity):
    """Read data only. Never import or run code from a baseline ZIP."""
    path = catalog.RELEASES / version / mode
    pin = catalog.checked_json((path / 'receipt.json').read_bytes(), identity['receipt_sha256'])
    raw = (path / 'bundle.zip').read_bytes()
    if sha256(raw).hexdigest() != identity['zip_sha256'] or pin['zip_sha256'] != identity['zip_sha256']:
        raise ValueError('Baseline digest mismatch')
    with ZipFile(BytesIO(raw)) as arc:
        data = catalog.checked_json(arc.read('counterexamples.json'), pin['counterexamples_sha256'])
    if data['schema'] != 'local-counterexamples.v1' or any(
            data[k] != pin[k] or data[k] != identity[k] for k in ('snapshot_id', 'filter_sha256', 'mode')):
        raise ValueError('Example binding mismatch')
    if data['catalog_version'] != pin['catalog_version']:
        raise ValueError('Example version mismatch')
    for ref, entry in data['counterexamples'].items():
        node = graph['nodes'][ref]
        if entry['definition_sha256'] != node['sha256'] or entry['parents'] != node['parents']:
            raise ValueError('Example source mismatch')
    return data['counterexamples']


def source(graph, key):
    document = graph['documents'][key]
    return dict(document, license=graph['sources'][document['source']]['license'])


def describe(index, ref):
    graph = index.graph
    node = graph['nodes'][ref]
    result = catalog.describe(graph, ref, index.targets, index.links)
    result.update(candidate_only=True, sha256=node['sha256'], scope=node.get('scope'),
                  provenance=[source(graph, key) for key in node['parents']])
    if ref in index.targets and ref not in graph['zh']:
        # GDI has an English source. Do not present the definition as a translated instance.
        result.update(zh={'title': result['definition_title_zh']}, zh_title_source='definition')
    for key in ('review_notes', 'quote', 'phase', 'role', 'domain'):
        if key in node:
            result[key] = node[key]
    return result


def alternative_effects(graph, text, hit):
    # Only a complete, matched sentence can authorize a reviewed effect.
    spans = {h.span for h in hit.parts() if not h.question}
    results = []
    for start, end, question in fragments.sentences(text):
        part = fragments.fragment(text, start, end, question)
        if part.span in spans and not part.question:
            results.extend(inventory_cases(graph, part))
    return results


def inventory_cases(graph, part):
    # English mirrors of the reviewed Chinese capacity cases, with no inferred destination.
    translated = {
        'reject pickup when inventory is full': '\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305',
        'reject when inventory is full': '\u80cc\u5305\u6ee1\u65f6\u62d2\u6536',
        'destroy excess when inventory is full': '\u80cc\u5305\u6ee1\u65f6\u9500\u6bc1',
        'destroy when inventory is full': '\u80cc\u5305\u6ee1\u65f6\u9500\u6bc1',
    }
    value = norm(part.text)
    statement = translated.get(value, value)
    cases = []
    for ref in ('inventory.reject_full@0.1.0', 'inventory.destroy_excess@0.1.0'):
        for case in graph['nodes'][ref]['comparisons']:
            if statement in case['statements']:
                cases.append(dict(ref=ref, relation=case['relation'], candidate_only=True,
                                  statement=statement, basis='reviewed', field='comparisons', input_span=list(part.span),
                                  provenance=[source(graph, key) for key in graph['nodes'][ref]['parents']]))
    return cases


# Retain the bilingual recovery-scope rules from v2.4, independent of retired Task and L3 IDs.
def turret_context(text):
    q = norm(text)
    en = re.search(r"\bturrets?\b", q) and re.search(r"\b(?:cooldown|cool down|recovers?|recovery)\b", q)
    zh = re.search(r"\u70ae\u5854|\u70ae\u53f0", q) and re.search(r"\u51b7\u5374|\u6062\u590d", q)
    if not (en or zh):
        return None
    # Do not interpret an unreviewed exception, negation, timing claim or question as established.
    if re.search(r"\d|\u662f\u5426|\u9664\u975e|\u53ef\u80fd|\u5982\u679c|[?\uff1f]|\b(?:unless|maybe|could|if|might)\b", text.casefold()):
        return "insufficient"
    if zh:
        independent = re.fullmatch(r"(?:\u6bcf\u5ea7|\u6bcf\u4e2a|\u5404\u4e2a|\u5404\u5ea7)?(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5404\u81ea|\u72ec\u7acb|\u5206\u522b)(?:\u51b7\u5374|\u6062\u590d)", q)
        separate = re.fullmatch(r"(?:\u5355\u5ea7|\u4e00\u4e2a|\u4e00\u5ea7)(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5f00\u706b|\u5c04\u51fb)\u4e0d(?:\u5f71\u54cd|\u4f1a\u5f71\u54cd)\u5176\u4ed6(?:\u70ae\u5854|\u70ae\u53f0)\u7684\u51b7\u5374", q)
        shared = re.fullmatch(r"(?:\u4efb\u4e00|\u4e00\u5ea7|\u4efb\u610f\u4e00\u5ea7)(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5f00\u706b|\u5c04\u51fb)(?:\u4f1a)?\u4f7f(?:\u6240\u6709|\u5168\u90e8)(?:\u70ae\u5854|\u70ae\u53f0)(?:\u8fdb\u5165)?\u51b7\u5374", q)
        shared = shared or re.fullmatch(r"(?:\u6240\u6709|\u5168\u90e8)?(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5171\u4eab|\u5171\u7528|\u5168\u4f53)\u51b7\u5374", q)
    else:
        independent = re.fullmatch(r"(?:each|every) turret (?:recovers independently|has (?:its own|an independent) cooldown)", q)
        separate = re.fullmatch(r"firing (?:one|a) turret does not (?:put the others on cooldown|affect other turrets)", q)
        shared = re.fullmatch(r"(?:all )?turrets share (?:a |one )?cooldown|firing one turret puts all turrets on cooldown", q)
    if independent or separate:
        return "equivalent"
    return "different_effect" if shared else "insufficient"


RECOVERY = 'map.glb/atom_attack_cooldown/cooldown_time@1.1.0'


def check_recovery(graph, parts, instances):
    """A reviewed comparison requires the turret and its recovery in the same rule."""
    current = instances.pop(RECOVERY, None)
    ordinary = {h.span: h for h in current.parts()} if current else {}
    observations = []
    for part in parts:
        verdict = turret_context(part.text)
        if not verdict:
            continue
        if part.question or part.qualified:
            verdict = 'insufficient'
        elif norm(part.text) in (norm(graph['nodes'][RECOVERY]['summary']), norm(graph['zh'][RECOVERY]['summary'])):
            verdict = 'equivalent'
        if verdict in ('equivalent', 'different_effect'):
            hit = recall.Hit(1480, 'reviewed', 'recovery_scope', part.text, effect=verdict)
            observations.append(recall.observe(hit, part))
        elif part.span in ordinary:
            # Do not generate a new body hit or a reviewed score from an unknown verdict.
            observations.append(replace(ordinary[part.span], effect='insufficient'))
    if observations:
        instances[RECOVERY] = recall.combine(observations)


def detail(hit, ref, graph):
    proof = dict(hit.proof(), candidate_only=True)
    if ref == RECOVERY and hit.effect in ('equivalent', 'different_effect'):
        proof.update(strength='reviewed', relation=hit.effect, evidence=ref, pointer=graph['nodes'][ref]['pointer'])
    elif graph['nodes'][ref].get('comparisons'):
        proof.update(relation='insufficient', strength='reference')
    return proof


def comparison(hit, ref, graph):
    if hit is None:
        return dict(basis='linked', strength='reference', relation='insufficient', candidate_only=True)
    proof = detail(hit, ref, graph)
    if hit.pieces:
        proof['fragments'] = [detail(piece, ref, graph) for piece in hit.pieces]
    return proof
