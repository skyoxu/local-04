"""One-shot proxy evaluation on anonymous GDI core-loop prose, ADR-0055."""
import argparse
import gzip
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

from pairing_replay import ENGINE, adapt, latest, predict, replay
from local_kb.contracts import canonical, digest, parse, require
from local_kb.adaptation_source import current

PROTOCOL = "643e56798e4b0be6ee5008711b7b633c24d33e41487d257c83015cdde76aa2e8"


def normalize(text):
    return " ".join(text.casefold().split())


def labels(game, protocol, guide_keys):
    genres = set()
    for raw in game["subject"].get("genres", []):
        slug = re.sub(r"[^a-z0-9]+", "-", raw.casefold()).strip("-")
        genres.add(protocol["alias"].get(slug, slug))
    mapping = protocol["signature"]
    loops = {mapping[m["mechanic_slug"]] for m in game["mechanics"]
             if m["role"] == "signature" and m["mechanic_slug"] in mapping}
    return dict(guides=sorted(genres & guide_keys), loops=sorted(loops))


def load(blob, guides):
    protocol = (replay.HERE/"transfer.json").read_bytes()
    require(digest(protocol) == PROTOCOL, "protocol drift")
    protocol = parse(protocol)
    require(digest(blob) == protocol["archive_sha256"], "source drift")
    raw = (replay.HERE/"gdds.json.gz").read_bytes()
    require(digest(raw) == replay.TEXTS, "reference drift")
    excluded = {normalize(t) for t in parse(gzip.decompress(raw))}
    groups, count, rejected = {}, 0, 0
    with ZipFile(BytesIO(blob)) as archive:
        for path in sorted(archive.namelist()):
            if "/data/source/" not in path or not path.endswith(".json"):
                continue
            game = json.loads(archive.read(path))
            if not isinstance(game, dict) or game.get("map_type") != "game":
                continue
            count += 1
            text = game["narrative"]["core_loop"]
            key = normalize(text)
            if key in excluded or not key:
                rejected += 1
                continue
            groups.setdefault(key, []).append((text, labels(game, protocol, guides)))
    cases = [(group[0][0], group[0][1]) for group in groups.values()
             if all(label == group[0][1] for _, label in group)]
    require(count == 1373 and cases, "source population changed")
    return cases, dict(population=count, empty_or_overlap=rejected, duplicates=count-rejected-len(groups),
                       inconsistent_groups=len(groups)-len(cases), unique=len(cases))


def score(result, truth):
    metrics = {}
    for field, name in (("guides", "guide"), ("loops", "loop")):
        ref = set(truth[field])
        for prefix, top in (("first_", 1), ("", 3)):
            metrics[prefix+name] = bool(ref.intersection(result[field][:top])) if ref else None
    return metrics


def evaluate(blob):
    data = latest()
    cases, population = load(blob, data["guides"].keys())
    texts = [t for t, _ in cases]
    result = dict(population=population, protocol=PROTOCOL, source=digest(blob),
                  inputs=digest(canonical(texts)), engine=digest(ENGINE.read_bytes()), editions={})
    for module, source in (("adaptation", current()), ("pairing", data)):
        answers = []
        for i in range(0, len(texts), 100):
            answers.extend(predict(source, texts[i:i+100], module))
        scores = [score(a, truth) for a, (_, truth) in zip(answers, cases)]
        result["editions"][source["inference_version"]] = dict(
            pin=source["inference_sha256"], totals=replay.totals(scores),
            cases=[dict(id=digest(t.encode()), scores=s, loops=a["loops"], guides=a["guides"])
                   for (t, _), s, a in zip(cases, scores, answers)])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "output already exists")
    result = evaluate(args.source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(canonical(result))
    print(result["population"])
    for name, edition in result["editions"].items():
        print(name, edition["totals"])
