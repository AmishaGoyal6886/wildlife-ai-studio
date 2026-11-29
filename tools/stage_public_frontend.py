"""Add only public examples and the inference proxy to a built static dashboard."""
import csv
import json
from pathlib import Path
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "indian-nightjar.ogg": "nightjar",
    "overlapping-chorus.ogg": "chorus",
    "silence.wav": "silence",
}


def stage(dest, origin):
    with (ROOT / "backend/species_names.csv").open(encoding="utf-8") as f:
        names = {r["scientific"]: r["english"] for r in csv.DictReader(f)}

    def display_names(row):
        if row.get("scientific") and "common" in row and row.get("kind") != "sound_event":
            row["common"] = names.get(row["scientific"], "")
        return row

    for filename, case in CASES.items():
        with (ROOT / "evaluation/release-final" / (case + ".json")).open(encoding="utf-8") as f:
            snapshot = json.load(f, object_hook=display_names)
        (dest / "demos" / (filename + ".json")).write_text(
            json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (dest / ".vercelignore").write_text(".env*\n.git\n", encoding="utf-8")
    with urlopen(origin.rstrip("/") + "/api/info", timeout=90) as response:
        info = json.load(response)
    if (info["release"], info["focal_classes"], info["soundscape_classes"]) != ("1.2.0", 206, 234):
        raise ValueError("Unexpected inference service")
    (dest / "dashboard-info.json").write_text(json.dumps(info), encoding="utf-8")
    (dest / "vercel.json").write_text(json.dumps({
        "framework": None, "public": False,
        "rewrites": [
            {"source": "/api/info", "destination": "/dashboard-info.json"},
            {"source": "/api/:path*", "destination": origin.rstrip("/") + "/api/:path*"},
        ],
        "headers": [{"source": "/assets/(.*)", "headers": [
            {"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]}],
    }), encoding="utf-8")


if __name__ == "__main__":
    stage(Path(sys.argv[1]).resolve(), sys.argv[2])
