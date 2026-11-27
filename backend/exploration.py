"""Native Perch candidates, descriptive uncertainty, and optional GBIF context.

No learned parameters or alert thresholds are changed here. A rank is not a detection.
"""
import json
import hashlib
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np

COUNTRIES = {"IN": "India", "FR": "France", "GB": "United Kingdom", "US": "United States", "BR": "Brazil"}


class NativeExplorer:
    def __init__(self):
        data = json.loads(Path(__file__).with_name("native_taxonomy.json").read_text(encoding="utf-8"))
        self.entries = data.pop("entries")
        self.metadata = data
        names = [x["label"] for x in self.entries]
        if len(names) != 14795 or hashlib.sha256("\n".join(names).encode()).hexdigest() != data["ordered_names_sha256"]:
            raise RuntimeError("Invalid native taxonomy.")
        self.species = np.array([x["index"] for x in self.entries if x["kind"] != "sound_event"])
        self.events = np.array([x["index"] for x in self.entries if x["kind"] == "sound_event"])

    def verify_mapping(self, indices, scientific):
        for index, name in zip(indices, scientific, strict=True):
            if index >= 0 and self.entries[int(index)]["scientific"] != name:
                raise RuntimeError(f"Native mapping mismatch for {name}.")

    def ranked(self, scores, indices, count):
        selected = indices[np.argsort(-scores[indices], kind="stable")[:count]]
        return [dict(**self.entries[int(i)], score=float(scores[i]), status="exploratory") for i in selected]

    def window(self, embedding, logits, focal, labels, transform, audible):
        flat = np.asarray(logits).ravel()
        if flat.size != 14795 or not np.isfinite(flat).all():
            raise RuntimeError("Unexpected native output.")
        scores = flat  # Preserve logit ordering; sigmoid can saturate and create false ties.
        candidates = self.ranked(scores, self.species, 20) if audible else []
        events = self.ranked(scores, self.events, 5) if audible else []
        best = labels[int(np.argmax(focal))]["scientific"]
        ordered = np.sort(focal)
        z = (np.asarray(embedding).ravel() - transform["center"])/np.maximum(transform["scale"], 1e-8)
        diagnostics = dict(
            audible=bool(audible),
            focal_margin=float(ordered[-1]-ordered[-2]),
            standardized_embedding_rms=float(np.sqrt(np.mean(z*z))),
            native_focal_disagreement=bool(candidates and candidates[0]["scientific"] != best),
            native_margin=float(candidates[0]["score"]-candidates[1]["score"]) if candidates else None,
            rejection_applied=False,
        )
        return dict(candidates=candidates, sound_events=events, uncertainty=diagnostics)

    def summary(self, windows):
        # Max over windows preserves a brief candidate; no mutually-exclusive softmax.
        scores = {}
        for i, window in enumerate(windows):
            for candidate in window["exploration"]["candidates"]:
                if candidate["id"] not in scores or candidate["score"] > scores[candidate["id"]]["score"]:
                    scores[candidate["id"]] = dict(**candidate, peak_window=i)
        candidates = sorted(scores.values(), key=lambda x: (-x["score"], x["index"]))[:20]
        return dict(candidates=candidates, status="exploratory_not_validated_alerts",
                    score_type="raw native Perch logit; uncalibrated ranking score, not a presence probability",
                    aggregation="maximum over five-second windows; not recording-average softmax",
                    uncertainty_policy="No OOD rejection threshold validated. Disagreement, margins and distance are advisory, not probabilities.",
                    taxonomy=self.metadata)

    def search(self, query, mode):
        query = query.strip().casefold()
        matches = [x for x in self.entries if x["kind"] != "sound_event" and
                   (query in x["label"].casefold() or query in x["common"].casefold())]
        return dict(total=len(matches), results=matches[:50], mode=mode)


def _get(path, params):
    req = Request("https://api.gbif.org/v1/"+path+"?"+urlencode(params), headers={"User-Agent": "WildlifeAIStudio/1.1 (species occurrence context)"})
    with urlopen(req, timeout=4) as response:
        return json.load(response)


@lru_cache(maxsize=2048)
def _occurrence(scientific, country):
    try:
        match = _get("species/match", dict(name=scientific, strict="true"))
        if match.get("matchType") != "EXACT" or match.get("canonicalName") != scientific or match.get("rank") != "SPECIES":
            return dict(status="unknown", reason="No exact GBIF species match")
        key = match.get("acceptedUsageKey") or match["usageKey"]
        count = _get("occurrence/search", dict(taxonKey=key, country=country, occurrenceStatus="PRESENT", hasCoordinate="true", limit=0))["count"]
        return dict(status="recorded" if count else "no_records", count=count,
                    source=f"https://www.gbif.org/occurrence/search?taxon_key={key}&country={country}")
    except (OSError, ValueError, KeyError):
        return dict(status="unknown", reason="Occurrence service unavailable")


def region_context(explorer, indices, country):
    def lookup(i):
        sp = explorer.entries[i]
        return dict(id=sp["id"], **_occurrence(sp["scientific"], country))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lookup, indices))
    return dict(country=country, country_name=COUNTRIES[country], results=results,
                disclosure="GBIF recorded occurrences, not a native-range or absence map. Introduced/captive records and sampling gaps are possible. Only candidate names and country are sent to GBIF; audio is not sent. Unrestricted predictions remain available.")
