"""Read-only access to revisions L2 R1 through R5. ADR-0040, ADR-0042, ADR-0045, ADR-0066, ADR-0067."""

import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RELEASES = HERE.parents[1] / "releases"
PINS = {"r1": HERE / "pins.json", "r2": HERE / "pins-r2.json", "r3": HERE / "pins-r3.json",
        "r4": HERE / "pins-r4.json", "r5": HERE / "pins-r5.json"}


def checked_json(raw, digest):
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Catalog digest mismatch")
    return json.loads(raw.decode("utf-8"))


def resolve(version, mode, revision="r5"):
    if revision not in PINS:
        raise ValueError("Unknown revision")
    pins = json.loads(PINS[revision].read_text(encoding="utf-8"))
    if mode not in ("author", "evaluation"):
        raise ValueError("Unknown mode")
    folder = RELEASES / ("l2-" + revision) / mode
    receipt = checked_json((folder / "revision.json").read_bytes(), pins[mode])
    if receipt["mode"] != mode or version not in receipt["versions"]:
        raise ValueError("Unknown version or mode mismatch")
    identity = receipt["versions"][version]
    source = json.loads((RELEASES / "manifest.json").read_text(encoding="utf-8"))[version + "/" + mode]
    if any(identity[k] != v for k, v in source.items()):
        raise ValueError("Source identity mismatch")
    group = identity["group"]
    return folder, group, identity["revision"], receipt["catalogs"][group]


def load(version, mode, release="r5"):
    folder, group, revision, manifest = resolve(version, mode, release)
    data = gzip.decompress((folder / (group + ".json.gz")).read_bytes())
    graph = checked_json(data, manifest["sha256"])
    raw = (folder / (group + "-migration.json")).read_bytes()
    routes = checked_json(raw.removesuffix(b"\n"), manifest["routes_sha256"])
    if graph["mode"] != mode or graph["schema"] != "local04.l2-" + release:
        raise ValueError("Invalid catalog")
    return revision, graph, routes


def capabilities(graph):
    links = defaultdict(set)
    for edge in graph["edges"]:
        if edge["kind"] == "supports":
            links[edge["from"]].add(edge["to"])
    return links


def describe(graph, ref, targets, links):
    node = graph["nodes"][ref]
    english = graph.get("en", {}).get(ref, node)
    result = dict(ref=ref, level=node["level"], title=english["title"], summary=english["summary"],
                  parents=node["parents"], pointer=node.get("pointer"))
    for field in ("candidate_only", "curation", "comparisons"):
        if field in node:
            result[field] = node[field]
    if ref in graph["zh"]:
        result["zh"] = graph["zh"][ref]
    if ref in targets:
        definition = targets[ref]
        result.update(definition=definition, definition_title_zh=graph["zh"][definition]["title"],
                      scope=node["scope"], quality=node["quality"], map_type=node["map_type"])
    result["capabilities"] = sorted(links[ref])
    return result


def assignments(graph):
    return {e["from"]: e["to"] for e in graph["edges"]
            if e["kind"] == "uses_definition" and e["from"].startswith("map.")}


def normalize(value):
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


class Index:
    def __init__(self, graph):
        self.graph = graph
        self.links = capabilities(graph)
        self.targets = assignments(graph)
        self.instances = defaultdict(list)
        self.titles = {}
        self.labels = {}
        for ref, dest in self.targets.items():
            self.instances[dest].append(ref)
        for ref, zh in graph["zh"].items():
            if not ref.startswith("definition."):
                continue
            row = graph["nodes"][ref]
            self.titles[ref] = {normalize(row["title"]), normalize(zh["title"])}
            names = [row["id"].split(":")[-1], *row["aliases"], *zh.get("aliases", [])]
            self.labels[ref] = self.titles[ref] | set(map(normalize, names))
            for cap in self.links[ref]:
                if cap in graph["zh"] and graph["nodes"][cap].get("candidate_only"):
                    self.labels[ref].update(normalize(text) for text in
                                            (graph["nodes"][cap]["title"], graph["zh"][cap]["title"]))

    def search(self, query, limit=10, scope=None, map_offset=0, offset=0):
        if min(map_offset, offset) < 0:
            raise ValueError("Offsets must be nonnegative")
        term = normalize(query)
        if not term or not 1 <= limit <= 50:
            raise ValueError("Provide a query and a limit between 1 and 50")
        definitions = {}
        instances = {}
        for ref, labels in self.labels.items():
            if term in self.titles[ref]:
                definitions[ref] = 0
            elif term in labels:
                definitions[ref] = 1
            elif any(term in label for label in labels):
                definitions[ref] = 2
            else:
                continue
            instances[ref] = [r for r in self.instances[ref]
                              if not scope or self.graph["nodes"][r]["scope"] == scope]
        ranked = sorted(d for d in definitions if not scope or instances[d])
        ranked.sort(key=definitions.get)
        rows = []
        for dest in ranked[offset:offset + limit]:
            maps = instances[dest]
            curated = [r for r in maps if self.graph["nodes"][r]["quality"] == "curated"]
            selected = sorted(curated or maps)
            result = describe(self.graph, dest, self.targets, self.links)
            result["available_maps"] = len(maps)
            result["selected_maps"] = len(selected)
            result["next_offset"] = offset + limit if offset + limit < len(ranked) else None
            stop = map_offset + limit
            result["next_map_offset"] = stop if stop < len(selected) else None
            result["maps"] = [describe(self.graph, r, self.targets, self.links)
                              for r in selected[map_offset:stop]]
            rows.append(result)
        return rows


def search(graph, query, limit=10, scope=None, map_offset=0, offset=0):
    return Index(graph).search(query, limit, scope, map_offset, offset)


def migrate(version, mode, release, ref, routes, graph):
    if ref in routes:
        return routes[ref]
    if release in ("r2", "r3", "r4", "r5") and ref.endswith("@1.0.0"):
        _, previous, _ = load(version, mode, "r1")
        revised = ref.removesuffix("@1.0.0") + "@1.1.0"
        if ref in previous["nodes"] and revised in graph["nodes"]:
            return [revised]
    raise ValueError("Unknown migration reference")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--mode", choices=("author", "evaluation"), required=True)
    parser.add_argument("--scope")
    parser.add_argument("--revision", choices=sorted(PINS), default="r5")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--map-offset", type=int, default=0)
    parser.add_argument("--limit", type=int, default=5)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--query")
    action.add_argument("--open", dest="ref")
    action.add_argument("--migrate")
    action.add_argument("--stats", action="store_true")
    args = parser.parse_args()
    if (args.scope is not None or args.map_offset or args.offset) and args.query is None:
        parser.error("Scope and offsets require --query")
    try:
        revision, graph, routes = load(args.version, args.mode, args.revision)
        if args.stats:
            data = graph["statistics"]
        elif args.migrate is not None:
            data = migrate(args.version, args.mode, args.revision, args.migrate, routes, graph)
        elif args.ref is not None:
            data = describe(graph, args.ref, assignments(graph), capabilities(graph))
            evidence = [e for e in graph["edges"] if e["from"] == args.ref and "basis_zh" in e]
            if evidence:
                data["support_evidence"] = evidence
        else:
            data = search(graph, args.query, args.limit, args.scope, args.map_offset, args.offset)
    except (KeyError, ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(revision=revision, mode=args.mode, result=data), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
