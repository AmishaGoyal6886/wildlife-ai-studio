"""Rebuild the display-only cache from local taxonomy snapshots; uses no network."""
import argparse
import csv
import io
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def english_names(archive, wanted):
    """Join unambiguous animal species to globally listed English vernacular names."""
    ids = defaultdict(list)
    with zipfile.ZipFile(archive) as z:
        with z.open("taxa.csv") as stream:
            for row in csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig")):
                scientific = row["scientificName"]
                if scientific in wanted and row["kingdom"] == "Animalia" and row["taxonRank"] == "species":
                    ids[scientific].append(row["id"])
        by_id = {values[0]: sci for sci, values in ids.items() if len(values) == 1}
        with z.open("VernacularNames-english.csv") as stream:
            for row in csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig")):
                taxon = row["id"]
                if taxon in by_id and row["language"] == "en" and row["lexicon"] == "English" and not (row["locality"] or row["countryCode"]):
                    yield by_id[taxon], row["vernacularName"], f"iNaturalist:{taxon}"


def build(ebird, mdd, inat):
    entries = json.loads((ROOT / "backend/native_taxonomy.json").read_text(encoding="utf-8"))["entries"]
    with (ROOT / "assets/model/taxonomy.csv").open(encoding="utf-8-sig", newline="") as stream:
        specialist = list(csv.DictReader(stream))
    wanted = {r["scientific"] for r in entries if r["kind"] == "species"}
    wanted.update(r["scientific_name"] for r in specialist)
    cache = {}

    def add(scientific, english, source):
        english = english.strip()
        if scientific in wanted and english and english.casefold() != scientific.casefold():
            cache.setdefault(scientific, (english, source))

    for r in specialist:
        add(r["scientific_name"], r["common_name"], "BirdCLEF:" + r["primary_label"])
    with ebird.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            if r["CATEGORY"] == "species":
                add(r["SCIENTIFIC_NAME"], r["COMMON_NAME"], "eBird:" + r["SPECIES_CODE"])
    with mdd.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            add(r["sciName"].replace("_", " "), r["mainCommonName"], "MDD:" + r["id"])
    for scientific, english, source in english_names(inat, wanted - cache.keys()):
        add(scientific, english, source)
    # English Catalogue of Life record in GBIF's vernacularNames response for this species.
    add("Chiasmocleis mehelyi", "Mehely's Humming Frog", "GBIF:2421924")

    with (ROOT / "backend/species_names.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["scientific", "english", "source"])
        writer.writerows((s, *cache[s]) for s in sorted(cache))
    print(Counter(ref.split(":")[0] for _, ref in cache.values()))
    print("Native taxa with verified names:", sum(r["scientific"] in cache for r in entries if r["kind"] != "sound_event"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("ebird", "mdd", "inat"):
        parser.add_argument("--" + key, type=Path, required=True)
    build(**vars(parser.parse_args()))
