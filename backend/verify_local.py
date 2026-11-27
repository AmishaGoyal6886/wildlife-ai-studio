"""Run direct real-model checks on Windows without an in-process ASGI socketpair."""
import io
import json
import os
from pathlib import Path
import time

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MODEL_DIR", str(ROOT / "assets" / "model"))
os.environ.setdefault("PERCH_ONNX", str(ROOT / "assets" / "perch_v2.onnx"))

from .infer import InvalidAudio, Recognizer


def wav_bytes(audio, rate):
    data = io.BytesIO()
    sf.write(data, audio, rate, format="WAV", subtype="PCM_16")
    return data.getvalue()


def main():
    started = time.perf_counter()
    model = Recognizer(os.environ["MODEL_DIR"], os.environ["PERCH_ONNX"])
    evidence = {
        "runtime": "Windows CPU",
        "model_version": "wildlife-v3.1",
        "model_load_seconds": time.perf_counter() - started,
        "torch": __import__("torch").__version__,
    }

    synthetic = (ROOT / "demo" / "synthetic-chirps.wav").read_bytes()
    t = time.perf_counter()
    result = model.analyze(io.BytesIO(synthetic))
    evidence["synthetic_seconds"] = time.perf_counter() - t
    assert len(result["windows"]) == 2 and len(result["soundscape_classes"]) == 234
    assert all(len(w["soundscape_scores"]) == 234 for w in result["windows"])
    evidence["synthetic"] = {"windows": len(result["windows"]),
                             "classes": len(result["soundscape_classes"]),
                             "primary": result["primary"],
                             "alert_ids": [x["id"] for x in result["species_present"]]}
    repeated = model.analyze(io.BytesIO(synthetic))
    assert repeated == result
    evidence["repeat_deterministic"] = True

    silence = model.analyze(io.BytesIO(wav_bytes(np.zeros(8000, dtype=np.float32), 8000)))
    assert silence["primary"] is None and silence["species_present"] == []
    evidence["silence"] = {"no_primary": True, "no_alerts": True}

    try:
        model.analyze(io.BytesIO(b"not audio"))
    except InvalidAudio:
        evidence["invalid_audio_rejected"] = True
    else:
        raise AssertionError("Malformed audio was not rejected")

    evidence["passed"] = True
    out = ROOT / "demo" / "local-smoke.json"
    out.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    main()
