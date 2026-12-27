"""Freeze anonymous full-design packets and score sealed annotations. ADR-0058."""
import argparse
from pathlib import Path
import re
from urllib.parse import unquote, urlparse
from unicodedata import normalize as unicode_normalize

import review_replay as rr
from review_replay import ROOT, canonical, digest, parse, prior, require, save

READER = "df361ab6dbff656e44b1a443b1bc20b3b80c77d6cc056d2f059dfd116f1830fd"
OLD = ("a2z-gamespec-bench", "blazium-games/game-design-index", "gamegenres.labtecnosocial.org",
       "nju-link/gamelogicbench-tasks", "thaelith/open-game-mechanics-dataset")


def checked(path, sha):
    body = path.read_bytes()
    require(digest(body) == sha, "unexpected digest for " + path.name)
    return parse(body)


def runtime():
    pin = checked(ROOT/"review-reader.json", READER)
    require(rr.fingerprint() == pin, "reader changed")
    data, lock = prior.load()
    return data, lock, pin


def source_check(url):
    require(isinstance(url, str) and urlparse(url).scheme == "https" and urlparse(url).hostname,
            "expected a public HTTPS source")
    key = unquote(url).casefold()
    require(not any(old in key for old in OLD), "previous source")


def document(raw):
    require(0 < len(raw) <= 2_000_000, "invalid size")
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    require("\x00" not in text and len(re.sub(r"\s", "", text)) >= 1200,
            "need substantive design text")
    return text


def norm(text):
    return rr.normalize(unicode_normalize("NFKC", text))


def shingles(s):
    return {s[i:i+48] for i in range(len(s)-47)}


def overlap(text, previous):
    key = norm(text)
    parts = shingles(key)
    for s in previous:
        s = norm(s)
        if key == s or key in s or (len(s) >= 900 and s in key):
            return True
        if len(s) > 250000 or len(s) < 900 or len(key) < 900:
            continue
        other = shingles(s)
        if len(parts & other) >= 0.7 * min(len(parts),len(other)):
            return True
    return False


def history(archives, data, lock):
    old = prior.datasets(archives, data, lock)
    held, _ = rr.holdout(archives, data, old)
    passages = {t for texts, _ in [*old.values(), *held.values()] for t in texts}
    passages.add(canonical(data).decode())
    return sorted(passages)


def collect(folder, rows, previous):
    docs, sources = {}, {}
    require(isinstance(rows, list) and rows, "missing sources")
    for row in rows:
        fields = {"file", "url", "revision", "license", "sha256", "project", "coverage"}
        require(set(row) == fields and all(isinstance(x,str) and x.strip() for x in row.values()),
                "incomplete source record")
        source_check(row["url"])
        require(re.fullmatch(r"[\w.-]+\.(md|txt)", row["file"]), "invalid filename")
        path = folder/row["file"]
        require(path.resolve().parent == folder.resolve(), "external path")
        blob = path.read_bytes()
        require(digest(blob) == row["sha256"], "raw document drift")
        text = document(blob)
        require(not overlap(text, previous), "overlapping document: "+row["file"])
        require(all(norm(row["project"]) != norm(s["project"]) for s in sources.values()),
                "repeated project")
        key = digest(text.encode())
        docs[key] = text
        sources[key] = row
        previous.append(text)
    return docs, sources


def prepare(folder, archives, batch):
    data, lock, _ = runtime()
    require(not batch.exists(), "existing batch")
    rows = parse((folder/"sources.json").read_bytes())
    docs, sources = collect(folder, rows, history(archives, data, lock))
    catalog = dict(loops={k:v["title"] for k,v in data["items"].items() if v["role"] == "loop"},
                   guides=sorted(data["guides"]))
    meta = dict(reader=READER, scorer=digest(Path(__file__).read_bytes()), sources=sources,
                catalog=digest(canonical(catalog)))
    save(batch/"manifest.json", meta)
    pin = digest(canonical(meta))
    packet = batch/"packet"
    save(packet/"catalog.json", catalog)
    for key, text in docs.items():
        with (packet/(key+".txt")).open("xb") as stream:
            stream.write(text.encode())
    save(packet/"answers.json",dict(batch=pin, reviewer="", kind="",
         rows={k:dict(loops=[], guides=[], evidence=[]) for k in sorted(docs)}))
    return pin


def validate_rows(rows, docs, data):
    require(isinstance(rows,dict) and rows.keys() == docs.keys(), "incomplete batch")
    valid = {"loops": {k for k,v in data["items"].items() if v["role"]=="loop"},
             "guides": set(data["guides"])}
    for key, row in rows.items():
        require(isinstance(row,dict) and set(row)=={"loops","guides","evidence"}, "invalid record")
        for field, choices in valid.items():
            values = row[field]
            require(isinstance(values,list) and all(isinstance(v,str) for v in values) and
                    len(set(values)) == len(values) <= 3 and set(values) <= choices, "invalid labels")
        require(row["loops"] or row["guides"], "missing both targets")
        quotes = row["evidence"]
        require(isinstance(quotes,list) and quotes and
                all(isinstance(q,str) and 4 <= len(q.strip()) <= 240 and q in docs[key]
                    for q in quotes), "unverified evidence")
    return rows


def agree(forms, pin, docs, data):
    require(len(forms) in (1,2), "use one pilot or two human forms")
    expected = "pilot" if len(forms) == 1 else "human"
    reviewers = set()
    for form in forms:
        require(form["kind"] == expected and form["batch"] == pin, "wrong batch or role")
        reviewer = form["reviewer"].strip().casefold()
        require(reviewer and reviewer not in reviewers, "expected distinct reviewers")
        reviewers.add(reviewer)
        rows = validate_rows(form["rows"],docs,data)
        for key, row in rows.items():
            require(all(set(row[f]) == set(forms[0]["rows"][key][f]) for f in ("loops","guides")),
                    "unresolved disagreement: "+key)
    return forms[0]["rows"]


def load_batch(batch, pin):
    meta = checked(batch/"manifest.json", pin)
    require(meta["reader"] == READER and meta["scorer"] == digest(Path(__file__).read_bytes()),
            "protocol drift")
    checked(batch/"packet/catalog.json", meta["catalog"])
    docs = {}
    for key in sorted(meta["sources"]):
        require(re.fullmatch("[0-9a-f]{64}",key), "invalid key")
        raw = (batch/"packet"/(key+".txt")).read_bytes()
        require(digest(raw) == key, "packet changed")
        docs[key] = document(raw)
    require(docs, "empty packet")
    return docs


def seal(batch, pin, answers):
    data, _, _ = runtime()
    docs = load_batch(batch, pin)
    forms = [parse(p.read_bytes()) for p in answers]
    rows = agree(forms, pin, docs, data)
    record = dict(batch=pin, kind=forms[0]["kind"], forms=[digest(canonical(f)) for f in forms],
                  labels={k:{f:row[f] for f in ("loops","guides")} for k,row in rows.items()})
    save(batch/"sealed.json", record)
    return digest(canonical(record))


def score(batch, seal_id):
    require(not (batch/"result.json").exists(), "already scored")
    sealed = checked(batch/"sealed.json",seal_id)
    data, lock, pin = runtime()
    docs = load_batch(batch,sealed["batch"])
    require(sealed["labels"].keys() == docs.keys(), "label drift")
    texts = list(docs.values())
    labels = [sealed["labels"][k] for k in docs]
    # Only text and the frozen projection reach the isolated retrieval process.
    answers = rr.predict(data, texts, lock, pin)
    results = rr.compare("independent",data,texts,labels,answers)
    lexical = prior.predict(data,texts,"lexical",lock)
    results["lexical"] = prior.summarize("independent",data,texts,labels,lexical,lexical)
    for result in results.values():
        for row in result["rows"]:
            row["added"] = sorted(row["added"])
    report = dict(kind=sealed["kind"],seal=seal_id,reader=READER,results=results)
    save(batch/"result.json",report)
    return digest(canonical(report))


def main():
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cmd = cli.add_subparsers(dest="command",required=True)
    start = cmd.add_parser("prepare")
    start.add_argument("folder",type=Path)
    start.add_argument("archives",type=Path)
    start.add_argument("batch",type=Path)
    freeze = cmd.add_parser("seal")
    freeze.add_argument("batch",type=Path)
    freeze.add_argument("pin")
    freeze.add_argument("answers",nargs="+",type=Path)
    evaluate = cmd.add_parser("score")
    evaluate.add_argument("batch",type=Path)
    evaluate.add_argument("seal_id")
    args = vars(cli.parse_args())
    op = args.pop("command")
    try:
        print({"prepare":prepare,"seal":seal,"score":score}[op](**args))
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        cli.exit(1, "Invalid blind batch: "+str(exc)+"\n")


if __name__ == "__main__":
    main()
