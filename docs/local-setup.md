# Reproducible installation and restart

The **v1.2.0-final** portable ZIP is a supplemental edition of v1.2.0, with the same frozen inference assets and policy. The original release ZIP and rollback tags remain intact. Access to the private release/model bundle is required; public demonstration audio and video do not include model weights.

## Portable Docker setup

Prerequisites: Docker Engine with Compose v2 (or Docker Desktop), Python 3.11+, at least 3 GiB available container memory plus host overhead, disk space for the backbone/image, and authenticated Kaggle CLI only if the backbone is not already cached. From the extracted project directory:

```sh
python tools/prepare.py --onnx /absolute/path/to/cached/perch_v2.onnx
python tools/prepare.py --check-only
python tools/verify_freeze.py
docker compose up -d --build
docker compose ps
```

Without a cached backbone, `python tools/prepare.py` downloads its pinned artifact via the existing Kaggle login. Never put a token in a command or README. The final ZIP includes private head archive `assets/model.zip`, not the large Perch ONNX. Preparation verifies every model member and the backbone SHA-256. `--check-only` verifies current extracted files without overwriting them. [Model manifest](../model-manifest.json).

Open **http://127.0.0.1:7861**. Allow the persistent model worker to initialize. Restart and inspect:

```sh
docker compose restart wildlife
docker compose ps
docker compose logs --tail 30 wildlife
```

Stop with `docker compose stop wildlife`; resume with `docker compose up -d`. Do not run a second deployment on port 7861 while the owner's existing container occupies it.

## Exact commands for the owner's existing Windows/WSL deployment

The legacy container names are preserved to avoid disrupting the existing gateway:

```powershell
wsl -d Ubuntu -u root -- docker start wildlife-ai-studio-v102 wildlife-gateway-v102 wildlife-tunnel-v102
wsl -d Ubuntu -u root -- docker restart wildlife-ai-studio-v102
wsl -d Ubuntu -u root -- docker ps --format "table {{.Names}}	{{.Status}}	{{.Ports}}"
```

Local URL: **http://127.0.0.1:7861**. The password-protected HTTPS address is a temporary Cloudflare Tunnel, not permanent hosting. Restarting the tunnel may change it. Recover its assigned address without displaying any credentials:

```powershell
wsl -d Ubuntu -u root -- docker logs --tail 80 wildlife-tunnel-v102 2>&1 | Select-String 'https://[a-z0-9-]+\.trycloudflare\.com'
```

Keep the existing gateway credential file private. Do not expose Docker's unauthenticated local port directly to the internet. If the tunnel is unavailable, use the shareable recorded demo.

## Direct CPU Python launch (optional)

Install FFmpeg/ffprobe on PATH, Node 22.16.0 and Python 3.12.10. Use a virtual environment, then:

```sh
python -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r backend/requirements.txt
cd frontend
npm ci
npm test
npm run build
cd ..
```

On PowerShell set paths and run one worker:

```powershell
$env:MODEL_DIR = (Resolve-Path assets/model).Path
$env:PERCH_ONNX = (Resolve-Path assets/perch_v2.onnx).Path
$env:STATIC_DIR = (Resolve-Path frontend/dist).Path
python -m uvicorn backend.api:app --port 7861 --workers 1
```

No GPU or training is required. Version-pinned Python/npm dependencies and model hashes aid reproduction; apt repositories and base-image tags may change, so bit-for-bit identical future images are not promised. The verified runtime image ID and final checks are saved with release evidence. If installation fails, retain the working container rather than changing model or threshold artifacts.
