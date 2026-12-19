"""Five pinned sources. Read data only, never extract or run upstream projects (ADR-0039)."""
from pathlib import Path
import re
from zipfile import ZipFile

from projection import fingerprint, require
from read_view import canonical, digest, parse

PIN = "kbs-07b076cddbbd05bd"
REVISIONS = {
    "gdi": ("blazium-games/game-design-index", "98b5c2d77cb94b3cec0dffb8acce934bb1530f30"),
    "ogm": ("Thaelith/open-game-mechanics-dataset", "da3b1ce634613f3f5580205e9e6abdbd074d6cca"),
    "glb": ("NJU-LINK/GameLogicBench-Tasks", "fcc0b01fcc2fd2d95998478152222e6ab916fcdf"),
    "a2z": ("KRAFTON/A2Z-GameSpec-Bench", "74343b5fa8522b4167a355bedbe8c004cb7450e2"),
    "genres": ("https://gamegenres.labtecnosocial.org/en/",
               "796d08f2651e0abe0694a4bd0384e3f2fde21b6dbf4128aecde1ecc7c0cdec72"),
}
CONVERSION = "gdd-import-1"
LICENSES = {"gdi": "MIT / Blazium Games", "ogm": "CC0-1.0 / Thaelith",
            "genres": "Lab TecnoSocial / metadata and links only, no text or assets",
            "glb": "NJU-LINK / CC BY 4.0 task documents, MIT original code, no third-party assets",
            "a2z": "MIT / KRAFTON, Inc."}


class Inventory:
    def __init__(self, target, raw):
        self.target, self.raw = target, raw
        self.rows, self.sources = [], {}
        (target / "objects").mkdir(parents=True)
        (target / "licenses").mkdir()

    def source(self, code, notice, evidence):
        repo, rev = REVISIONS[code]
        url = ("https://huggingface.co/datasets/" + repo + "/tree/" + rev if code == "a2z"
               else repo if code == "genres" else "https://github.com/" + repo + "/tree/" + rev)
        self.sources[code] = dict(url=url, revision=rev, license=LICENSES[code],
                                  notice_sha256=digest(notice), evidence=evidence, conversion=CONVERSION)
        (self.target / "licenses" / code).write_bytes(notice)

    def add(self, code, locator, task, data, title, summary="", aliases=(), access="reference",
            group=None, key=None, parents=(), display=None, original=None, status=None):
        key = key or code + ":" + locator
        task = code + ":" + task
        data.decode("utf-8")
        sha = digest(data)
        if access != "locator":
            (self.target / "objects" / sha).write_bytes(data)
        self.rows.append(dict(source=code, revision=REVISIONS[code][1], locator=locator, task=task,
                              key=key, group=group or task, parents=list(parents), sha256=sha,
                              original_sha256=original or sha, access=access, title=title,
                              kind="capability" if parents else "material",
                              aliases=sorted(set(a for a in aliases if isinstance(a, str) and a)),
                              summary=summary, display=display or {}, status=status or
                              ("locator" if access == "locator" else "searchable")))
        return key

    def github(self, code):
        with ZipFile(self.raw / (code + ".zip")) as z:
            repo, rev = REVISIONS[code]
            require(z.comment.decode() == rev)
            prefix = repo.split("/")[1] + "-" + rev + "/"
            files = {n[len(prefix):]: n for n in z.namelist() if n.startswith(prefix) and not n.endswith("/")}
            notice = z.read(files["LICENSE"])
            if code == "glb":
                notice += b"\n" + z.read(files["LICENSE-CC-BY-4.0"])
            self.source(code, notice, dict(commit=rev, paths_sha256=fingerprint(sorted(files))))
            for path in sorted(files):
                if code == "ogm" and path.startswith("data/") and path.endswith(".json"):
                    data = z.read(files[path])
                    d = parse(data)
                    self.add(code, path, d["id"], data, d["name"], d["description"],
                             [d["id"], *d["aliases"], *d["tags"]])
                if code == "gdi" and re.match(r"data/source/(maps|library|lexicon|indexes)/.*\.json$", path):
                    self.design(path, z.read(files[path]))
                if code == "glb" and re.fullmatch(
                    r"[^/]+/(task\.yaml|game/README\.md|judge/(judge|assertions|generator_api|"
                    r"judge_core|contracts|oracle_\w+|judge_sampler|level|sim_core)\.gd|solutions/.+\.gd)", path
                ):
                    self.logic(path, z.read(files[path]))

    def design(self, path, data):
        d = parse(data)
        if "/library/" in path:
            name, entries = next((n, v) for n, v in d.items() if isinstance(v, list))
            for idx, row in enumerate(entries):
                self.add("gdi", path + "#/" + name + "/" + str(idx), name + "/" + row["slug"],
                         canonical(row), row["name"], row.get("summary", ""), [row["slug"], *row.get("tags", [])],
                         key="gdi:" + name + "/" + row["slug"], original=digest(data))
        elif "/maps/" in path:
            self.add("gdi", path, d["slug"], data, d["title"], str(d.get("signature_gameplay", ""))[:400],
                     [d["slug"], *re.findall(r'"slug":\s*"([^"]+)"', data.decode())])
        else:
            self.add("gdi", path, path, data, Path(path).stem, "Cross-record index", list(d))

    def logic(self, path, data):
        task = path.split("/")[0]
        brief = path.endswith("/game/README.md")
        group = task
        if task.startswith("repo_"):
            group = "repo_" + task.split("_")[1].replace("worldwarii", "wwii")
        # Do not redistribute vendored implementations. Keep locations for manual license review.
        original = not task.startswith("repo_") or task in {
            "repo_damage_control", "repo_td_income", "repo_watch_rotation"}
        access = "reference" if brief else "scoring"
        if not original and not path.endswith(("/README.md", "/task.yaml", "/judge.gd", "/assertions.gd")):
            access = "locator"
        summary = " ".join(data.decode().split())[:400] if brief else task.split("_")[0]
        self.add("glb", path, task, data, task.replace("_", " "), summary,
                 [task], access=access, group="glb:" + group)

    def a2z(self):
        manifest = (self.raw / "hf-manifest.json").read_bytes()
        files = {r["path"]: r for r in parse(manifest)["files"]}
        notice = (self.raw / "hf-license.txt").read_bytes()
        require(digest(notice) == files["LICENSE"]["sha256"])
        meta = parse((self.raw / "a2z.json").read_bytes())
        require(meta["sha"] == REVISIONS["a2z"][1])
        self.source("a2z", notice, dict(manifest_sha256=digest(manifest)))
        paths = {r["rfilename"] for r in meta["siblings"] if r["rfilename"].startswith(("gdds/", "contracts/"))}
        require(paths == {p for p in files if p.startswith(("gdds/", "contracts/"))})
        for path in sorted(paths):
            require(re.fullmatch(r"(gdds|contracts)/(big|small)/[a-z0-9_]+(\.md|/[a-z_.]+\.json)", path))
            data = (self.raw / "a2z" / path).read_bytes()
            require(digest(data) == files[path]["sha256"] and len(data) == files[path]["bytes"])
            if path.startswith("gdds/"):
                task = Path(path).stem
                title = data.decode().splitlines()[0].lstrip("# ")
                self.add("a2z", path, task, data, title, " ".join(data.decode().split())[:420], [task])
            else:
                parse(data)
                task = path.split("/")[2]
                self.add("a2z", path, task, data, Path(path).name, access="scoring")

    def genres(self):
        home = (self.raw / "genres.html").read_bytes()
        listing = (self.raw / "genre-directory.html").read_bytes()
        require(digest(home) == REVISIONS["genres"][1])
        self.source("genres", LICENSES["genres"].encode(),
                    dict(date="2026-12-19", listing_sha256=digest(listing)))
        items = re.findall(r'href="(/en/generos/([a-z0-9-]+)/)" [^>]*?data-genero="[^"]+" data-familia="([^"]+)"',
                           listing.decode())
        require(len(items) == len(set(re.findall(r'href="(/en/generos/[^"]+)"', listing.decode()))))
        for path, slug, family in items:
            data = (self.raw / "genres" / (slug + ".html")).read_bytes()
            page = data.decode()
            refs = sorted(set(re.findall(r'id="juego-([a-z0-9-]+)"', page)))
            links = sorted(set(re.findall(r'href="/en/generos/([a-z0-9-]+)/"', page)))
            metadata = dict(url="https://gamegenres.labtecnosocial.org" + path, family=family,
                            slug=slug, examples=refs, links=links, captured="2026-12-19",
                            page_sha256=digest(data))
            self.add("genres", path, slug, canonical(metadata), slug.replace("-", " "),
                     "Genre and examples. Follow the source for gameplay context.", [slug, family, *refs],
                     status="locator", original=digest(data))

    def capabilities(self, root, catalog):
        by_repo = {name: code for code, (name, _) in REVISIONS.items()}
        by_repo["https://huggingface.co/datasets/" + REVISIONS["a2z"][0]] = "a2z"
        for row in catalog["entries"]:
            if row["kind"] != "capability":
                continue
            source = by_repo[row["provenance"]["source"]]
            require(REVISIONS[source][1] == row["provenance"]["revision"])
            file, = row["files"]
            body = (root / file).read_bytes()
            require(digest(body) == row["files"][file])
            details = row["details"]
            task = details.get("task", row["id"])
            # A context-only attribution must not invent an upstream record match.
            parents = ["a2z:gdds/small/bin_bit.md"] if source == "a2z" else [source + ":@context"]
            display = dict(relation=details["relation"], question=details["design_question"],
                           scope=details["scope"], difference=details["difference"], lifecycle=row["lifecycle"])
            if "original_text" in details:
                display["example_text"] = details["original_text"]
            self.add(source, file, task, body, row["title"], row["summary"], row["aliases"],
                     key=row["ref"], parents=parents, display=display)
        for code in sorted(set(self.sources) - {"a2z"}):
            self.add(code, "@context", "@context", canonical(self.sources[code]), code, access="locator")
