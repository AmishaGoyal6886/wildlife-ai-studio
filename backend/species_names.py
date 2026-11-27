"""Local, display-only English names for the dashboard."""
import csv
from itertools import chain
from pathlib import Path


def apply_display_names(model):
    with Path(__file__).with_name("species_names.csv").open(encoding="utf-8", newline="") as stream:
        names = {r["scientific"]: r["english"] for r in csv.DictReader(stream)}
    taxa = (r for r in model.explorer.entries if r["kind"] != "sound_event")
    for row in chain(taxa, model.focal_labels, model.labels):
        row["common"] = names.get(row["scientific"], "")
