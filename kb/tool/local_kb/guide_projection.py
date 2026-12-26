"""Build the bilingual search projection from reviewed design data. ADR-0051."""
from .contracts import ROOT, digest, parse, require
from .paths import checked

STEAM = "mechanics/v3/steam.json"
GUIDES = "mechanics/v3/original-guides.json"
PINS = {'mechanics/v3/original-guides.json': 'db22723fef71bf0f602376c376311c39656ed2624443ad5b0f6b76c84713c7a5', 'mechanics/v3/steam.json': '6837baaedad6111e0c67ada8c7ea8711b9062877e64c04bdf5939824c01460ec'}


def read_source(name):
    data = checked(ROOT, name).read_bytes()
    require(digest(data) == PINS[name], "guide source drift")
    return parse(data)


def check_card(row, card, labels):
    require(card["entry_sha256"] == row["entry_sha256"], "guide revision mismatch")
    require(card["primary"] and set(card["primary"]) <= labels.keys(), "unexpected primary genre")
    require(card["keywords"] and card["zh"] and card["en"] == row["title"], "invalid guide title")
    require(all(card[key].strip() for key in ("decision", "advance", "failure", "contrast")),
            "missing gameplay boundary")
    review = card["review"]
    require([r["section"] for r in review] == row["details"]["sections"], "section mismatch")
    require([r["placeholder"] for r in review if "placeholder" in r] ==
            row["details"]["known_gaps"], "unreviewed design field")
    require(all(r["project_choice"].strip() and r["rule"].strip() for r in review),
            "incomplete design review")


def project(row):
    if row["fixture"] or row["archive_state"] != "present":
        return row
    original = read_source(GUIDES).get(row["ref"])
    if not original and "design" not in row["details"]:
        return row
    steam = read_source(STEAM)
    card = original or dict(row["details"]["design"], entry_sha256=row["entry_sha256"])
    labels = steam["labels"]
    check_card(row, card, labels)
    names = [term for zh in card["primary"] for term in (zh, labels[zh])]
    tags = steam["related"][row["id"]]
    card = dict(card, related_examples=tags)
    aliases = list(dict.fromkeys([*row["aliases"], card["zh"], *card["keywords"]]))
    return dict(row, aliases=aliases, facets=dict(row["facets"], steam_genre=names,
                    related_genre=tags["genre_examples"], related_subgenre=tags["subgenre_examples"]),
                details=dict(row["details"], design=card, taxonomy_source=steam["source"]))
