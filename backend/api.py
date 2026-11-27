"""Single-worker private inference service; uvicorn backend.api:app --workers 1."""
import asyncio
from contextlib import asynccontextmanager
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser
from starlette.staticfiles import StaticFiles
from threadpoolctl import threadpool_limits

from .media import EXTENSIONS
from .infer import InvalidAudio, MAX_BYTES, MAX_SECONDS, Recognizer, VERSION


def create_app(factory=None):
    @asynccontextmanager
    async def lifespan(app):
        load = factory or (lambda: Recognizer(os.getenv("MODEL_DIR","/app/model"),os.getenv("PERCH_ONNX","/app/perch/perch_v2.onnx")))
        with threadpool_limits(limits=int(os.getenv("INFERENCE_THREADS","2")),user_api="blas"):
            app.state.model = await run_in_threadpool(load)
            app.state.busy = asyncio.Lock()
            yield
            app.state.model = None

    app = FastAPI(title="Wildlife AI", version=VERSION, lifespan=lifespan)

    @app.middleware("http")
    async def privacy(request,call_next):
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "private, no-store"
            response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/api/info")
    def info():
        model = app.state.model
        return dict(release="1.0.2",model_version=VERSION, focal_classes=len(model.focal_labels), soundscape_classes=len(model.labels),
                    alert_classes=int(model.eligible.sum()), max_seconds=MAX_SECONDS, max_bytes=MAX_BYTES,
                    formats=EXTENSIONS)

    @app.post("/api/analyze")
    async def analyze(request:Request):
        if request.headers.get("content-type","").split(";")[0].lower() != "multipart/form-data":
            raise HTTPException(415,"Use a multipart file upload.")
        try:
            size = int(request.headers.get("content-length","0"))
        except ValueError:
            raise HTTPException(400,"Invalid content length.")
        if size > MAX_BYTES + 65536:
            raise HTTPException(413,"Upload exceeds the 64 MiB limit.")
        if app.state.busy.locked():
            raise HTTPException(429,"Another recording is processing. Please retry shortly.",headers={"Retry-After":"5"})

        async def chunks():
            received = 0
            async for chunk in request.stream():
                received += len(chunk)
                if received > MAX_BYTES + 65536:
                    raise MultiPartException("Upload exceeds the 64 MiB limit.")
                yield chunk

        async with app.state.busy:
            try:
                form = await MultiPartParser(request.headers,chunks(),max_files=1,max_fields=0).parse()
            except MultiPartException as exc:
                raise HTTPException(413 if "64 MiB" in exc.message else 400,exc.message) from exc
            except ValueError as exc:
                raise HTTPException(400,"Invalid multipart data.") from exc
            try:
                upload = form.get("file")
                if not isinstance(upload,UploadFile) or not upload.filename:
                    raise HTTPException(400,"Choose a recording in the file field.")
                if (upload.size or 0) > MAX_BYTES:
                    raise HTTPException(413,"Upload exceeds the 64 MiB limit.")
                if Path(upload.filename).suffix.lower()[1:] not in EXTENSIONS:
                    raise HTTPException(415,"Use one of the supported audio or video formats.")
                try:
                    method = (app.state.model.analyze_with_playback if request.headers.get("x-audio-preview") == "wav" else app.state.model.analyze)
                    return await run_in_threadpool(method,upload.file)
                except InvalidAudio as exc:
                    raise HTTPException(422,str(exc)) from exc

            finally:
                await form.close()

    static = Path(os.getenv("STATIC_DIR","/app/static"))
    if static.is_dir():
        app.mount("/",StaticFiles(directory=static,html=True),name="dashboard")
    return app


app = create_app()

