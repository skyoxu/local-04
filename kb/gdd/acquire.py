"""Explicit maintenance-only acquisition of the five public snapshots, ADR-0039."""
import argparse
from pathlib import Path
import re
import sys
from time import sleep
from urllib.request import Request, urlopen

from collect_sources import REVISIONS
from projection import HERE, require
from read_view import digest, parse, canonical

FROZEN = HERE / "frozen"


def verify(data, expected):
    if expected and digest(data) != expected:
        raise ValueError("source digest mismatch")


def fetch(target, url, expected, enabled):
    if target.is_file():
        data = target.read_bytes()
        verify(data, expected)
        return data
    if not enabled:
        raise FileNotFoundError(target.name)
    target.parent.mkdir(parents=True, exist_ok=True)
    for n in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent": "Local04-source-inventory/1.0"}), timeout=120) as r:
                data = r.read(160000001)
                require(len(data) <= 160000000)
            verify(data, expected)
            with target.open("xb") as out:
                out.write(data)
            return data
        except OSError:
            if n == 2:
                raise
            sleep(2 ** n)


def requests():
    pins = parse((FROZEN / "retrieval.json").read_bytes())
    records = (FROZEN / "records.jsonl").read_bytes()
    verify(records, pins["records_sha256"])
    for name in ("gdi", "ogm", "glb"):
        repo, rev = REVISIONS[name]
        yield name + ".zip", f"https://codeload.github.com/{repo}/zip/{rev}", pins["github"][name]
    site = REVISIONS["genres"][0]
    yield "genres.html", site, pins["other"]["genres.html"]
    yield "genre-directory.html", site + "generos/", pins["other"]["genre-directory.html"]
    repo, rev = REVISIONS["a2z"]
    hf = f"https://huggingface.co/datasets/{repo}/resolve/{rev}/"
    # The API counters vary. The compiler checks the immutable revision and exact file set.
    yield "a2z.json", f"https://huggingface.co/api/datasets/{repo}/revision/{rev}", None
    yield "hf-manifest.json", hf + "metadata/manifest.json", pins["other"]["hf-manifest.json"]
    yield "hf-license.txt", hf + "LICENSE", pins["other"]["hf-license.txt"]
    for raw in records.splitlines():
        row = parse(raw)
        if row["kind"] != "material" or row["locator"] == "@context":
            continue
        path = row["locator"]
        if row["source"] == "a2z":
            require(re.fullmatch(r"(gdds|contracts)/(big|small)/[a-z0-9_]+(\.md|/[a-z_.]+\.json)", path))
            yield "a2z/" + path, hf + path, row["original_sha256"]
        if row["source"] == "genres":
            require(re.fullmatch(r"/en/generos/[a-z0-9-]+/", path))
            yield "genres/" + path.split("/")[3] + ".html", site + path[4:], row["original_sha256"]


def inventory(root, enabled):
    failed = []
    count = 0
    for name, url, sha in requests():
        count += 1
        try:
            require((root / name).resolve().is_relative_to(root.resolve()))
            fetch(root / name, url, sha, enabled)
        except (OSError, ValueError) as e:
            failed.append(dict(path=name, url=url, reason=type(e).__name__))
    sys.stdout.buffer.write(canonical(dict(checked=count, retry=failed)) + b"\n")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--download-missing", action="store_true")
    args = parser.parse_args()
    sys.exit(inventory(args.directory, args.download_missing))
