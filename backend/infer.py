"""Persistent inference for the Wildlife AI V3 frozen focal and soundscape heads."""
import argparse
import base64
import csv
import io
import json
import os
import subprocess
from .media import decode_media
from .exploration import NativeExplorer
from .unified import UnifiedDecision
from pathlib import Path

import joblib
import numpy as np
import soundfile as sf
import soxr
from PIL import Image
from scipy.signal import spectrogram
from scipy.special import expit

VERSION = "wildlife-v3.1"
RATE = 32000
WINDOW = 160000
MAX_SECONDS = 120
MAX_BYTES = 64 * 1024 * 1024
FORMATS = {"WAV", "WAVEX", "FLAC", "OGG"}


class InvalidAudio(ValueError):
    pass


def decode(file):
    if isinstance(file, (Path, str)):
        with open(file, "rb") as stream:
            return decode(stream)
    file.seek(0, 2)
    if file.tell() > MAX_BYTES:
        raise InvalidAudio("Upload exceeds 64 MiB.")
    file.seek(0)
    try:
        with sf.SoundFile(file) as stream:
            if stream.format not in FORMATS:
                raise sf.LibsndfileError(1)
            if not (1 <= stream.channels <= 8 and 1000 <= stream.samplerate <= 192000):
                raise InvalidAudio("Use 1–8 channels and a sample rate between 1 and 192 kHz.")
            rate = stream.samplerate
            if not 0 < stream.frames <= MAX_SECONDS * rate:
                raise InvalidAudio("Recordings must contain audio and be at most two minutes long.")
            # Downmix blocks before concatenation to bound transient memory for multichannel input.
            chunks = []
            frames = 0
            for block in stream.blocks(blocksize=32768, dtype="float32", always_2d=True):
                frames += len(block)
                if frames > MAX_SECONDS * rate:
                    raise InvalidAudio("Recordings must be at most two minutes long.")
                chunks.append(block.mean(axis=1))
            if not chunks:
                raise InvalidAudio("No decodable audio samples.")
            wave = np.concatenate(chunks)
    except (sf.LibsndfileError, RuntimeError, OSError):
        try:
            wave, rate = decode_media(file, MAX_BYTES, MAX_SECONDS)
        except ValueError as exc:
            raise InvalidAudio(str(exc)) from exc
        except (OSError, subprocess.SubprocessError, KeyError) as exc:
            raise InvalidAudio("The audio file could not be decoded.") from exc
    if not np.isfinite(wave).all():
        raise InvalidAudio("The recording contains invalid samples.")
    if rate != RATE:
        # Match librosa.load's soxr_hq and ceil output length.
        expected = int(np.ceil(len(wave) * RATE / rate))
        wave = soxr.resample(wave, rate, RATE, quality="HQ")[:expected]
        wave = np.pad(wave, (0, max(0, expected - len(wave))))
    return wave


def graphics(wave):
    bins = min(512, len(wave))
    peaks = [float(chunk[np.argmax(np.abs(chunk))]) for chunk in np.array_split(wave, bins)]
    # Fixed FFT size, temporal decimation limits rendering cost on long recordings.
    padded = np.pad(wave, (0, max(0, 512-len(wave))))
    _, _, power = spectrogram(padded, fs=RATE, nperseg=512, noverlap=256)
    if power.shape[1] > 900:
        power = np.stack([group.max(axis=1) for group in np.array_split(power,900,axis=1)],axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-15))
    values = np.clip((db - max(-125., float(db.max())-75.))/75., 0., 1.)
    ramp = np.array([[12,22,33],[21,48,67],[30,102,103],[90,163,133],[234,205,122],[255,246,210]])
    positions = np.linspace(0, 1, len(ramp))
    pixels = np.stack([np.interp(values[::-1], positions, channel) for channel in ramp.T],axis=-1).astype("uint8")
    img = Image.fromarray(pixels)
    img.thumbnail((900,257))
    image = io.BytesIO()
    img.save(image, format="PNG")
    return peaks, base64.b64encode(image.getvalue()).decode("ascii")


class Recognizer:
    def __init__(self, bundle, onnx):
        import importlib.util
        import onnxruntime as ort
        import torch
        root = Path(bundle)
        focal = root / "independent_five_second_champion"

        def load_module(name, path):
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module

        focal_module = load_module("project_focal", focal / "inference_audio.py")
        self.sed_scores = load_module("project_reference", root / "recognize.py").sed_scores
        # Reuse the champion scoring method with only its inference dependencies.
        self.focal = focal_module.IndependentFocal.__new__(focal_module.IndependentFocal)
        for attr, filename in [("emb_probe", "probe_False.joblib"), ("native_probe", "probe_True.joblib")]:
            setattr(self.focal, attr, joblib.load(focal / filename))
        threads = max(1, min(4, int(os.getenv("INFERENCE_THREADS","2"))))
        torch.set_num_threads(threads)
        for name in ["reg","angular"]:
            path = focal / ("regularized.jit" if name == "reg" else "angular.jit")
            setattr(self.focal, name, torch.jit.load(str(path), map_location="cpu").eval())
        self.focal.mapping = np.load(focal / "mapped_indices.npy")
        self.focal.classes = np.load(focal / "focal_classes.npy")
        with np.load(focal / "transform.npz") as arrays:
            self.focal.transform = dict(arrays)
        self.focal.champion = json.loads((focal / "independent_champion.json").read_text())
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        self.engine = ort.InferenceSession(str(onnx), sess_options=opts, providers=["CPUExecutionProvider"])
        inp = self.engine.get_inputs()[0]
        self.input_name = inp.name
        self.batch = 1 if isinstance(inp.shape[0], int) else 3
        if isinstance(inp.shape[0], int) and inp.shape[0] != 1:
            raise RuntimeError("Unsupported fixed Perch batch size.")
        self.sed = joblib.load(root / "soundscape_phase3_sed.joblib")
        self.thresholds = np.load(root / "thresholds.npy")
        self.eligible = self.thresholds <= 1
        with (root / "taxonomy.csv").open(encoding="utf-8-sig", newline="") as fh:
            self.names = {r["primary_label"]: dict(id=r["primary_label"], common=r["common_name"], scientific=r["scientific_name"]) for r in csv.DictReader(fh)}
        self.focal_labels = [self.names[str(k)] for k in self.focal.classes]
        self.labels = [dict(**self.names[str(k)], alert_eligible=bool(ok)) for k,ok in zip(self.sed["classes"], self.eligible, strict=True)]
        if len(self.focal_labels) != 206 or len(self.labels) != 234:
            raise RuntimeError("Incompatible model taxonomy.")
        self.explorer = NativeExplorer()
        self.explorer.verify_mapping(self.focal.mapping, [x["scientific"] for x in self.focal_labels])
        covered = self.sed["native_covered"]
        self.explorer.verify_mapping(self.sed["native_index"][covered], [x["scientific"] for x, ok in zip(self.labels, covered) if ok])
        self.unifier = UnifiedDecision([s["scientific"] for s in self.focal_labels], [s["scientific"] for s in self.explorer.entries if s["scientific"]])

    def analyze(self, file):
        return self.analyze_wave(decode(file))

    def analyze_with_playback(self, file):
        wave = decode(file)
        result = self.analyze_wave(wave)
        buffer = io.BytesIO()
        sf.write(buffer, wave, RATE, format="WAV", subtype="PCM_16")
        result["playback_wav"] = base64.b64encode(buffer.getbuffer()).decode("ascii")
        return result

    def analyze_wave(self, wave):
        starts = np.arange(0, len(wave), WINDOW)/RATE
        duration = len(wave)/RATE
        probs, features, native, valid, exploration = [], [], [], [], []
        covered = self.sed["native_covered"]
        for offset in range(0, len(wave), WINDOW):
            chunk = wave[offset:offset+WINDOW]
            valid.append(np.abs(chunk).max() > 1e-5)
            full = np.pad(chunk,(0,WINDOW-len(chunk)))
            pcm = np.floor(np.clip(full,-1,32767/32768)*32768)/32768
            inputs = [pcm] + [np.pad(half,(0,WINDOW//2)) for half in np.split(full,2)]
            inputs = np.stack([x*(.25/max(np.abs(x).max(),1e-12)) for x in inputs]).astype("float32")
            rows = []
            for i in range(0,3,self.batch):
                emb, logits = self.engine.run(["embedding","label"],{self.input_name:inputs[i:i+self.batch]})
                rows.extend(zip(emb,logits))
            probs.append(self.focal.classify_features(*rows[0]))
            exploration.append(self.explorer.window(*rows[0], probs[-1], self.focal_labels, self.focal.transform, valid[-1]))
            features.append([r[0].ravel() for r in rows[1:]])
            pair = np.zeros((2,len(covered)))
            for i, (_, logits) in enumerate(rows[1:]):
                pair[i,covered] = expit(logits.ravel()[self.sed["native_index"][covered]])
            native.append(pair)
        ranks, _ = self.sed_scores(self.sed, np.array(features), np.array(native), starts)
        alerts = (ranks >= self.thresholds) & np.asarray(valid)[:,None]

        def top(values,labels,key):
            return [dict(**labels[j], **{key:float(values[j])}) for j in np.argsort(-values,kind="stable")[:5]]

        windows = []
        for i, t in enumerate(starts):
            windows.append(dict(start=float(t),end=min(t+5,duration),focal=top(probs[i],self.focal_labels,"score"),
                                detections=[dict(**self.labels[j], percentile=float(ranks[i,j])) for j in np.flatnonzero(alerts[i])],
                                soundscape_alternatives=top(ranks[i],self.labels,"percentile"),soundscape_scores=ranks[i].tolist(),
                                exploration=exploration[i]))
        record = top(np.mean(probs,axis=0), self.focal_labels,"score")
        primary = record[0] if any(valid) and record[0]["score"] >= .5 else None
        waveform, image = graphics(wave)
        return dict(model_version=VERSION,duration=duration,primary=primary,recording_alternatives=record,
                    unified=self.unifier.apply(windows),
                    exploration=self.explorer.summary(windows),
                    species_present=[self.labels[j] for j in np.flatnonzero(alerts.any(axis=0))], windows=windows,
                    waveform=waveform,spectrogram=image,soundscape_classes=self.labels,
                    score_types={"focal":"ensemble score","soundscape":"calibration reference percentile (0–1)"})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("audio",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--bundle",default=os.environ.get("MODEL_DIR","/app/model"))
    p.add_argument("--onnx",default=os.environ.get("PERCH_ONNX","/app/perch/perch_v2.onnx"))
    args = p.parse_args()
    result = Recognizer(args.bundle,args.onnx).analyze(args.audio)
    args.output.write_text(json.dumps(result,ensure_ascii=False),encoding="utf-8")


if __name__ == "__main__":
    main()

