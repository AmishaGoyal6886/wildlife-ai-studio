---
title: Wildlife AI Studio
emoji: 🐦
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
---
# Wildlife AI Studio

Upload WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4, WEBM, MPEG or MPG (up to 120 seconds and 64 MiB). For video, the first audio track is analyzed. The dominant-species head returns a primary identification or an uncertain result. An independent multilabel head can raise several species alerts in the same five-second interval. Select a timeline window to hear the corresponding audio. Export the scores and time ranges to JSON or CSV.

## Launch locally

From the extracted v1.0.2 release, with Docker, Python 3.11+ and authenticated Kaggle CLI 2.2.5:

    python tools/prepare.py
    docker compose up --build

Open http://localhost:7861. Preparation records the version 1 Perch conversion and verifies its SHA-256 digest from model-manifest.json. Kaggle CLI does not select a historical dataset version when downloading a file; the digest check rejects any changed file. If you already have the ONNX file, use python tools/prepare.py --onnx /path/to/perch_v2.onnx. The source checkout also needs assets/model.zip from the private GitHub release. The portable ZIP includes it.

For a Python-only Windows launch, make ffprobe and ffmpeg available on PATH. Install the tested CPU Torch and backend dependencies after preparing the model:

    python -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cpu
    python -m pip install -r backend/requirements.txt
    cd frontend
    npm ci
    npm run build
    cd ..
    $env:MODEL_DIR = (Resolve-Path assets/model).Path
    $env:PERCH_ONNX = (Resolve-Path assets/perch_v2.onnx).Path
    $env:STATIC_DIR = (Resolve-Path frontend/dist).Path
    python -m uvicorn backend.api:app --port 7861 --workers 1

The Docker image pins the same Torch 2.11.0 CPU runtime used by the successful Kaggle model and API parity checks.

Watch the [live dashboard demo](demo/live-dashboard.mp4) to see a synthetic audio upload, model output and timeline playback. The [results walkthrough](demo/demo-walkthrough.mp4) shows how the app handled the labeled development recordings.

On the prepared Windows PC, open http://127.0.0.1:7861 for the verified Docker container. To start it again after shutdown, run `wsl -d Ubuntu -u root -- docker start wildlife-ai-studio-v102` and allow the models to load.

## Architecture

    Browser: upload → audio player / clickable windows / score exports
                          ↓ multipart POST /api/analyze
    FastAPI: file validation → bounded worker → mono audio at 32 kHz
                          ↓ persistent Perch V2 ONNX
           Five-second views                  Half-window views
           206 focal classes                  234 soundscape classes
           ↓ probes + neural heads            ↓ ridge + native Perch fusion
           ranked focal alternatives          temporal smoothing + score percentiles
           ↓ complete-recording mean          ↓ class-specific alert thresholds
           primary or uncertain               concurrent alerts + exploratory rankings

A focal recording score aggregates focal windows and helps identify the predominant species. Soundscape percentiles rank scores against calibration audio. They are not probabilities. A detected window is an activity estimate. Precise call onset and offset have not been validated. Coverage is 234 scored classes, 75 evaluable AUC classes and 15 production alert classes.

## Research benchmarks

| Metric | Historical result | Evaluation unit |
| --- | ---: | --- |
| Independent five-second top-one accuracy | 76.054% | Individual focal window |
| Recording-aware accuracy | 93.153% | Recording prediction weighted by number of windows |
| Recording-level accuracy | 91.052% | One vote per focal recording |
| Calibrated pooled macro ROC-AUC | 0.87190 | 739 annotated intervals, 66 soundscapes, 75 species with both outcomes |
| Mean-fold raw macro ROC-AUC | 0.88675 | Mean across recording-group folds |

The focal audit has 32,114 windows and 4,269 recordings after exact-feature duplicate exclusions. The same recordings informed earlier project decisions. The soundscape thresholds used a 52-recording fit and a 14-recording calibration/reference subset. The new threshold replay uses distinct model-fit, calibration, threshold-development and evaluation groups. Its held-out groups have historical project exposure. Read evaluation/REPORT.md for class-level support, false alerts and uncertainty. Production retains 15 alerts. The remaining 219 species receive exploratory scores.

## Privacy and resources

One model worker handles one job at a time. Busy requests receive HTTP 429. Uploads are parsed in temporary storage, closed after inference and returned directly to the requester. API results have no public lookup URL and use private, no-store response headers. The browser clear/reset action releases local audio/results. Downloaded files remain under user control. Production deployment requires HTTPS and one Uvicorn worker. The Compose port binds to loopback.

## Attribution

Google Perch V2 is the frozen third-party backbone. The ONNX conversion is nikitababich/perchv2-onnx version 1. Its SHA-256 matches the Apache-2.0 [Perch ONNX release](https://huggingface.co/justinchuby/Perch-onnx/tree/da88bf8c37c0b3068fc706fe509f633b9fbd28c1). See docs/Perch-LICENSE.txt. The release retrieves this dependency from its original source and verifies its checksum. Project heads and calibration were developed using Tarang and Amisha’s Wildlife AI work and private Perch features. BirdCLEF 2026 supplies taxonomy and annotations. Source distribution is private. No private training audio, feature shards or third-party winner weights are bundled. The demonstration chirps are synthesized for this release.

## Verification and deployment

See the [v1.0.2 Docker format checks](demo/v1.0.2-local.json) and [HTTPS browser results](demo/v1.0.2-https.json).

The final inference notebook is [WildlifeAI.ipynb](notebooks/WildlifeAI.ipynb), also saved on Kaggle as [WildlifeAI College Audio Recognition](https://www.kaggle.com/code/tarang02agrawal/wildlifeai-college-audio-recognition). The API parity and runtime check is [WildlifeAI Dashboard Verification](https://www.kaggle.com/code/tarang02agrawal/wildlifeai-dashboard-verification). The reusable product CLI is python -m backend.infer --help. API tests are in backend/test_api.py, frontend tests run with npm test. Threshold evidence is in evaluation/. See [FINAL_REPORT.md](FINAL_REPORT.md) for measured results and limits.

## Temporary HTTPS demo

The password-protected Cloudflare Quick Tunnel forwards HTTPS to the prepared PC. Keep the PC awake and connected with Docker, the app, gateway and connector running. The URL is temporary and changes when the connector starts a new tunnel. Share the viewer password separately. To end remote access, run `wsl -d Ubuntu -u root -- docker stop wildlife-tunnel-v102`. The local dashboard remains available.

The browser uses a decoded mono WAV preview after analysis. CSV and JSON exports omit playback audio. The decoder uses the first audio stream and limits input size, duration, channels, sample rate and FFmpeg execution time. The backend keeps the original channel mean and 32 kHz SOXR preprocessing. Clips protected by DRM, video without audio, and unsupported codecs produce an error.

Source: https://github.com/Tarang06go/wildlife-ai-studio
