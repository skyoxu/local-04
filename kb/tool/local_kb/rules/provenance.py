"""ADR-0033 requires an identifiable source and a fixed revision."""
import re

from ..contracts import require
from ..paths import safe_relative


def validate(entry):
    provenance = entry["provenance"]
    require(re.fullmatch(r"[0-9a-fA-F]{7,64}|[vV]?[0-9]+(?:[.+-][A-Za-z0-9]+)*",
                         provenance["revision"]),
            "provenance.revision: expected a fixed revision")
    require(not provenance["source"].startswith(("/", "\\")) and
            not re.match(r"^[A-Za-z]:", provenance["source"]), "provenance.source: absolute path")
    if "path" in provenance:
        try:
            safe_relative(provenance["path"])
        except ValueError as exc:
            raise ValueError(f"provenance.path: {exc}") from exc
    if "url" in provenance:
        require(re.fullmatch(r"https://[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?"
                             r"(?::[0-9]+)?(?:[/?#][^\s\\]*)?", provenance["url"]),
                "provenance.url: expected an HTTPS URL")
