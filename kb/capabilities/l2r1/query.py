"""Pinned offline R5 search, re-open and one-hop relationships. ADR-0040, ADR-0069, ADR-0070, ADR-0071."""

import argparse
from copy import deepcopy
from functools import cached_property
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import BadZipFile
from zlib import error as ZlibError

if __package__:
    from . import catalog, evidence_r5, recall, search_r5
else:
    import catalog
    import evidence_r5
    import recall
    import search_r5

HERE = Path(__file__).resolve().parent
REQUEST = 'local04.l2-query.request.v1'
RESULT = 'local04.l2-query.result.v1'
FILES = ('catalog.py', 'query.py', 'search_r5.py', 'recall.py', 'fragments.py', 'evidence_r5.py', 'concepts.psv')
OPTIONS = {
    'query': {'text', 'channel', 'scope', 'limit', 'offset', 'map_limit', 'map_offset', 'examples'},
    'open': {'ref', 'examples'},
    'relations': {'ref', 'kind', 'direction', 'limit', 'offset'},
}
MAX_BYTES = 1024 * 1024


class RequestError(ValueError):
    def __init__(self, status='invalid_request'):
        self.status = status
        super().__init__(status)


def require(condition):
    if not condition:
        raise RequestError()


def string(value, maximum=256):
    return (type(value) is str and 0 < len(value) <= maximum and value.strip() == value
            and not any(ord(c) < 32 and c not in '\r\n\t' or 0xd800 <= ord(c) <= 0xdfff for c in value))


def validate(item):
    require(type(item) is dict and string(item.get('id')))
    action = item.get('command')
    require(type(action) is str and action in OPTIONS)
    require(set(item) <= OPTIONS[action] | {'id', 'command'})
    if action == 'query':
        require(string(item.get('text'), 1024))
        require(item.get('channel', 'auto') in ('auto', 'definition', 'map'))
        require('scope' not in item or string(item['scope']))
    else:
        require(string(item.get('ref')))
        require('kind' not in item or item['kind'] in search_r5.KINDS)
        require(item.get('direction', 'both') in ('in', 'out', 'both'))
    for name in ('limit', 'map_limit'):
        require(name not in item or type(item[name]) is int and 1 <= item[name] <= 50)
    for name in ('offset', 'map_offset'):
        require(name not in item or type(item[name]) is int and 0 <= item[name] <= 1000000)
    require('examples' not in item or type(item['examples']) is bool)


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode('utf-8')).hexdigest()


def binding(version, mode):
    folder, group, revision, manifest = catalog.resolve(version, mode, 'r5')
    pins = json.loads(catalog.PINS['r5'].read_text(encoding='utf-8'))
    receipt = catalog.checked_json((folder / 'revision.json').read_bytes(), pins[mode])
    binding = receipt['versions'][version]
    if binding['group'] != group or binding['revision'] != revision:
        raise ValueError('R5 receipt changed')
    original = catalog.RELEASES / version / mode / 'receipt.json'
    base = catalog.checked_json(original.read_bytes(), binding['receipt_sha256'])
    if base['mode'] != mode or any(base[k] != binding[k] for k in ('snapshot_id', 'zip_sha256')):
        raise ValueError('Source binding mismatch')
    files = {name: (HERE / name).read_text(encoding='utf-8') for name in FILES}
    vocabulary = recall.Vocabulary(files['concepts.psv'])
    code = {name: sha256(text.encode('utf-8')).hexdigest() for name, text in files.items()}
    pin = dict(version=version, mode=mode, revision=revision, graph_sha256=manifest['sha256'],
               rules_sha256=fingerprint(code), filter_sha256=base['filter_sha256'],
               snapshot_id=base['snapshot_id'], receipt_sha256=binding['receipt_sha256'],
               zip_sha256=binding['zip_sha256'], protocol=REQUEST)
    return dict(pin, reader_id='r5q-' + fingerprint(pin)), vocabulary


def identity(version, mode):
    return binding(version, mode)[0]


class Reader:
    def __init__(self, version, mode, expected=None):
        self.identity, vocabulary = binding(version, mode)
        if expected is not None and expected != self.identity['reader_id']:
            raise RequestError('reader_mismatch')
        revision, graph, _ = catalog.load(version, mode, 'r5')
        if revision != self.identity['revision'] or graph['filter_sha256'] != self.identity['filter_sha256']:
            raise ValueError('View binding mismatch')
        self.search = search_r5.Search(graph, vocabulary)

    @cached_property
    def examples(self):
        return evidence_r5.examples(self.identity['version'], self.identity['mode'],
                                    self.search.graph, self.identity)

    def _add_examples(self, node):
        data = self.examples.get(node['ref'])
        node['counterexamples'] = (dict(status='ok', **data) if data else dict(status='unknown'))

    def _one(self, item):
        action = item['command']
        if action == 'query':
            result = self.search.query(item)
            if item.get('examples'):
                for match in result['matches']:
                    self._add_examples(match)
        else:
            ref = item['ref']
            node = self.search.nodes.get(ref)
            levels = ('L2',) if action == 'relations' else ('L2', 'L1')
            if not node or node['level'] not in levels:
                result = dict(status='ref_missing', ref=ref)
            elif action == 'relations':
                result = self.search.relations(ref, item)
            else:
                found = self.search.describe(ref)
                found['support_evidence'] = list(self.search.support.get(ref, ()))
                if item.get('examples'):
                    self._add_examples(found)
                result = dict(status='ok', node=found)
        return deepcopy(dict(result, id=item['id'], command=action))

    def one(self, item):
        validate(item)
        return self._one(item)

    def run(self, request):
        require(type(request) is dict and set(request) == {'schema', 'reader_id', 'items'})
        require(request['schema'] == REQUEST and string(request['reader_id']))
        if request['reader_id'] != self.identity['reader_id']:
            raise RequestError('reader_mismatch')
        items = request['items']
        require(type(items) is list and 1 <= len(items) <= 32)
        for item in items:
            validate(item)
        require(len({item['id'] for item in items}) == len(items))
        require(sum(x.get('limit', 5) * x.get('map_limit', 3)
                    for x in items if x['command'] == 'query') <= 2500)
        return dict(schema=RESULT, status='ok', identity=self.identity.copy(), items=[self._one(x) for x in items])


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def parse(raw):
    require(len(raw) <= MAX_BYTES)
    try:
        return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    except (ValueError, RecursionError) as exc:
        raise RequestError() from exc


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--version', required=True)
    cli.add_argument('--mode', required=True, choices=('author', 'evaluation'))
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--identity', action='store_true')
    group.add_argument('--request', choices=('-',))
    group.add_argument('--query')
    group.add_argument('--open')
    group.add_argument('--relations')
    for name in ('scope', 'channel', 'direction', 'kind'):
        cli.add_argument('--' + name)
    for name in ('limit', 'offset', 'map-limit', 'map-offset'):
        cli.add_argument('--' + name, type=int)
    cli.add_argument('--examples', action='store_true', default=None)
    return cli


def execute(args):
    opts = {name: val for name, val in vars(args).items()
            if val is not None and name in set().union(*OPTIONS.values())}
    if args.request or args.identity:
        require(not opts)
    if args.request:
        body = parse(sys.stdin.buffer.read(MAX_BYTES + 1))
        require(type(body) is dict and string(body.get('reader_id')))
        return Reader(args.version, args.mode, body['reader_id']).run(body)
    reader = Reader(args.version, args.mode)
    if args.identity:
        return dict(schema=RESULT, status='ok', identity=reader.identity, items=[])
    action = next(k for k in OPTIONS if getattr(args, k) is not None)
    opts['text' if action == 'query' else 'ref'] = getattr(args, action)
    return reader.run(dict(schema=REQUEST, reader_id=reader.identity['reader_id'],
                           items=[dict(id='cli', command=action, **opts)]))


def main():
    try:
        result = execute(parser().parse_args())
    except RequestError as exc:
        result = dict(schema=RESULT, status=exc.status)
    except FileNotFoundError:
        result = dict(schema=RESULT, status='snapshot_missing')
    except (BadZipFile, ZlibError, EOFError, ValueError, OSError, KeyError, TypeError):
        result = dict(schema=RESULT, status='snapshot_corrupt')
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
    return 0 if result['status'] == 'ok' else 2


if __name__ == '__main__':
    sys.exit(main())
