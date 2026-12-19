"""Package and verify each view separately; never send this script or the parent folder to a subject."""
from pathlib import Path
import argparse
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from projection import HERE, require
from read_view import digest, parse
from replay import save, invoke, header, FROZEN


def bundle(directory, dest, info):
    name = info["mode"]
    archive = dest / (name + ".zip")
    allowed = {"read_view.py", "view.json"}
    view = parse((directory / "view.json").read_bytes())
    require(digest((directory / "view.json").read_bytes()) == info["view_sha256"] and view["mode"] == name)
    require((directory / "read_view.py").read_bytes() == (HERE / "read_view.py").read_bytes())
    lock = parse((FROZEN / "lock.json").read_bytes())
    for r in view["rows"]:
        allowed.add("objects/" + r["sha256"])
        allowed.add("LICENSE-" + r["source"])
    with ZipFile(archive, "x") as z:
        for item in sorted(allowed):
            data = (directory / item).read_bytes()
            if item.startswith("objects/"):
                require(digest(data) == item.split("/")[1])
            if item.startswith("LICENSE-"):
                require(digest(data) == lock["sources"][item[8:]]["notice_sha256"])
            z.writestr(ZipInfo(item), data, compress_type=ZIP_DEFLATED)
    with TemporaryDirectory(dir=dest) as tmp, ZipFile(archive) as z:
        require(z.testzip() is None)
        z.extractall(tmp)
        request = dict(header(info, view["snapshot_id"]), command="open", id="demo",
                       key="input.sort_side@0.1.0" if name != "scoring"
                       else "a2z:contracts/small/bin_bit/rules.json")
        expected = "id_missing" if name == "evaluation" else "ok"
        answer = invoke(Path(tmp), info, request, 4 if name == "evaluation" else 0)
        require(answer["status"] == expected)
    receipt = dict(mode=name, zip_sha256=digest(archive.read_bytes()), view_sha256=info["view_sha256"],
                   filter_sha256=info["filter_sha256"], snapshot_id=view["snapshot_id"],
                   index_sha256=view["index_sha256"], sources_sha256=view["sources_sha256"],
                   catalog_version=view["catalog_version"])
    save(dest / (name + ".receipt.json"), receipt)
    print(name, receipt["zip_sha256"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("delivery", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    report = parse((args.delivery / "report.json").read_bytes())
    for mode in ("author", "evaluation", "scoring"):
        bundle(args.delivery / mode, args.out, report[mode])
