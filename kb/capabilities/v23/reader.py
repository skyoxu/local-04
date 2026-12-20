"""Single-view offline reader, ADR-0043. The launcher supplies trusted pins."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

REQUEST = "local-capability.request.v2"
RESULT = "local-capability.result.v2"
VIEW = "local-capability.view.v2"
LEVELS = ("L0", "L1", "L2", "L3", "material")
SEMVER = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
REFERENCE = rf"[A-Za-z0-9][A-Za-z0-9_./:-]*@{SEMVER}"
MAX_RELATIONS = 512
KINDS = ("depends_on", "uses_definition", "supports", "preset", "detail", "contains",
         "related", "prerequisites", "synergies", "conflicts")
CODES = {"ok": 0, "batch": 0, "hit": 0, "multiple": 0, "zero_hit": 0,
         "invalid_request": 2, "no_catalog": 3, "snapshot_missing": 3, "snapshot_corrupt": 3,
         "id_missing": 4, "version_missing": 4, "unavailable": 4,
         "isolation_failed": 6, "reader_error": 7}


def digest(data):
    return sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def check(condition):
    if not condition:
        raise ValueError("invalid manifest or request")


def unique(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs))
    return result


def parse(data):
    value = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    canonical(value)
    return value


def valid(value, length=256):
    return type(value) is str and 0 < len(value) <= length and value.strip() == value


def fingerprint(value):
    return digest(canonical(value))


def validate(view):
    check(view["schema"] == VIEW and view["mode"] in ("author", "evaluation"))
    check(re.fullmatch("[a-f0-9]{64}", view["filter_sha256"]))
    check(view["snapshot_id"] == "kbc-" + fingerprint(
        {k: v for k, v in view.items() if k != "snapshot_id"})[:24])
    check(re.fullmatch(SEMVER, view["catalog_version"]))
    docs, nodes = view["documents"], view["nodes"]
    check(docs and nodes and len({n["id"] for n in nodes.values()}) == len(nodes))
    for key, doc in docs.items():
        check(key == doc["key"] and re.fullmatch("[a-f0-9]{64}", doc["sha256"]))
        check(doc["revision"] == view["sources"][doc["source"]]["revision"])
    for ref, n in nodes.items():
        check(valid(n["id"]) and re.fullmatch(SEMVER, n["version"]))
        check(ref == n["id"] + "@" + n["version"] and n["level"] in LEVELS)
        check(re.fullmatch(REFERENCE, ref))
        check(n["parents"] and set(n["parents"]) <= docs.keys())
        check(n["sha256"] == fingerprint({k: v for k, v in n.items() if k != "sha256"}))
        if n["level"] == "L1":
            check(n["lifecycle"] == "candidate")
    for edge in view["edges"]:
        check(edge["kind"] in KINDS and edge["from"] in nodes and edge["to"] in nodes)
        check(edge["key"] in docs and edge["pointer"])
        a, b = nodes[edge["from"]], nodes[edge["to"]]
        check(edge["key"] in a["parents"] or edge["key"] in b["parents"])
        if edge["kind"] == "depends_on":
            check(edge["map"] == a["map"] == b["map"] and edge["quality"] == a["quality"] == b["quality"])
        if edge["kind"] in ("detail", "supports", "preset"):
            target = {"detail": "L3", "supports": "L1", "preset": "L0"}[edge["kind"]]
            check(a["level"] == "L2" and b["level"] == target)
    supports = {(e["from"], e["to"], e["key"]) for e in view["edges"] if e["kind"] == "supports"}
    check(len(supports) == sum(e["kind"] == "supports" for e in view["edges"]))
    for decision in view["decisions"]:
        check(decision["key"] in docs and decision["instance"] in nodes)
        check(set(decision["targets"]) == set(decision["capabilities"]))
        for ref, target in decision["targets"].items():
            check(nodes[ref]["level"] == "L1" and target["parents"] == nodes[ref]["parents"])
            check(target["reason"] and (decision["instance"], ref, decision["key"]) in supports)
            check(decision["key"] in target["parents"] or target["decision"] == "linked")
    refs = view["changes"]["preserved"] + view["changes"]["added"]
    check(len(refs) == len(set(refs)))
    check(set(refs) == {ref for ref, node in nodes.items() if node["level"] == "L1"})
    check(len({d["key"] for d in view["decisions"]}) == len(view["decisions"]))


def norm(text):
    return " ".join(re.sub(r"[\W_]+", " ", text.casefold()).split())


def matches(text, terms, context):
    found = []
    for term in terms:
        token = norm(term)
        if not token or not re.search(r"[a-z\u3400-\u9fff]", token):
            continue
        if text == token:
            found.append((100, term))
        elif re.search(r"[\u3400-\u9fff]", token):
            if len(token) >= 2 and token in text:
                found.append((70 + min(len(token), 20), term))
        elif len(token) > 2 and " " + token + " " in " " + text + " ":
            found.append((70 + min(len(token), 20), term))
    if len(re.findall("[a-z]{3,}", text)) >= 2 and text in norm(context):
        found.append((60, text))
    return max(found, default=(0, ""))


def comparison(text, ref, node):
    # Only whole, reviewed statements can assert a behavioral comparison.
    for entry in node.get("comparisons", []):
        if norm(text) in map(norm, entry["statements"]):
            return dict(relation=entry["relation"], reason=entry["reason"], evidence=ref)
    if node.get("comparisons"):
        return dict(relation="insufficient", reason="No exact reviewed statement; destination unknown")
    return dict(relation="related", reason="Term or context match only")


class Reader:
    def __init__(self, view, directory):
        validate(view)
        self.view = view
        self.root = directory
        self.nodes = view["nodes"]
        self.links = defaultdict(list)
        self.associated = defaultdict(list)
        for edge in view["edges"]:
            a, b = edge["from"], edge["to"]
            self.links[a].append(("out", b, edge))
            self.links[b].append(("in", a, edge))
            if edge["kind"] in ("supports", "detail", "preset"):
                self.associated[a].append(b)
        self.search_terms = defaultdict(list)
        for edge in view["edges"]:
            if edge["kind"] == "supports" and edge.get("basis") in ("direct", "inherited", "definition"):
                self.search_terms[edge["from"]].append(self.nodes[edge["to"]])
        self.names = {r["id"] for r in self.nodes.values()}
        self.comparands = {r: self.nodes.get("variant." + r, n) for r, n in self.nodes.items()
                            if n.get("comparisons")}

    def describe(self, ref):
        row = self.nodes[ref]
        proof = []
        for key in row["parents"]:
            doc = self.view["documents"][key]
            proof.append({**doc, "license": self.view["sources"][doc["source"]]["license"]})
        return dict(row, ref=ref, provenance=proof, linked=self.associated.get(ref, []))

    def reopen(self, ref):
        node = self.describe(ref)
        evidence = []
        for doc in node["provenance"]:
            try:
                raw = (self.root / "objects" / doc["sha256"]).read_bytes()
            except OSError:
                return dict(status="unavailable")
            if digest(raw) != doc["sha256"]:
                return dict(status="snapshot_corrupt")
            evidence.append(dict(key=doc["key"], text=raw.decode("utf-8")))
        return dict(status="ok", node=node, originals=evidence)

    def neighbors(self, item, limit):
        ref = item["ref"]
        direction = item.get("direction", "both")
        kind = item.get("kind")
        offset = item.get("offset", 0)
        edges, seen = [], set()
        for side, other, edge in self.links.get(ref, []):
            if direction not in ("both", side) or kind and kind != edge["kind"]:
                continue
            identity = (side, other, edge["kind"])
            if identity not in seen:
                seen.add(identity)
                if len(seen) > offset and len(edges) < limit:
                    edges.append(dict(edge, direction=side, node=self.describe(other)))
        return dict(status="ok", total=len(seen), edges=edges, offset=offset)

    def query(self, item, limit):
        text = item["text"]
        level = item.get("level", "L2")
        profile = item.get("profile", "D")
        source = item.get("source")
        check(valid(text, 1024) and level in LEVELS and profile in ("C", "D"))
        check("source" not in item or source in ("gdi", "ogm", "glb", "genres", "a2z"))
        override = item.get("override")
        if "override" in item:
            check(level == "L0" and type(override) is dict and set(override) == {"scope", "dimension", "value"})
            check(all(valid(v) for v in override.values()))
        if level in ("L1", "L2", "L3"):
            if not hasattr(self, "_index"):
                from ranking import Index
                self._index = Index(self)
            return self._index.query(text, level, profile, source, limit)
        q = norm(text)
        ranked = []
        for ref, row in self.nodes.items():
            if row["level"] != level:
                continue
            parents = row["parents"]
            if row.get("entry", {}).get("details", {}).get("task"):
                parents = parents[:1]
            if source and not any(self.view["documents"][k]["source"] == source for k in parents):
                continue
            terms = [row["title"], row["id"], *row["aliases"]]
            if profile == "D":
                terms.extend(row.get("translations", []))
            for term_node in self.search_terms.get(ref, ()):
                terms.append(term_node["title"])
                if profile == "D":
                    terms.extend(term_node["translations"])
            reviewed = comparison(text, ref, self.comparands[ref]) if ref in self.comparands else {}
            score, term = matches(q, terms, row["summary"])
            if reviewed.get("relation") in ("equivalent", "different_effect"):
                score = 130 if reviewed["relation"] == "equivalent" else 120
                term = text
            if score:
                context = norm(row["summary"] + " " + row["scope"])
                extra = len(set(re.findall("[a-z]{3,}", q)) & set(re.findall("[a-z]{3,}", context)))
                ranked.append((-(score + min(extra, 8)), row.get("quality") == "template", ref, term))
        ranked.sort()
        results = []
        for _, _, ref, term in ranked[:limit]:
            node = self.describe(ref)
            compared = self.comparands.get(ref, node)
            result = dict(node=node, matched=term, comparison=comparison(text, ref, compared))
            if "override" in item and node["scope"] == override["scope"] and node["dimension"] == override["dimension"]:
                same = norm(override["value"]) in (norm(node["title"]), norm(node["summary"]))
                result["override"] = dict(override, differs=not same,
                                          source_value=node["summary"], decision="unresolved")
            results.append(result)
        status = "zero_hit" if not ranked else "hit" if len(ranked) == 1 else "multiple"
        return dict(status=status, total=len(ranked), text=text, level=level, profile=profile,
                    source=source or "all", limit=limit,
                    comparison="insufficient" if not ranked else results[0]["comparison"]["relation"],
                    matches=results, unresolved="unknown" if not results else "review")

    def one(self, item):
        token = None
        try:
            check(type(item) is dict and valid(item["id"]))
            token = item["id"]
            command = item["command"]
            allowed = {"query": {"text", "level", "profile", "source", "limit", "override"},
                       "open": {"ref"}, "relations": {"ref", "direction", "kind", "limit", "offset"}}
            check(set(item) <= {"id", "command"} | allowed[command])
            limit = item.get("limit", 10)
            maximum = MAX_RELATIONS if command == "relations" else 50
            check(type(limit) is int and 1 <= limit <= maximum)
            if command == "relations":
                check(item.get("direction", "both") in ("in", "out", "both"))
                check("kind" not in item or item["kind"] in KINDS)
                offset = item.get("offset", 0)
                check(type(offset) is int and 0 <= offset <= MAX_RELATIONS * 2)
            if command == "query":
                answer = self.query(item, limit)
            else:
                ref = item["ref"]
                check(valid(ref, 300) and re.fullmatch(REFERENCE, ref))
                if ref not in self.nodes:
                    name = ref.rsplit("@", 1)[0]
                    answer = dict(status="version_missing" if name in self.names else "id_missing")
                elif command == "open":
                    answer = self.reopen(ref)
                else:
                    answer = self.neighbors(item, limit)
        except (KeyError, ValueError, TypeError):
            answer = dict(status="invalid_request")
        return dict(answer, id=token)

    def run(self, request):
        header = {k: self.view[k] for k in ("mode", "snapshot_id", "filter_sha256")}
        result = dict(header, schema=RESULT, catalog_version=self.view["catalog_version"])
        if type(request) is not dict or request.get("schema") != REQUEST:
            return dict(result, status="invalid_request")
        if any(request.get(k) != header[k] for k in ("mode", "filter_sha256")):
            return dict(schema=RESULT, status="isolation_failed")
        if request.get("snapshot_id") != header["snapshot_id"]:
            return dict(schema=RESULT, status="snapshot_missing")
        body = {k: v for k, v in request.items() if k not in header and k != "schema"}
        if "items" not in body:
            return dict(result, **self.one(body))
        items = body["items"]
        if set(body) != {"items"} or type(items) is not list or not 1 <= len(items) <= 32:
            return dict(result, status="invalid_request")
        return dict(result, status="batch", items=[self.one(i) for i in items])


def execute(root, mode, expected, data):
    try:
        raw = (root / "view.json").read_bytes()
    except FileNotFoundError:
        return dict(schema=RESULT, status="no_catalog")
    except OSError:
        return dict(schema=RESULT, status="unavailable")
    try:
        view = parse(raw)
        if mode != view["mode"] or not view.get("filter_sha256"):
            return dict(schema=RESULT, status="isolation_failed")
        check(digest(raw) == expected)
        reader = Reader(view, root)
    except (KeyError, TypeError, ValueError, RecursionError):
        return dict(schema=RESULT, status="snapshot_corrupt")
    try:
        check(len(data) <= 1024 * 1024)
        request = parse(data)
    except (ValueError, RecursionError):
        return dict(schema=RESULT, status="invalid_request")
    return reader.run(request)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["author", "evaluation"], required=True)
    parser.add_argument("--view-sha256", required=True)
    args = parser.parse_args()
    try:
        response = execute(Path(__file__).resolve().parent, args.mode, args.view_sha256,
                           sys.stdin.buffer.read(1024 * 1024 + 1))
    except Exception:
        response = dict(schema=RESULT, status="reader_error")
    sys.stdout.buffer.write(canonical(response) + b"\n")
    sys.exit(CODES[response["status"]])
