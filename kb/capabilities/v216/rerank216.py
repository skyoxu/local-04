"""Local CPU-only cross-encoder for the v2.15 shortlist. ADR-0040/0045."""
import argparse
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v215"))
from hybrid215 import Index, LIMIT, base, require

REVISION = "2cfc18c9415c912f9d8155881c133215df768a70"
FILES = {
    "tokenizer.json": "9eb652ac4e40cc093272bbbe0f55d521cf67570060227109b5cdc20945a4489e",
    "model.onnx": "15b9a8c3da82eddf263df571281166e00e9308fe19d077084b642ebfcaf06d2b",
}
ARMS = ("dense", "hybrid", "dense-bge", "hybrid-bge")


def reorder(pre, scores):
    require(len(pre) == len(set(pre)) == len(scores) and 0 < len(pre) <= LIMIT,
            "invalid shortlist or score count")
    require(all(math.isfinite(v) for v in scores), "nonfinite logits")
    return [pre[k] for k in sorted(range(len(pre)), key=scores.__getitem__, reverse=True)]


class BGE:
    def __init__(self, folder):
        for name, digest in FILES.items():
            require(base.digest(folder / name) == digest, "BGE artifact mismatch")
        import numpy as np
        import onnxruntime as rt
        from tokenizers import Tokenizer
        self.np = np
        self.tok = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tok.no_padding()
        self.tok.enable_truncation(max_length=512)
        options = rt.SessionOptions()
        options.intra_op_num_threads = 3
        self.session = rt.InferenceSession(str(folder / "model.onnx"), sess_options=options,
                                           providers=["CPUExecutionProvider"])

        for name, digest in FILES.items():
            require(base.digest(folder / name) == digest, "BGE changed during load")

    def batch(self, tokens):
        np = self.np
        ids = np.full((len(tokens), max(map(len, tokens))), 1, dtype=np.int64)
        mask = np.zeros_like(ids)
        for i, seq in enumerate(tokens):
            ids[i, :len(seq)] = seq
            mask[i, :len(seq)] = 1
        tensors = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        feeds = {v.name: tensors[v.name] for v in self.session.get_inputs()}
        logits, = self.session.run(None, feeds)
        require(logits.shape == (len(tokens), 1) and np.isfinite(logits).all(), "invalid BGE output")
        return logits[:, 0].tolist()

    def score(self, query, passages):
        encoded = self.tok.encode_batch([(query, text) for text in passages])
        require(len(encoded) == len(passages) and not any(t.overflowing for t in encoded),
                "BGE pair missing or truncated")
        order = sorted(range(len(encoded)), key=lambda i: len(encoded[i].ids))
        result = [None] * len(order)
        for start in range(0, len(order), 6):
            group = order[start:start+6]
            logits = self.batch([encoded[i].ids for i in group])
            for i, score in zip(group, logits, strict=True):
                result[i] = score
        return result


def search(index, query, reranker=None):
    dense, lexical, pre, scores = index.recall(query)
    logits = None
    final = pre
    if reranker is not None:
        logits = reranker.score(query, [index.texts[i] for i in pre])
        final = reorder(pre, logits)
    require(len(set(pre)) == LIMIT and sorted(pre) == sorted(final), "candidate drift")

    def ids(order):
        return [index.ids[i] for i in order]

    return dict(mode=index.view["mode"], snapshot=index.view["snapshot_id"], lang=index.lang,
                catalog_version=index.view["catalog_version"], refs=[index.refs[k] for k in ids(final)],
                dense=ids(dense), similarities=scores, lexical=ids(lexical), pre=ids(pre), logits=logits,
                final=ids(final), picks=ids(final[:10]))


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=ARMS)
    parser.add_argument("lang", choices=("zh", "en"))
    parser.add_argument("e5", type=Path)
    parser.add_argument("--bge", type=Path)
    return parser


def validate(args):
    require(args.arm.endswith("-bge") == bool(args.bge), "supply --bge only for reranking")


if __name__ == "__main__":
    cli = options()
    cli.add_argument("mode", choices=("author", "evaluation"))
    cli.add_argument("query")
    args = cli.parse_args()
    validate(args)
    engine = Index(args.mode, args.lang, args.e5, args.arm.startswith("hybrid"))
    result = search(engine, args.query, BGE(args.bge) if args.bge else None)
    print(json.dumps(dict(arm=args.arm, **result), ensure_ascii=False))
