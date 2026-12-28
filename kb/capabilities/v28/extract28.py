"""Independently trace each fact to the pinned, licensed parent. ADR-0045."""
from pathlib import Path
from build25 import add_edge, check, digest, excerpt, fingerprint

HERE = Path(__file__).resolve().parent
# Other secondary excerpts are prerequisites, analogies or contrasts.
# Keep them on their own L3 records, never as positive L2 provenance.
ADDITIONAL = {"refocus": "play.half_beat_bell", "history": "play.u003_acting_human_again",
              "reset_scope": "play.seamline"}


def records(name):
    for line in (HERE / (name + ".psv")).read_text("utf8").splitlines():
        yield line.split("|")


def expand(view, files, index, stats):
    author = view["mode"] == "author"
    allowed = {"ogm", "glb", "gdi", "genres"} | ({"a2z"} if author else set())
    check(set(view["sources"]) == allowed)
    nodes = view["nodes"]
    ids = {node["id"]: ref for ref, node in nodes.items()}
    delta = []

    def add(name, level, title, origin, key, pointer, quote, summary, **fields):
        check(name not in ids and quote.strip())
        ref = ids[name] = name + "@0.1.0"
        node = dict(id=name, version="0.1.0", level=level, title=title, scope=nodes[origin]["scope"],
                    parents=fields.pop("parents", [key]), pointer=pointer, quote=quote, summary=summary, aliases=[], **fields)
        node["sha256"] = fingerprint(node)
        nodes[ref] = node
        source = view["documents"][key]["source"]
        stats["levels"][level] += 1
        stats["sources"][source][level] += 1
        delta.append(dict(ref=ref, origin=origin, key=key, pointer=pointer, sha256=node["sha256"]))
        return ref

    for file in (["common", "author"] if author else ["common"]):
        facts = list(records(file + "-facts"))
        used = 0
        for row in records(file):
            slug, title, zh, cap, summary, boundary, kind, cn, en, shared, similarity, clue, distinction = row
            spans = [r[1:] for r in facts if r[0] == slug]
            check(spans and ids[cap] in nodes)
            for i, (name, lines, fact) in enumerate(spans, 1):
                base = ids[name]
                key, = nodes[base]["parents"]
                doc = view["documents"][key]
                check(doc["source"] in {"ogm", "glb", "a2z"} and nodes[base]["level"] == "L2")
                check(digest(files["objects/" + doc["sha256"]]) == doc["sha256"])
                pointer, quote = excerpt(files, doc, lines)
                if i == 1:
                    check((doc["source"] == "a2z") == (file == "author"))
                    parents = [key]
                    if slug in ADDITIONAL:
                        other = ADDITIONAL[slug]
                        check(other in {name for name, _, _ in spans})
                        second, = nodes[ids[other]]["parents"]
                        check(second != key and view["documents"][second]["source"] == "a2z" and author)
                        parents.append(second)
                    ref = add("definition.c:" + slug, "L2", title, base, key, pointer, quote, summary,
                              parents=parents, translations=[zh], review_notes=[boundary])
                    add_edge(view, base, ref, "uses_definition", key, pointer, fact)
                    add_edge(view, ref, ids[cap], "supports", key, pointer, summary)
                    example = dict(kind=kind, origin="constructed", description=dict(zh=cn, en=en),
                                   similarity=dict(zh=shared, en=similarity), distinction=dict(zh=clue, en=distinction))
                    check(kind in {"insufficient", "different"} and ref not in index["counterexamples"])
                    index["counterexamples"][ref] = dict(definition_sha256=nodes[ref]["sha256"],
                                                          parents=parents, examples=[example])
                claim = add(f"claim.combo.{slug}.{i}", "L3", fact, base, key, pointer, quote, fact, review="checked")
                add_edge(view, ref, claim, "detail", key, pointer, fact)
                add_edge(view, base, claim, "detail", key, pointer, fact)
                used += 1
        check(used == len(facts))
    check(len(delta) == (42 if author else 4))
    return delta
