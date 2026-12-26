"""Read-only candidate joins over a fixed catalog, ADR-0033/34/48."""
from .admin_sources import check_dependencies, inventory, read_entries
from .catalog import load_catalog
from .contracts import ROOT, digest, parse, require
from .kinds.mechanics import filled
from .mechanic_profile import validate_profile
from .paths import checked, directory
from .mechanic_revision import check_defaults, check_preset, check_text

CURRENT = "2.0.0"
LEGACY = "1.0.0"
PACKS = {
    LEGACY: ("v1", "6a2172b71302ea23d120ba251c03f70e418eed5e3cfd88a0aca8a65592a25308"),
    CURRENT: ("v2", "f2675bc1cc146ae4739f0cc19c8d8ac120b021de9f3c725368b5856ea86ba92a"),
}
BASIS = "contracts/mechanic-guide-basis.v2.json"
SK = "mechanic-skeleton"
PRESET = "light-preset"
GUIDE = "type-guide"


def load_sources(root, folder, version=CURRENT):
    raw = checked(folder, "manifest.json").read_bytes()
    require(version in PACKS and digest(raw) == PACKS[version][1], "unrecognized candidate manifest")
    manifest = parse(raw)
    require(manifest["h2_eligible"] is False, "candidate scope only")
    require(manifest["version"] == version, "package version mismatch")
    schema = checked(ROOT, f"contracts/local-kb-mechanic-profile.{PACKS[version][0]}.schema.json")
    if version == CURRENT:
        require(digest(checked(ROOT, BASIS).read_bytes()) == manifest["guide_basis_sha256"],
                "guide policy drift")
    require(digest(schema.read_bytes()) == manifest["profile_schema_sha256"], "profile schema drift")
    files = inventory(folder)
    require(files == set(manifest["files"]) | {"manifest.json"}, "candidate inventory mismatch")
    for name, expected in manifest["files"].items():
        require(digest(checked(folder, name).read_bytes()) == expected, f"candidate drift: {name}")
    pin = manifest["snapshot_id"]
    path = checked(root, f"snapshots/{pin}/catalog.json")
    require(digest(path.read_bytes()) == manifest["catalog_sha256"], "candidate baseline drift")
    originals = {}
    for row in load_catalog(root, pin)["entries"]:
        if row["kind"] not in (SK, PRESET, GUIDE):
            continue
        require(row["lifecycle"] == "candidate" and row["archive_state"] == "present",
                "invalid source lifecycle")
        sources = {**row["files"], directory(row) + "/entry.json": row["entry_sha256"]}
        for name, expected in sources.items():
            require(digest(checked(root, name).read_bytes()) == expected, f"source drift: {name}")
        originals[row["ref"]] = row
    additions = read_entries(folder, files, ["public"])
    check_dependencies(additions)
    require(not originals.keys() & additions.keys(), "frozen entry replaced")
    require(all(a["kind"] == SK and a["lifecycle"] == "candidate" and
                a["maturity"] == "guidance" and a["archive_state"] == "present"
                for a in additions.values()), "unexpected candidate kind")
    return manifest, originals, additions


def match_profile(row, profile, version=CURRENT):
    validate_profile(profile, revised=version == CURRENT)
    if version == CURRENT:
        check_defaults(row, profile)
    details = row["details"]
    defaults = details["defaults"]
    require(profile["time"]["mode"] == defaults["clock"] and
            profile["motion_physics"]["backend"] == defaults["movement"], "default mismatch")
    if row["kind"] == SK:
        require(profile["integration"]["owner"] == details["state_owner"] and
                profile["space"]["dimension"] == row["facets"]["dimension"] and
                profile["time"]["mode"] == row["facets"]["clock"], "skeleton mismatch")
    else:
        require(profile["camera"]["mode"] == defaults["camera"] and
                profile["camera"]["zoom"] == defaults["zoom"], "preset mismatch")


def check_links(links, guides, skeletons, *, root=ROOT, version=CURRENT):
    keys = {"guide", "section", "skeleton", "condition", "limit"}
    if version == CURRENT:
        keys.update({"basis", "anchor"})
        rules = parse(checked(ROOT, BASIS).read_bytes())
        policy = {(r["guide"], r["skeleton"]): r for r in rules}
        require(len(policy) == len(rules), "duplicate reviewed relation")
    require(isinstance(links, list), "links must be a list")
    seen = set()
    for link in links:
        require(isinstance(link, dict) and
                set(link) == keys and
                all(filled(v) for v in link.values()), "invalid link")
        guide, target = link["guide"], link["skeleton"]
        require(guide in guides and target in skeletons, "unknown guide or skeleton")
        require(link["section"] in guides[guide]["details"]["sections"], "unknown guide section")
        require((guide, target) not in seen, "duplicate association")
        if version == CURRENT:
            expected = policy.get((guide, target))
            require(expected and all(link[k] == v for k, v in expected.items()),
                    "unreviewed guide relation")
            source = checked(root, directory(guides[guide]) + "/body.md").read_text(encoding="utf-8")
            parts = source.split("### " + link["section"] + "\n")
            require(len(parts) == 2 and link["anchor"] in parts[1].split("\n### ")[0],
                    "guide evidence mismatch")
        seen.add((guide, target))
    if version == CURRENT:
        require(seen == policy.keys(), "reviewed links missing")
    require({g for g, _ in seen} == set(guides), "guide coverage gap")
    require({s for _, s in seen} == set(skeletons), "unlinked skeleton")


def load_candidates(root, version=CURRENT):
    require(version in PACKS, "unknown candidate version")
    folder = checked(root, "mechanics/" + PACKS[version][0])
    manifest, original, additions = load_sources(root, folder, version)
    guides = {ref: row for ref, row in original.items() if row["kind"] == GUIDE}
    require(all(a["details"]["role"] == "reference-only" and
                a["facets"]["primary_eligible"] is False for a in guides.values()),
            "guide must be reference-only")
    profiles = parse(checked(folder, "profiles.json").read_bytes())
    require(set(profiles) == original.keys() - guides.keys(), "invalid profile coverage")
    profiles.update({ref: a["details"]["profile"] for ref, a in additions.items()})
    entries = {**original, **additions}
    for ref, profile in profiles.items():
        match_profile(entries[ref], profile, version)
        if version == CURRENT:
            if ref in additions:
                check_text(folder, entries[ref])
            elif entries[ref]["kind"] == PRESET:
                check_preset(entries[ref], entries, profiles)
    skeletons = {ref for ref, row in entries.items() if row["kind"] == SK}
    links = parse(checked(folder, "links.json").read_bytes())
    check_links(links, guides, skeletons, root=root, version=version)
    header = dict(schema=manifest["schema"], version=manifest["version"], manifest_sha256=PACKS[version][1],
                  snapshot_id=manifest["snapshot_id"], h2_eligible=False, lifecycle="candidate")
    return header, entries, profiles, links
