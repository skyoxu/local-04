"""Typed candidate admission before ranking and pagination. ADR-0044."""
from collections import defaultdict
from dataclasses import replace
import re

from evidence import observations, unsafe
from reader import check, comparison, norm
from senses import GUARDS, ROUTES, TERMS, WEAK, clauses, frames

HAN = re.compile(r"[\u3400-\u9fff]")
PREFIX = re.compile(r"^(work|作品|mechanism|机制)\s*[:：]\s*(.*)$", re.I | re.S)
QUOTED = re.compile(r"《([^》]+)》|“([^”]+)”|\"([^\"]+)\"")
TOKEN = re.compile(r"[a-z0-9]+", re.I)
TYPES = {"title": 8, "alias": 5, "translation": 6, "capability": 4, "identifier": 9}


class Index:
    def __init__(self, reader):
        self.reader = reader
        self.terms = defaultdict(list)
        self.english = defaultdict(set)
        self.han = defaultdict(set)
        self.works = defaultdict(set)
        self.by_work = defaultdict(list)
        self.scopes = {}
        self.ids = {}
        self.context = {}
        self.summaries = defaultdict(list)
        self.definition_maps = defaultdict(set)
        for edge in reader.view["edges"]:
            if edge["kind"] == "uses_definition":
                self.definition_maps[edge["to"]].add(edge["from"])
        for ref, node in reader.nodes.items():
            if node["level"] not in ("L1", "L2", "L3"):
                continue
            self.ids[node["id"]] = ref
            parents = node["parents"]
            if node.get("entry", {}).get("details", {}).get("task"):
                parents = parents[:1]
            self.scopes[ref] = {reader.view["documents"][key]["source"] for key in parents}
            self.context[ref] = set(re.findall("[a-z]{5,}", norm(node["summary"])))
            self.index_node(ref, node)

    def index_node(self, ref, node):
        aliases = node["aliases"]
        if "map" in node:
            # The pinned GDI converter stores the slug and display title in slots 1 and 2.
            check(aliases[:2] == [node["mechanic_slug"], node["map"]])
            check(aliases[2].endswith(" Gameplay Map"))
            if node["map_type"] == "game":
                self.by_work[node["map"]].append(ref)
                for key in (aliases[1], aliases[2], aliases[2].removesuffix(" Gameplay Map")):
                    self.works[norm(key)].add(node["map"])
            aliases = aliases[:1] + aliases[3:]
        values = [(node["title"], "title", False), (node["id"], "identifier", False)]
        values += [(s, "alias", False) for s in aliases]
        values += [(s, "translation", True) for s in node.get("translations", ())]
        for term in self.reader.search_terms.get(ref, ()):
            values.append((term["title"], "capability", False))
            values.extend((s, "capability", True) for s in term.get("translations", ()))
        seen = set()
        for label, role, cross in values:
            token = norm(label)
            if not token or (token, cross) in seen:
                continue
            seen.add((token, cross))
            self.terms[token].append((ref, label, role, cross))
            if HAN.search(token):
                self.han[token[0]].add(token)
            else:
                self.english[token.split()[0]].add(token)
        # A complete source statement can still be looked up. A substring cannot.
        if "map" not in node and len(node["summary"].split()) >= 5:
            self.summaries[norm(node["summary"])].append(ref)

    def intent(self, text):
        prefix = PREFIX.match(text)
        if prefix:
            key, raw = prefix.groups()
            check(bool(raw.strip()))
            return ("work" if key.casefold() in ("work", "作品") else "term"), raw.strip(), set()
        works = set()

        def quoted(match):
            name = norm(next(x for x in match.groups() if x))
            if name in self.works:
                works.update(self.works[name])
                return " "
            return match.group()

        body = QUOTED.sub(quoted, text).strip()
        intro = re.match(r"^([^:：|\n]+)[:：|]\s*(.*)$", body, re.S)
        if intro and norm(intro[1]) in self.works:
            works.update(self.works[norm(intro[1])])
            body = intro[2]
        # A capitalized work can disambiguate an independently named mechanism.
        if not works:
            words = list(TOKEN.finditer(body))
            for start in range(len(words)):
                for end in range(min(len(words), start + 12), start, -1):
                    name = " ".join(m.group().casefold() for m in words[start:end])
                    if name not in self.works or not body[words[start].start()].isupper():
                        continue
                    rest = body[words[end-1].end():].strip()
                    if end - start > 1 or (start == 0 and norm(rest) in self.terms and len(norm(rest).split()) >= 2):
                        works.update(self.works[name])
                        body = body[:words[start].start()] + " " + body[words[end-1].end():]
                        return "body", body.strip(), works
        return "body", body.strip(), works

    def labels(self, q):
        tokens = set()
        for word in set(q.split()):
            tokens.update(self.english.get(word, ()))
        for char in set(HAN.findall(q)):
            tokens.update(self.han.get(char, ()))
        padded = " " + q + " "
        for token in sorted(tokens):
            if (token in q if HAN.search(token) else " " + token + " " in padded):
                yield token

    def names(self, clause, q, kind, cross, active):
        for token in self.labels(q):
            exact = token == q
            tag = GUARDS.get(token)
            if kind == "term" and not exact:
                continue
            if kind == "body":
                if token in self.works and tag not in active:
                    continue
                if tag and tag not in active:
                    if not exact or tag in WEAK or token == "dot":
                        continue

            for ref, label, role, translated in self.terms[token]:
                if translated and not cross:
                    continue
                if role == "identifier" and (not exact or clause.casefold() != label.casefold()):
                    continue
                if kind == "body" and tag in active:
                    continue
                if kind == "body" and not exact and not tag and " " not in token and not HAN.search(token):
                    # A common standalone label needs independent evidence in this
                    # clause. Use content words from the public definition only.
                    support = self.context[ref] & set(q.split())
                    support.discard(token)
                    if len(support) < 2:
                        continue
                    yield ref, 74, label, "context", [token, *sorted(support)[:3]]
                    continue
                score = (100 if exact else 70) + TYPES[role] + min(len(token), 24)
                yield ref, score, label, role, [token]

    def behaviors(self, active, works):
        for tag, evidence in active.items():
            for name in ROUTES[tag]:
                ref = self.ids.get(name)
                if not ref:
                    continue
                yield ref, 116, self.reader.nodes[ref]["title"], "behavior", evidence
                if works:
                    for candidate in self.definition_maps.get(ref, ()):
                        node = self.reader.nodes[candidate]
                        if node["map"] in works:
                            yield candidate, 111, node["title"], "behavior", evidence

    def candidates(self, text, cross):
        kind, body, works = self.intent(text)
        q = norm(body)
        if kind == "work":
            for slug in sorted(self.works.get(q, ())):
                for ref in self.by_work[slug]:
                    yield ref, 100, slug, "work", [slug], slug
            return
        if not q or (kind == "body" and q in self.works):
            return
        if body in self.ids and "." in body:
            yield self.ids[body], 140, body, "identifier", [body], None
        for ref in self.summaries.get(q, ()):
            if kind == "body":
                yield ref, 125, body, "statement", [q], None
        for tag, labels in TERMS.items():
            specific = (" " in q or HAN.search(q) and len(q) >= 4) and q not in self.terms
            if (kind == "term" or specific) and q in labels and (cross or not HAN.search(q)):
                for ref, _, label, _, evidence in self.behaviors({tag: [q]}, set()):
                    yield ref, 119, label, "term", evidence, None
        if kind == "body":
            for ref, node in self.reader.comparands.items():
                verdict = comparison(text, ref, node)["relation"]
                if verdict in ("equivalent", "different_effect"):
                    yield ref, 180 if verdict == "equivalent" else 170, text, "reviewed", [q], None
        for clause in ([body] if kind == "term" else clauses(body, cross)):
            local = norm(clause)
            active = {tag: words for tag, words in frames(clause)
                      if not unsafe(tag, clause)} if kind == "body" else {}
            streams = (self.names(clause, local, kind, cross, active), self.behaviors(active, works))
            for stream in streams:
                for ref, score, label, role, evidence in stream:
                    slug = self.reader.nodes[ref].get("map")
                    work = slug if slug in works else None
                    yield ref, score + (45 if work else 0), label, role, evidence, work

    def scoped(self, text, profile, level):
        cross = profile == "D"
        for candidate in self.candidates(text, cross):
            yield (*candidate, None)
        if level != "L2":
            return
        kind, body, _ = self.intent(text)
        if kind != "body" or not body or norm(body) in self.works:
            return
        line_offset = text.count("\n") - body.count("\n") if text.endswith(body) else 0
        for fact in observations(body, cross):
            if line_offset:
                fact = replace(fact, lines=tuple(n + line_offset for n in fact.lines))
            ref = self.ids.get(fact.name)
            if not ref:
                continue
            role = "behavior" if fact.strength == "strong" else "context"
            score = 128 if role == "behavior" else 65
            if len(fact.lines) == 2:
                score -= 3
            yield ref, score, self.reader.nodes[ref]["title"], role, list(fact.signals), None, fact

    def query(self, text, level, profile, source, limit):
        hits = {}
        for ref, score, label, role, evidence, work, fact in self.scoped(text, profile, level):
            node = self.reader.nodes[ref]
            if node["level"] != level or source and source not in self.scopes[ref]:
                continue
            key = (-score, node.get("quality") == "template", ref, label, role)
            if ref not in hits or key < hits[ref][0]:
                hits[ref] = (key, evidence, work, fact)
        ranked = sorted(hits.values())
        results = []
        for (_, _, ref, label, role), signals, work, fact in ranked[:limit]:
            node = self.reader.describe(ref)
            if role == "work":
                proof = dict(relation="insufficient", reason="Work lookup only. No mechanism asserted.")
            elif role == "reviewed" or ref in self.reader.comparands:
                proof = comparison(text, ref, self.reader.comparands.get(ref, node))
            else:
                proof = dict(relation="related", reason="Candidate only. Check scope, conditions and effects.")
            proof.update(basis=role, signals=signals, work=work)
            strength = {"work": "work", "context": "reference", "reviewed": "reviewed"}.get(role, "strong")
            proof.update(strength=strength, candidate_only=role != "reviewed")
            if fact:
                proof.update(fact.proof())
                proof["relation"] = "related"
            results.append(dict(node=node, matched=label, comparison=proof))
        status = "zero_hit" if not hits else "hit" if len(hits) == 1 else "multiple"
        return dict(status=status, total=len(hits), text=text, level=level, profile=profile,
                    source=source or "all", limit=limit, matches=results,
                    comparison=results[0]["comparison"]["relation"] if results else "insufficient",
                    unresolved="unknown" if not hits or results[0]["comparison"]["strength"] in ("work", "reference") else "review")
