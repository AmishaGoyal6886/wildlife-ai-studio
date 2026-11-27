"""Bounded first-audio-stream decoding for compressed audio and video."""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

EXTENSIONS = ("wav", "ogg", "flac", "mp3", "m4a", "aac", "opus", "wma", "aiff", "amr", "mp4", "webm", "mpeg", "mpg")
DEMUXERS = "wav,ogg,flac,mp3,mov,aac,asf,aiff,amr,matroska,webm,mpeg"


def run_tool(args, output):
    # OS limits cover native decoder allocations, CPU time and uncompressed output.
    if os.name == "posix" and shutil.which("prlimit"):
        args = ["prlimit", "--as=805306368", "--cpu=25", "--fsize=94000000", "--", *args]
    subprocess.run(args, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.DEVNULL,
                   timeout=35, check=True)


def decode_media(file, max_bytes, seconds):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "upload"
        file.seek(0)
        with path.open("wb") as dest:
            while chunk := file.read(1024 * 1024):
                if dest.tell() + len(chunk) > max_bytes:
                    raise ValueError("Upload exceeds 64 MiB.")
                dest.write(chunk)
        options = ["-v", "error", "-protocol_whitelist", "file", "-format_whitelist", DEMUXERS,
                   "-max_alloc", "67108864", "-probesize", "5000000", "-analyzeduration", "5000000"]
        with tempfile.TemporaryFile() as meta:
            run_tool(["ffprobe", *options, "-select_streams", "a:0", "-show_entries",
                      "stream=sample_rate,channels,duration", "-of", "json", str(path)], meta)
            meta.seek(0)
            streams = json.load(meta).get("streams", [])
        if not streams:
            raise ValueError("The file contains no audio stream.")
        rate, channels = (int(streams[0][key]) for key in ("sample_rate", "channels"))
        if not (1000 <= rate <= 192000 and 1 <= channels <= 8):
            raise ValueError("Use 1–8 channels and a sample rate between 1 and 192 kHz.")
        # Keep the original channel mean and sample rate for the shared SOXR step.
        mix = "pan=mono|c0<" + "+".join(f"c{i}" for i in range(channels))
        with tempfile.TemporaryFile() as pcm:
            run_tool(["ffmpeg", "-nostdin", *options, "-threads", "1", "-filter_threads", "1",
                      "-i", str(path), "-map", "0:a:0", "-vn", "-sn", "-dn", "-t", str(seconds+0.01),
                      "-af", mix, "-ar", str(rate), "-f", "f32le", "pipe:1"], pcm)
            size = pcm.tell()
            if not 0 < size <= 4 * rate * seconds:
                raise ValueError("Recordings must contain audio and be at most two minutes long.")
            pcm.seek(0)
            return np.fromfile(pcm, dtype="<f4"), rate
