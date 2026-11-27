FROM node:22.16.0-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12.10-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libsndfile1 libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.txt .
# Match the CPU runtime used to verify the recovered TorchScript heads on Kaggle.
RUN pip install --no-cache-dir torch==2.11.0 --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg util-linux && rm -rf /var/lib/apt/lists/*
COPY --from=ui /ui/dist/ static/
COPY assets/model/ model/
COPY assets/perch_v2.onnx perch/perch_v2.onnx
RUN useradd -m -u 1000 wildlife
ENV HOME=/home/wildlife MPLCONFIGDIR=/tmp/mpl NUMBA_CACHE_DIR=/tmp/numba MODEL_DIR=/app/model PERCH_ONNX=/app/perch/perch_v2.onnx STATIC_DIR=/app/static OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
COPY docs/Perch-LICENSE.txt /app/licenses/Perch-LICENSE.txt
COPY backend/ backend/
USER wildlife
EXPOSE 7860
CMD ["uvicorn","backend.api:app","--host","0.0.0.0","--port","7860","--workers","1","--no-access-log"]
