"""Compose candidate-only v3 with frozen v2 and the author-mode capability graph. ADR-0051."""
from copy import deepcopy
from io import BytesIO
import json
from zipfile import ZipFile

from .admin_sources import inventory
from .candidate_pack import GUIDE, PRESET, SK, load_candidates
from .catalog import load_catalog
from .contracts import ROOT, canonical, digest, parse, require
from .guide_projection import check_card
from .mechanic_profile import validate_profile
from .paths import checked, directory

VERSION = "3.0.0"
PIN = "f1616dba81b90100c110d6704bae0f9303434de33f4b1df096af09b283f52ebb"


def verified(root, name, expected):
    raw = checked(root, name).read_bytes()
    require(digest(raw) == expected, f"candidate data drift: {name}")
    return raw


def read_pack(root):
    folder = checked(root, "mechanics/v3")
    m = parse(verified(folder, "manifest.json", PIN))
    require(m["version"] == VERSION and m["h2_eligible"] is False, "unexpected edition")
    require(inventory(folder) == set(m["files"]) | {"manifest.json"}, "unexpected pack inventory")
    verified(ROOT, "contracts/local-kb-mechanic-profile.v3.schema.json", m["profile_schema_sha256"])
    parts = {name: parse(verified(folder, name, sha)) for name, sha in m["files"].items()}
    pin = m["snapshot_id"]
    verified(root, f"snapshots/{pin}/catalog.json", m["catalog_sha256"])
    catalog = load_catalog(root, pin)
    base = {}
    for row in catalog["entries"]:
        if row["kind"] not in (GUIDE, "module", "recipe"):
            continue
        require(row["lifecycle"] == "candidate" and row["archive_state"] == "present", "bad source")
        verified(root, directory(row) + "/entry.json", row["entry_sha256"])
        for name, sha in row["files"].items():
            verified(root, name, sha)
        base[row["ref"]] = row
    return m, parts, base


def check_guides(parts, base):
    labels = parts["steam.json"]["labels"]
    originals = parts["original-guides.json"]
    guides = {r: a for r, a in base.items() if a["kind"] == GUIDE}
    covered = set()
    for ref, row in guides.items():
        card = row["details"]["design"]
        require(row["facets"]["primary_eligible"] is False and
                row["details"]["role"] == "reference-only", "guide role")
        check_card(row, card, labels)
        if ref in originals:
            require(all(card[k] == v for k, v in originals[ref].items()), "guide overlay drift")
        covered.update(card["primary"])
    require(covered == labels.keys() and originals.keys() <= guides.keys(), "missing guide")
    return guides


def check_links(guides, skeletons, links):
    seen = set()
    for link in links:
        g, sk = link["guide"], link["skeleton"]
        require(g in guides and sk in skeletons and (g, sk) not in seen, "invalid association")
        seen.add((g, sk))
        review = guides[g]["details"]["design"]["review"]
        require(any(t["section"] == link["section"] and t["rule"] == link["anchor"]
                    for t in review), "incorrect guide anchor")
        require(link["basis"] in {"conditional", "inferred"} and link["condition"].strip()
                and link["limit"].strip(), "unqualified editorial link")
    return seen


def candidate(ref, data, profile, deps):
    defaults = dict(clock=profile["time"]["mode"], movement=profile["motion_physics"]["backend"],
                    input_owner=profile["input"]["owner"], camera=profile["camera"]["mode"],
                    zoom=profile["camera"]["zoom"])
    details = dict(scope=data["scope"], defaults=defaults, dependencies=data["dependencies"],
                   conflicts=data["conflicts"], design_boundary=data["design_boundary"],
                   role=data["role"], coexistence="distinct_state_owner")
    return dict(ref=ref, id=ref.split("@")[0], kind=PRESET if deps else SK, title=data["title"],
                entry_sha256=digest(canonical(data)), details=details, dependencies=deps,
                lifecycle="candidate", facets={"primary_eligible": False})


def expand_profiles(parts, rows, profiles):
    extensions = parts["extensions.json"]
    require(extensions.keys() == profiles.keys(), "missing v2 extension")
    for ref, overlay in extensions.items():
        for axis, fields in overlay.items():
            require(not fields.keys() & profiles[ref][axis].keys(), "base profile overwritten")
            profiles[ref][axis].update(fields)
    additions = parts["skeletons.json"]
    for ref, data in additions.items():
        p = data["profile"]
        require(ref not in rows and ref == "skeleton." + p["integration"]["owner"] + "@0.3.0"
                and data["role"] in ("loop", "support"), "invalid skeleton identity")
        require(data["dependencies"] == [s["name"] for s in p["integration"]["slots"] if s["required"]],
                "missing host resources")
        profiles[ref] = p
        rows[ref] = candidate(ref, data, p, [])
    for ref, preset in parts["presets.json"].items():
        parent, axis, name = preset["base"], preset["axis"], preset["key"]
        require(parent in additions and (axis, name) in {
            ("space", "cell_size"), ("camera", "zoom"), ("time", "fixed_hz")
        } and ref not in rows, "invalid preset target")
        p = deepcopy(profiles[parent])
        require(p[axis][name] != preset["value"], "empty override")
        p[axis][name] = preset["value"]
        profiles[ref] = p
        data = dict(additions[parent], profile=p, title=preset["title"], role="preset",
                    override=preset, design_boundary=preset["condition"])
        rows[ref] = candidate(ref, data, p, [parent])
        rows[ref]["details"]["override"] = preset
    for p in profiles.values():
        validate_profile(p, expanded=True)


def check_capabilities(root, manifest, graph, skeletons):
    folder = checked(root, "releases/v2.6/author")
    receipt = parse(verified(folder, "receipt.json", manifest["capability_receipt_sha256"]))
    raw = verified(folder, "bundle.zip", receipt["zip_sha256"])
    require(receipt["mode"] == "author", "wrong capability mode")
    with ZipFile(BytesIO(raw)) as z:
        data = z.read("view.json")
    require(digest(data) == receipt["view_sha256"], "capability view mismatch")
    view = json.loads(data)
    require(view["mode"] == "author" and view["snapshot_id"] == receipt["snapshot_id"],
            "capability snapshot mismatch")
    edges = {(e["from"], e["to"]) for e in view["edges"] if e["kind"] == "supports"}
    caps = graph["capabilities"]
    require(caps.keys() == skeletons and all(caps.values()), "missing capability link")
    require({r for refs in caps.values() for r in refs} == graph["definitions"].keys(),
            "unbound capability")
    for ref, binding in graph["definitions"].items():
        node = view["nodes"].get(ref)
        require(node and node["level"] == "L1" and node["sha256"] == binding["sha256"] and
                node["title"] == binding["title"] and
                node["entry"]["details"]["behavior"] == binding["behavior"], "L1 drift")
        for example in binding["examples"]:
            require((example, ref) in edges and view["nodes"][example]["level"] == "L2",
                    "invalid supporting example")
    return receipt["snapshot_id"]


def check_adapters(graph, skeletons, base):
    for src, targets in graph["adapters"].items():
        require(src in skeletons or base.get(src, {}).get("kind") == "recipe", "unknown source")
        for edge in targets:
            ref = edge["ref"]
            target = base.get(ref)
            require(target and edge["condition"].strip(), "unknown implementation")
            if src in skeletons:
                role = {"ui.score_display": "display_only", "ui.result_pulse": "feedback_only",
                        "recipe.timer_score_display": "wiring_example"}
                require(role.get(target["id"]) == edge["role"], "implementation scope")
            else:
                require(edge["role"] == "requires" and ref in base[src]["dependencies"],
                        "invalid recipe dependency")


def load_expanded(root):
    manifest, parts, base = read_pack(root)
    header, rows, profiles, old = load_candidates(root, manifest["base_version"])
    guides = check_guides(parts, base)
    rows.update(guides)
    expand_profiles(parts, rows, profiles)
    sk = {r for r, a in rows.items() if a["kind"] == SK}
    links = parts["associations.json"]
    pairs = check_links(guides, sk, links)
    require(not pairs.intersection((x["guide"], x["skeleton"]) for x in old), "duplicate link")
    links = old + links
    require({x["guide"] for x in links} == guides.keys() and
            {x["skeleton"] for x in links} == sk, "incomplete candidate graph")
    graph = parts["connections.json"]
    snapshot = check_capabilities(root, manifest, graph, sk)
    check_adapters(graph, sk, base)
    header.update(version=VERSION, schema=manifest["schema"], manifest_sha256=PIN,
                  snapshot_id=manifest["snapshot_id"], capability_snapshot=snapshot,
                  capability_mode="author", capability_receipt_sha256=manifest["capability_receipt_sha256"])
    return header, rows, profiles, links, graph

def trace(ref, rows, links, graph):
    """One-hop joins in either direction; no inferred adoption or execution edge."""
    edges = []
    for link in links:
        edges.append(dict(source=link["guide"], target=link["skeleton"], relation="guide", evidence=link))
    for name, row in rows.items():
        if row["kind"] == PRESET:
            edges.append(dict(source=name, target=row["dependencies"][0], relation="preset"))
    for sk, caps in graph["capabilities"].items():
        edges.extend(dict(source=sk, target=cap, relation="related_capability") for cap in caps)
    for cap, node in graph["definitions"].items():
        edges.extend(dict(source=example, target=cap, relation="supports") for example in node["examples"])
    for sk, items in graph["adapters"].items():
        edges.extend(dict(source=sk, target=item["ref"], relation=item["role"],
                          condition=item["condition"]) for item in items)
    found = [e for e in edges if ref in (e["source"], e["target"])]
    require(found, "unknown fixed reference")
    caps = {node for edge in found for node in (edge["source"], edge["target"])
            if node in graph["definitions"]}
    return dict(ref=ref, edges=found, definitions={c: graph["definitions"][c] for c in sorted(caps)})
