"""Read unlabelled query strings on stdin. ADR-0040/0044/0045."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from ranking221 import require
from budget219 import Index, search


def queries(raw):
    texts = json.loads(raw)
    require(type(texts) is list and 0 < len(texts) <= 256 and
            all(type(q) is str and q.strip() for q in texts), "invalid query batch")
    return texts


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("lang", choices=("zh", "en"))
    cli.add_argument("model", type=Path)
    args = cli.parse_args()
    texts = queries(sys.stdin.buffer.read())
    index = Index("author", args.lang, args.model, True)
    for text in texts:
        row = search(index, text, "selective")
        print(json.dumps(dict(query=sha256(text.encode()).hexdigest(), row=row),
                         allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
