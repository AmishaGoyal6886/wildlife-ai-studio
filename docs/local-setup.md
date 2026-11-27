# Local setup

From the extracted v1.1.0 release, with Docker, Python 3.11+ and authenticated Kaggle CLI 2.2.5:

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

