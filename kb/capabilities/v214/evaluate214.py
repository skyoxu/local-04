"""Offline paired diagnostic. No new ranking logic. ADR-0040/0045."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from build214 import RELEASES, check, check_data, previous_pin, trusted, verified
import runpy

RESULT = "6c0c04d53008eeb6769106b89fd8c156b1a5dea52f98ec6327725e4718b9a6a9"
PROTOCOL = "de937ebae6319956e6bdfb1a538929a19e687c7dec75a5dd2e039894f5835ea1"
MODEL = "27fa48a908820e4e4ed724b3f0b16259a1756fbf1029d166a0b39b21456289c4"
HAN = re.compile(r"[\u3400-\u9fff]")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path, expected):
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == expected)
    return json.loads(data)


def visible_body():
    module = Path(__file__).resolve().parents[1] / "v213/structure213.py"
    check(digest(module) == "d679506532cb37819d9771e03d6d1d416108087a9078701377112b37b6647c55")
    return runpy.run_path(str(module), init_globals={"re": re})["_blocks213"]


def inputs(evidence):
    pair = evidence / "same-language"
    baseline = read(pair / "result.json", RESULT)
    protocol = read(evidence / "blind/protocol.json", PROTOCOL)["rows"]
    inputs_by_language = {}
    for lang in ("zh", "en"):
        name = lang + "24.json"
        rows = read(pair / name, baseline["inputs"][name])
        check(len(rows) == 24 and Counter(q["source"] for q in rows) == {"zh": 12, "en": 12})
        for row, gold in zip(rows, protocol, strict=True):
            check((row["lang"], row["source"], row["sha256"], row["i"]) ==
                  (lang, gold["lang"], gold["sha256"], gold["i"]))
            for key in ("natural", "control"):
                check(bool(HAN.search(row[key])) == (lang == "zh"))
        inputs_by_language[lang] = rows
    return inputs_by_language, protocol, baseline


def check_hidden(shape, mask_shape):
    check(shape == (*mask_shape, 384))


def prepare(model, evidence):
    config = read(evidence / "model.json", MODEL)
    for path, (size, h) in config["files"].items():
        target = model / Path(path).name
        check(target.stat().st_size == size and digest(target) == h)
    import numpy as np
    import onnxruntime as rt
    import tokenizers
    check((rt.__version__, tokenizers.__version__, np.__version__) == ("1.22.1", "0.21.4", "2.2.6"))
    tokenizer = tokenizers.Tokenizer.from_file(str(model / "tokenizer.json"))
    tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
    tokenizer.enable_truncation(max_length=512)
    options = rt.SessionOptions()
    options.intra_op_num_threads = 3
    engine = rt.InferenceSession(str(model / "model.onnx"), sess_options=options,
                                 providers=["CPUExecutionProvider"])

    for path, (_, h) in config["files"].items():
        check(digest(model / Path(path).name) == h)

    def encode(texts, role):
        batch = tokenizer.encode_batch([role + ": " + text for text in texts])
        check(not any(x.overflowing for x in batch))
        ids = np.array([t.ids for t in batch], np.int64)
        mask = np.array([t.attention_mask for t in batch], np.int64)
        tensors = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        y = engine.run(None, {k.name: tensors[k.name] for k in engine.get_inputs()})[0]
        check_hidden(y.shape, mask.shape)
        v = (y * mask[:, :, None]).sum(1) / mask.sum(1, keepdims=True)
        check(np.isfinite(v).all() and (np.linalg.norm(v, axis=1) > 0).all())
        return (v / np.linalg.norm(v, axis=1, keepdims=True)).astype("float32")

    return encode, np


def corpus(view, lang, fields):
    check(lang in ("zh", "en") and fields in ("baseline", "titles", "summary", "core", "expanded"))
    nodes = view["nodes"]
    ids, texts = [], []
    for ref, node in sorted(nodes.items()):
        if not ref.startswith("definition.") or node["level"] != "L2":
            continue
        if fields == "baseline":
            if lang == "zh" and not node["translations"]:
                continue
            text = "。".join(node["translations"]) if lang == "zh" else node["title"]
        else:
            record = view["definitions_zh"][ref]
            source = record if lang == "zh" else node
            parts = [source["title"]]
            if fields != "titles":
                parts.append(source["summary"])
                if fields == "expanded":
                    parts.extend(source["aliases"])
                if fields != "summary":
                    parts.extend(record["links"][k] if lang == "zh" else nodes[k]["title"]
                                 for k in sorted(record["links"]))
            text = ("。" if lang == "zh" else ". ").join(dict.fromkeys(x.rstrip("。.") for x in parts))
            if fields == "titles":
                text = source["title"]
        check(bool(HAN.search(text)) == (lang == "zh"))
        if lang == "zh":
            check(not re.search("[A-Za-z]", text))
        ids.append(node["id"])
        texts.append(text)
    expected = 491 if fields == "summary" and view.get("mode") == "evaluation" else 515
    check(len(ids) == (87 if fields == "baseline" and lang == "zh" else expected))
    return ids, texts


def rank(index, queries, lang, encode, np):
    ids, texts = index
    blocks = visible_body()
    vectors = np.vstack([encode(texts[i:i+12], "passage") for i in range(0, len(texts), 12)])
    results = []
    for query in queries:
        check(query["lang"] == lang)
        for part in ("natural", "control"):
            text = query[part]
            sim = (vectors * encode([text], "query")[0]).sum(1)
            top = np.argsort(-sim, kind="stable")[:10].tolist()
            visible = bool(list(blocks(text)))
            results.append(dict(i=query["i"], source=query["source"], part=part, visible=visible,
                                best=float(sim[top[0]]), picks=[ids[x] for x in top]))
    return results


def judge(view, ids, results, gold):
    labels = {r["i"]: r for r in gold}
    edges = {k: {k} for k in ids}
    for e in view["edges"]:
        node, target = view["nodes"][e["from"]], view["nodes"][e["to"]]
        if node["id"] in edges and e["kind"] == "supports" and target["level"] == "L1":
            edges[node["id"]].add(target["id"])
    for row in results:
        label = labels[row["i"]]
        if row["part"] == "natural" and label["support"] == 1:
            row["available"] = any(label["target"] in refs for refs in edges.values())
            row["rank"] = next((k for k, ref in enumerate(row["picks"], 1)
                                if label["target"] in edges[ref]), 0)


def score(results, source=None):
    group = [r for r in results if not source or r["source"] == source]
    direct = [r for r in group if "rank" in r]
    controls = [r for r in group if r["part"] == "control"]
    check((len(direct), len(controls)) == ((7, 12) if source else (14, 24)))
    top = [sum(0 < r["rank"] <= k for r in direct) for k in (1, 3, 10)]
    return dict(denominator=len(direct), reachable=sum(r["available"] for r in direct),
                top=top, retrieval=round(100*top[-1]/len(direct), 1),
                visible_top=sum(bool(r["rank"] and r["visible"]) for r in direct),
                raw_controls=sum(bool(r["picks"]) for r in controls),
                visible_controls=sum(r["visible"] for r in controls))


def reproduce(rows, prior):
    for row, other in zip(rows, prior, strict=True):
        check((row["i"], row["part"], row["visible"]) == (other["i"], other["part"], other["visible"]))
        check(row["picks"] == [k.partition("@")[0] for k in other["picks"]])
        if "rank" in row:
            check(row["rank"] == other["rank"])


def missing_aliases(view, lang):
    if lang == "zh" and "definitions_zh" not in view:
        # The prior catalog only has translations. It has no distinct Chinese alias field.
        return None
    if lang == "zh":
        return sum(not row["aliases"] for row in view["definitions_zh"].values())
    return sum(not node["aliases"] for ref, node in view["nodes"].items()
               if ref.startswith("definition.") and node["level"] == "L2")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("evidence", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    queries, labels, baseline = inputs(args.evidence)
    _, old = verified(RELEASES / "v2.13/author", previous_pin("author"))
    _, current = verified(RELEASES / "v2.14/author", trusted("author"))
    check_data(current)
    check(old["snapshot_id"] == current["baseline"] == baseline["release"])
    encode, np = prepare(args.model, args.evidence)
    scores = {}
    for group in ("all", "zh", "en"):
        sub = [r for r in labels if group == "all" or r["lang"] == group]
        scores[group] = round(100 * sum(r["support"] for r in sub) / len(sub), 1)
    report = dict(content=scores, snapshot=current["snapshot_id"], protocol=PROTOCOL, groups={})
    for fields in ("baseline", "titles", "summary", "core", "expanded"):
        view = old if fields == "baseline" else current
        group = {}
        for language, rows in queries.items():
            index = corpus(view, language, fields)
            hits = rank(index, rows, language, encode, np)
            judge(view, index[0], hits, labels)
            if fields == "baseline" or (fields == "titles" and language == "en"):
                reproduce(hits, baseline["results"][str(len(index[0]))]["rows"][language])
            totals = {key: score(hits, None if key == "all" else key) for key in ("all", "zh", "en")}
            group[language] = dict(totals=totals, rows=hits, entries=len(index[0]),
                                   catalog_missing_aliases=missing_aliases(view, language),
                                   index_hash=hashlib.sha256(json.dumps(index).encode()).hexdigest())
            print(fields, language, totals["all"], totals[language]["top"], flush=True)
        report["groups"][fields] = group
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=1)
        stream.write("\n")


if __name__ == "__main__":
    main()
