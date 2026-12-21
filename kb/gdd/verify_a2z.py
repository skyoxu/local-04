"""Reproduce the published GDD A2Z100 evaluation without the scoring bundle. ADR-0039."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from bundle import bundle
from projection import export, require
from read_view import digest, parse
from replay import FROZEN

POLICY_SHA256 = "b4d40655cf1b6e93779a30be401d28aed7f18f5e67ad01d4dd67e331ab5e6096"
RELEASES = FROZEN.parents[1] / "releases"


def verify(vault):
    policy = FROZEN / "exclude-a2z.json"
    require(parse(policy.read_bytes())["sources"] == ["a2z"])
    lock = parse((FROZEN / "retrieval.json").read_bytes())
    published = RELEASES / "gdd-v1/evaluation"
    expected = parse((RELEASES / "manifest.json").read_bytes())["gdd-v1/evaluation"]
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        view = directory / "view"
        info = export(vault, "evaluation", view, lock["lock_sha256"], policy, POLICY_SHA256)
        bundle(view, directory, info)
        for suffix, file, field in ((".zip", "bundle.zip", "zip_sha256"),
                                    (".receipt.json", "receipt.json", "receipt_sha256")):
            rebuilt = (directory / ("evaluation" + suffix)).read_bytes()
            require(digest(rebuilt) == expected[field] and rebuilt == (published / file).read_bytes())
    print("Matched GDD A2Z100 evaluation", expected["zip_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", type=Path, required=True)
    verify(parser.parse_args().vault)
