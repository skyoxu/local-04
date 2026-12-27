"""Load immutable parsing and sequence profiles. ADR-0062."""
from .contracts import ROOT, parse, require
from .context_source import PIN as BASE, context
from .expanded_candidates import verified

PARSING = "22228f90c3bdd94d96891599554a9e1d6d91f67b827775f0d0c7f2c74def2b90"


def read(root,folder,pin,base,version,files):
    prefix = "mechanics/"+folder+"/"
    manifest = parse(verified(root,prefix+"manifest.json",pin))
    require(manifest["version"]==version and manifest["base"]==base
            and manifest["h2_eligible"] is False and set(manifest["files"])==files,
            "invalid retrieval profile")
    return {k:parse(verified(root,prefix+k,v)) for k,v in manifest["files"].items()}


def parsing(root=ROOT):
    data = context(root)
    read(root,"parsing",PARSING,BASE,"1.5.3",set())
    return dict(data,inference_version="1.5.3",inference_sha256=PARSING)
