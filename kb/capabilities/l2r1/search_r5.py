"""Join two independent evidence streams without inferring project claims. ADR-0067, ADR-0070, ADR-0071."""
from collections import defaultdict
from functools import cached_property

if __package__:
    from . import catalog, evidence_r5 as evidence, fragments, recall
else:
    import catalog
    import evidence_r5 as evidence
    import fragments
    import recall

KINDS = ('depends_on', 'prerequisites', 'synergies', 'conflicts', 'related')


def page(values, offset, limit):
    stop = offset + limit
    return values[offset:stop], stop if stop < len(values) else None


class Search:
    def __init__(self, graph, vocabulary):
        self.vocabulary = vocabulary
        self.graph = graph
        self.nodes = graph['nodes']
        self.index = catalog.Index(graph)
        self.links = defaultdict(list)
        self.support = defaultdict(list)
        for edge in graph['edges']:
            if edge['kind'] in KINDS:
                self.links[edge['from']].append(('out', edge))
                self.links[edge['to']].append(('in', edge))
            if edge['kind'] == 'supports':
                self.support[edge['from']].append(edge)

    @cached_property
    def corpora(self):
        return recall.indexes(self.index, self.vocabulary)

    def describe(self, ref):
        return evidence.describe(self.index, ref)

    def relations(self, ref, opts):
        kind, direction = opts.get('kind'), opts.get('direction', 'both')
        rows = [(side, edge) for side, edge in self.links.get(ref, ())
                if (not kind or kind == edge['kind']) and direction in ('both', side)]
        rows.sort(key=lambda row: (row[1]['kind'], row[0], row[1]['from'], row[1]['to'], row[1]['pointer']))
        selected, cursor = page(rows, opts.get('offset', 0), opts.get('limit', 10))
        result = []
        for side, edge in selected:
            neighbor = edge['to' if side == 'out' else 'from']
            result.append(dict(edge, direction=side, candidate_only=True, neighbor=self.describe(neighbor),
                               source=evidence.source(self.graph, edge['key'])))
        return dict(status='ok', ref=ref, total=len(rows), next_offset=cursor, relations=result)

    def select(self, owner, scope, matched=None):
        refs = [r for r in self.index.instances.get(owner, ()) if not scope or self.nodes[r]['scope'] == scope]
        # A Curated body that did not match cannot veto a matching Template in Map-only recall.
        available = len(refs)
        if matched is not None:
            refs = [r for r in refs if r in matched]
        curated = [r for r in refs if self.nodes[r]['quality'] == 'curated']
        return available, curated or refs

    def candidates(self, text, channel, scope):
        direct, bodies = self.corpora
        parts = fragments.split(text)
        definitions = direct.lookup(text, parts) if channel != 'map' else {}
        instances = bodies.lookup(text, parts) if channel != 'definition' else {}
        if channel != 'definition':
            evidence.check_recovery(self.graph, parts, instances)
        groups = set(definitions) | {self.index.targets[k] for k in instances}
        exact_names = {ref for ref, h in definitions.items() if h.basis in ('title', 'alias')}
        results = []
        for owner in sorted(groups):
            # A known title in an absent scope must not turn into an unrelated partial match.
            if exact_names and owner not in exact_names:
                continue
            hit = definitions.get(owner)
            count, eligible = self.select(owner, scope, None if hit else instances)
            if scope and not count:
                continue
            matches = {r: instances[r] for r in eligible if r in instances}
            if not hit and not matches:
                continue
            best = max((h.score for h in matches.values()), default=0)
            score = hit.score if hit else 0
            # Template prose, often identical to a definition, cannot corroborate it.
            same = max((h.score for r, h in matches.items() if self.corroborates(r, hit, h)), default=0)
            if same and hit.score < 1500 and same < 1500:
                score = max(score, same) + min(score, same) * .21
            score = max(score, best)
            if channel == 'auto' and not hit and best < 1400 and not scope:
                # A secondary action in an instance can describe a different mechanic.
                score *= .72
            # Linked examples never constitute additional search evidence.
            visible = eligible if hit else list(matches)
            visible.sort(key=lambda r: (-matches[r].score if r in matches else 0, r))
            results.append((score, owner, hit, count, visible, matches))
        results.sort(key=lambda row: (-row[0], row[1]))
        if not results:
            return []
        # Do not let an exact label in one sentence suppress another sentence's evidence.
        floors = {}
        candidates = []
        for row in results:
            score, _, hit, _, refs, bodies = row
            span = hit.span if hit else bodies[refs[0]].span
            floors.setdefault(span, min(800, score * .69))
            if score >= floors[span]:
                candidates.append(row)
        return candidates

    def corroborates(self, ref, definition, instance):
        return bool(definition and instance and not definition.weak and not instance.weak
                    and definition.span == instance.span and self.nodes[ref]['quality'] == 'curated'
                    and instance.basis != 'reviewed'
                    and self.nodes[ref]['summary'] != self.nodes[self.index.targets[ref]]['summary'])

    def present(self, row, opts):
        _, owner, hit, count, visible, matches = row
        text = opts['text']
        data = self.describe(owner)
        paths = (['definition'] if hit else []) + (['map'] if matches else [])
        selected, cursor = page(visible, opts.get('map_offset', 0), opts.get('map_limit', 3))
        maps = []
        for ref in selected:
            item = self.describe(ref)
            item['comparison'] = evidence.comparison(matches.get(ref), ref, self.graph)
            item['body_match'] = ref in matches
            item['same_fragment_match'] = self.corroborates(ref, hit, matches.get(ref))
            maps.append(item)
        data.update(paths=paths, comparison=evidence.comparison(hit, owner, self.graph),
                    available_maps=count, selected_maps=len(visible), matched_maps=len(matches),
                    next_map_offset=cursor, maps=maps)
        if hit and self.nodes[owner]['id'] == 'definition.o:inventory_limit':
            if alternatives := evidence.alternative_effects(self.graph, text, hit):
                data['alternatives'] = alternatives
        return data

    def query(self, opts):
        rows = self.candidates(opts['text'], opts.get('channel', 'auto'), opts.get('scope'))
        selected, cursor = page(rows, opts.get('offset', 0), opts.get('limit', 5))
        return dict(status='zero_hit' if not rows else 'hit' if len(rows) == 1 else 'multiple',
                    total=len(rows), next_offset=cursor, matches=[self.present(row, opts) for row in selected])
