"""Reproduce the project CPU measurements and reference comparisons on the private Kaggle inputs."""
import hashlib
import importlib.metadata as md
import io
import json
import os
from pathlib import Path
import resource
import sys
import time
import unittest

import numpy as np
import soundfile as sf
from fastapi.testclient import TestClient
from .api import app
from .demo import generate
from .test_api import audio_bytes

root = Path("/kaggle/input")
out = Path("/kaggle/working/evidence")
out.mkdir(parents=True,exist_ok=True)
bundle = next(root.rglob("thresholds.npy")).parent
onnx = next(root.rglob("perch_v2.onnx"))
os.environ.update(MODEL_DIR=str(bundle),PERCH_ONNX=str(onnx))
comp = root/"competitions/birdclef-2026"
start = time.perf_counter
metrics = {"scope":"Kaggle CPU, in-process multipart HTTP TestClient, includes decoding and response serialization; parity uses previously evaluated development examples.",
           "versions":{p:md.version(p) for p in ("onnxruntime","torch","numpy","scikit-learn","fastapi","starlette","scipy","soundfile","soxr","librosa","joblib","pandas","Pillow")},
           "cpu": next((l.split(":",1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("model name")),"unknown")}
def save():
    (out/"verification.json").write_text(json.dumps(metrics,indent=2))
def summary(r):
    return {"duration":r["duration"],"alert_ids":[d["id"] for d in r["species_present"]],"primary":r["primary"],"windows":len(r["windows"])}
with onnx.open("rb") as fh:
    metrics["onnx_sha256"] = hashlib.file_digest(fh,"sha256").hexdigest()
metrics["onnx_bytes"] = onnx.stat().st_size
tests = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromName("backend.test_api"))
metrics["unit_tests"] = {"run":tests.testsRun,"passed":tests.wasSuccessful(),"errors":str(tests.errors),"failures":str(tests.failures)}
save()
assert tests.wasSuccessful()
t0 = start()
with TestClient(app) as api:
    metrics["model_load_s"] = start()-t0
    metrics["info"] = api.get("/api/info").json()
    metrics["perch_batch"] = app.state.model.batch
    def predict(name,data,tag):
        t = start()
        response = api.post("/api/analyze",files={"file":(name,data)})
        metrics.setdefault("request_seconds",{})[tag] = start()-t
        assert response.status_code==200, (tag,response.text[:200])
        r = response.json()
        assert len(r["soundscape_classes"])==234 and all(len(w["soundscape_scores"])==234 for w in r["windows"])
        return r
    source = comp/"train_soundscapes/BC2026_Train_0052_S22_20220210_210000.ogg"
    with sf.SoundFile(source) as stream:
        stream.seek(25*stream.samplerate)
        mem = io.BytesIO()
        sf.write(mem,stream.read(5*stream.samplerate),stream.samplerate,subtype="FLOAT",format="WAV")
    frog = predict("frogs.wav",mem.getvalue(),"first_five_seconds")
    metrics["overlapping_species"] = summary(frog)
    (out/"overlapping-five-second.json").write_text(json.dumps(frog,ensure_ascii=False))
    assert set(metrics["overlapping_species"]["alert_ids"]) == {"24279","555146","65380","66971"}
    repeat = predict("repeat.wav",mem.getvalue(),"warm_five_seconds")
    assert repeat == frog
    metrics["same_worker_determinism"] = True
    # Compare full raw results on the same 12-window real soundscape as the frozen reference.
    name = "BC2026_Train_0063_S19_20241214_190000.ogg"
    multi = predict("soundscape.ogg",(comp/"train_soundscapes"/name).read_bytes(),"warm_60s_soundscape")
    (out/"soundscape-60s.json").write_text(json.dumps(multi,ensure_ascii=False))
    with np.load(bundle.parent/"multi/scores.npz") as ref:
        ranks = np.array([w["soundscape_scores"] for w in multi["windows"]])
        ids = [d["id"] for d in multi["soundscape_classes"]]
        assert list(ref["soundscape_classes"])==ids
        def focal_diff(w,vec,classes):
            idx = np.argsort(-vec)[:5]
            assert [d["id"] for d in w["focal"]] == classes[idx].tolist()
            return max(abs(w["focal"][k]["score"]-float(vec[j])) for k,j in enumerate(idx))
        diff = [focal_diff(w,v,ref["focal_classes"]) for w,v in zip(multi["windows"],ref["focal"],strict=True)]
        metrics["soundscape_reference"] = dict(summary(multi), max_top5_focal_error=max(diff),max_all_234_rank_error=float(np.max(abs(ranks-ref["soundscape"]))),values=int(ranks.size))
        save()
        assert max(diff)<1e-4 and np.allclose(ranks,ref["soundscape"],atol=1e-6)
    # Short excerpt respects the upload duration cap on the original 138-second focal recording.
    source = next((comp/"train_audio").rglob("XC252355.ogg"))
    with sf.SoundFile(source) as stream:
        mem = io.BytesIO()
        sf.write(mem,stream.read(5*stream.samplerate),stream.samplerate,format="WAV",subtype="FLOAT")
    single = predict("focal.wav",mem.getvalue(),"warm_single")
    (out/"focal-five-second.json").write_text(json.dumps(single,ensure_ascii=False))
    with np.load(bundle.parent/"single/scores.npz") as ref:
        err = focal_diff(single["windows"][0],ref["focal"][0],ref["focal_classes"])
        metrics["focal_reference"] = dict(summary(single),max_top5_error=err)
        assert err<1e-4
    silence = predict("silence.wav",audio_bytes(np.zeros(8000),8000),"short_silence")
    assert silence["primary"] is None and silence["species_present"]==[] and silence["windows"][0]["end"]==1.
    metrics["silence"] = summary(silence)
    rng=np.random.default_rng(937)
    noisy=predict("noise.flac",audio_bytes(rng.normal(0,.03,(7000,2)),44100,"FLAC"),"short_stereo_noise")
    metrics["stereo_noise"] = summary(noisy)
    generate(out/"synthetic-chirps.wav")
    synthetic=predict("synthetic-chirps.wav",(out/"synthetic-chirps.wav").read_bytes(),"synthetic_8s")
    (out/"synthetic-result.json").write_text(json.dumps(synthetic,ensure_ascii=False))
    metrics["synthetic"] = summary(synthetic)
metrics["peak_process_rss_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
metrics["passed"] = True
save()
print("VERIFIED",json.dumps(metrics))

