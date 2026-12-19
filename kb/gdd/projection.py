"""Trusted, offline projection. Source graph and audit never travel with evaluation views (ADR-0039)."""
from collections import defaultdict, deque
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from read_view import VIEW, canonical, digest, parse

HERE = Path(__file__).resolve().parent
SOURCES = {"gdi", "ogm", "genres", "glb", "a2z"}
SPLITS = {"train", "dev", "blind", "regression"}
PUBLIC = ("key", "kind", "title", "summary", "aliases", "source", "revision", "locator", "sha256")


def require(value):
    if not value:
        raise ValueError("unverified isolation or invalid inventory")


def fingerprint(value):
    return digest(canonical(value))


def validate_graph(rows, sources):
    require(set(sources) == SOURCES)
    by_key = {r["key"]: r for r in rows}
    require(len(rows) == len(by_key) and rows)
    children = defaultdict(set)
    groups = defaultdict(set)
    originals = defaultdict(set)
    degrees = {}
    for r in rows:
        source = r["source"]
        key = r["key"]
        require(source in sources and r["revision"] == sources[source]["revision"])
        require(r["group"] and r["locator"] and r["task"] and r["key"])
        require(r["access"] in {"reference", "scoring", "locator", "missing"})
        require(r["kind"] in {"capability", "material"} and type(r["parents"]) is list)
        require(r["kind"] != "capability" or r["parents"])
        require(r["access"] in {"locator", "missing"} or re.fullmatch("[a-f0-9]{64}", r["sha256"]))
        groups[r["group"]].add(key)
        if r["sha256"]:
            originals[r["sha256"]].add(key)
        degrees[key] = len(set(r["parents"]))
        for parent in r["parents"]:
            require(parent in by_key)
            children[parent].add(key)
    queue = deque(k for k, degree in degrees.items() if not degree)
    visited = 0
    while queue:
        visited += 1
        for child in children[queue.popleft()]:
            degrees[child] -= 1
            if not degrees[child]:
                queue.append(child)
    require(visited == len(rows))
    return by_key, children, groups, originals


def closure(seeds, graph, grouped=True):
    by_key, children, groups, originals = graph
    blocked = set(seeds)
    queue = deque(blocked)
    done = set()
    while queue:
        key = queue.popleft()
        r = by_key[key]
        targets = set(children[key])
        for tag, index in (("group", groups), ("sha256", originals)):
            identity = (tag, r[tag])
            if (grouped or tag == "sha256") and r[tag] and identity not in done:
                done.add(identity)
                targets.update(index[r[tag]])
        queue.extend(targets - blocked)
        blocked.update(targets)
    return blocked


def evaluation(policy, lock, graph):
    rows, _, groups, _ = graph
    require(set(policy) == {"schema", "snapshot_id", "inventory_sha256", "splits_sha256",
                            "blind", "sources", "tasks", "samples", "purpose"})
    require(policy["schema"] == "local-gdd.exclusions.v1")
    for k in ("snapshot_id", "inventory_sha256", "splits_sha256"):
        require(policy[k] == lock[k])
    for k in ("sources", "tasks", "samples", "blind"):
        require(type(policy[k]) is list and all(type(i) is str for i in policy[k]))
        require(len(set(policy[k])) == len(policy[k]))
    splits = lock["splits"]
    require(set(splits) == SPLITS and fingerprint(splits) == lock["splits_sha256"])
    assigned = [g for names in splits.values() for g in names]
    require(len(assigned) == len(set(assigned)) and set(assigned) <= groups.keys())
    require(policy["blind"] == splits["blind"])
    require(policy["purpose"] in ("drill", "independent"))
    if policy["purpose"] == "independent":
        require(splits["blind"] and lock["history_reviewed"] and not lock["incomplete"])
    require(set(policy["sources"]) <= SOURCES and set(policy["samples"]) <= rows.keys())
    require(set(policy["tasks"]) <= {r["task"] for r in rows.values()})
    seeds = set(policy["samples"])
    for r in rows.values():
        if (r["source"] in policy["sources"] or r["task"] in policy["tasks"]
                or r["group"] in policy["blind"]):
            seeds.add(r["key"])
    require(seeds)
    if policy["purpose"] == "independent":
        exposed = {r["key"] for r in rows.values() if r["group"] in policy["blind"]}
        old = set(splits["train"] + splits["dev"] + splits["regression"])
        require(not any(rows[key]["group"] in old for key in closure(exposed, graph)))
    # Cross-record taxonomy and map references have no redacted form.
    # Withhold their entire source when a member is excluded. Context-only
    # capabilities must also be withheld if the finer lineage is not known.
    partial = {rows[key]["source"] for key in seeds}
    for r in rows.values():
        if r["source"] in partial and (r["source"] in {"gdi", "ogm", "genres"}
                                       or r["locator"] == "@context"):
            seeds.add(r["key"])
    return closure(seeds, graph)


def project(rows, lock, mode, policy=None):
    require(mode in {"author", "evaluation", "scoring"})
    require(fingerprint(rows) == lock["inventory_sha256"])
    require(fingerprint(lock["sources"]) == lock["sources_sha256"])
    graph = validate_graph(rows, lock["sources"])
    if mode == "evaluation":
        require(isinstance(policy, dict))
        blocked = evaluation(policy, lock, graph)
    else:
        require(policy is None)
        blocked = set()
    grading = {r["key"] for r in rows if r["access"] == "scoring"}
    if mode == "scoring":
        blocked.update(set(graph[0]) - grading)
    else:
        blocked.update(closure(grading, graph, grouped=False))
    selected = []
    for r in rows:
        if r["key"] in blocked or r["access"] in ("missing", "locator"):
            continue
        visible = {k: r[k] for k in PUBLIC}
        visible.update(r.get("display", {}))
        require(set(r.get("display", {})) <= {"relation", "difference", "question", "scope",
                                                "lifecycle", "example_text"})
        selected.append(visible)
    return selected, sorted(blocked)


def export(folder, mode, destination, lock_sha, policy_path=None, policy_sha=None):
    raw_lock = (folder / "lock.json").read_bytes()
    require(digest(raw_lock) == lock_sha)
    lock = parse(raw_lock)
    rows = parse((folder / "inventory.json").read_bytes())
    policy = None
    if mode == "evaluation":
        require(policy_path and policy_sha)
        raw = policy_path.read_bytes()
        require(digest(raw) == policy_sha)
        policy = parse(raw)
    else:
        require(not policy_path and not policy_sha)
    selected, excluded = project(rows, lock, mode, policy)
    view = {k: lock[k] for k in ("snapshot_id", "catalog_version", "sources_sha256")}
    view.update(schema=VIEW, mode=mode, rows=selected, index_sha256=fingerprint(selected),
                filter_sha256=fingerprint([mode, lock_sha, policy]))
    require(not destination.exists() and not destination.is_symlink())
    require(not destination.resolve().is_relative_to(folder.resolve()))
    destination.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        target = Path(tmp) / "view"
        (target / "objects").mkdir(parents=True)
        for row in selected:
            sha = row["sha256"]
            data = (folder / "objects" / sha).read_bytes()
            require(digest(data) == sha)
            (target / "objects" / sha).write_bytes(data)
        for source in sorted({r["source"] for r in selected}):
            notice = (folder / "licenses" / source).read_bytes()
            require(digest(notice) == lock["sources"][source]["notice_sha256"])
            (target / ("LICENSE-" + source)).write_bytes(notice)
        (target / "view.json").write_bytes(canonical(view))
        shutil.copyfile(HERE / "read_view.py", target / "read_view.py")
        target.rename(destination)
    return dict(mode=mode, view_sha256=fingerprint(view), index_sha256=view["index_sha256"],
                filter_sha256=view["filter_sha256"], excluded=excluded, rows=len(selected))
