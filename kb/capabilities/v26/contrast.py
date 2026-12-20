"""Read optional bilingual examples from a pinned archive. ADR-0045."""
from hashlib import sha256
import argparse
import json
from pathlib import Path
import sys
from zipfile import ZipFile


def digest(data):
    return sha256(data).hexdigest()


def require(test):
    if not test:
        raise ValueError("contrast integrity failure")


class Examples:
    def __init__(self, folder, receipt_sha256, mode, snapshot_id, filter_sha256):
        folder = Path(folder)
        data = (folder / "receipt.json").read_bytes()
        require(digest(data) == receipt_sha256)
        pin = json.loads(data)
        require(pin["mode"] == mode and pin["snapshot_id"] == snapshot_id and pin["filter_sha256"] == filter_sha256)
        bundle = folder / "bundle.zip"
        require(digest(bundle.read_bytes()) == pin["zip_sha256"])
        with ZipFile(bundle) as archive:
            payload = archive.read("counterexamples.json")
            raw = archive.read("view.json")
        require(digest(payload) == pin["counterexamples_sha256"] and digest(raw) == pin["view_sha256"])
        self.entries = json.loads(payload)
        view = json.loads(raw)
        require(self.entries["schema"] == "local-counterexamples.v1")
        for key in ("mode", "snapshot_id", "filter_sha256", "catalog_version"):
            require(pin[key] == self.entries[key] == view[key])
        self.references = {ref: node["sha256"] for ref, node in view["nodes"].items() if node["level"] == "L2"}
        for ref, group in self.entries["counterexamples"].items():
            require(self.references.get(ref) == group["definition_sha256"])
            require(group["parents"] == view["nodes"][ref]["parents"] and group["examples"])
            for item in group["examples"]:
                require(item["kind"] in ("different", "insufficient", "coexists"))
                require(item["origin"] == "constructed")
                for field in ("description", "similarity", "distinction"):
                    require(all(item[field][lang].strip() for lang in ("en", "zh")))

    def lookup(self, ref):
        if ref not in self.references:
            return dict(status="ref_missing", ref=ref)
        group = self.entries["counterexamples"].get(ref)
        if group is None:
            return dict(status="unknown", ref=ref)
        return dict(status="ok", ref=ref, counterexamples=group["examples"], parents=group["parents"],
                    definition_sha256=group["definition_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("folder", "receipt-sha256", "mode", "snapshot-id", "filter-sha256", "ref"):
        parser.add_argument("--" + arg, required=True)
    args = vars(parser.parse_args())
    ref = args.pop("ref")
    try:
        result = Examples(**args).lookup(ref)
    except Exception:
        result = dict(status="isolation_or_integrity_failed")
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8") + b"\n")
    sys.exit(0 if result["status"] in ("ok", "unknown") else 4)
