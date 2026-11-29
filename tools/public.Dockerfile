# syntax=docker/dockerfile:1
FROM python:3.12.10-slim-bookworm
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libsndfile1 libgomp1 ffmpeg util-linux && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN pip install --no-cache-dir torch==2.11.0 --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r requirements.txt
ADD --checksum=sha256:bf0c8467a924cb074663970ca4a0ab1e143602121930209657d0dff5d5cefa1f https://huggingface.co/justinchuby/Perch-onnx/resolve/da88bf8c37c0b3068fc706fe509f633b9fbd28c1/perch_v2.onnx /app/perch/perch_v2.onnx
RUN chmod 444 /app/perch/perch_v2.onnx && useradd -m -u 1000 wildlife
COPY model/ model/
COPY backend/ backend/
COPY static/ static/
COPY Perch-LICENSE.txt /app/licenses/Perch-LICENSE.txt
ENV HOME=/home/wildlife MPLCONFIGDIR=/tmp/mpl NUMBA_CACHE_DIR=/tmp/numba MODEL_DIR=/app/model PERCH_ONNX=/app/perch/perch_v2.onnx STATIC_DIR=/app/static OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
USER wildlife
EXPOSE 7860
CMD ["sh","-c","exec uvicorn backend.public_api:app --host 0.0.0.0 --port ${PORT:-7860} --workers 1 --no-access-log"]
