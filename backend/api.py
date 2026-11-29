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
from .exploration import COUNTRIES, region_context
from .infer import InvalidAudio, MAX_BYTES, MAX_SECONDS, Recognizer, VERSION
from .species_names import apply_display_names


def load_dashboard_model():
    model = Recognizer(os.getenv("MODEL_DIR", "/app/model"), os.getenv("PERCH_ONNX", "/app/perch/perch_v2.onnx"))
    apply_display_names(model)
    return model


def create_app(factory=None, *, max_bytes=MAX_BYTES, max_seconds=MAX_SECONDS):
    @asynccontextmanager
    async def lifespan(app):
        load = factory or load_dashboard_model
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
        return dict(release="1.2.0",model_version=VERSION, focal_classes=len(model.focal_labels), soundscape_classes=len(model.labels),
                    alert_classes=int(model.eligible.sum()), max_seconds=max_seconds, max_bytes=max_bytes,
                    formats=EXTENSIONS, native_taxonomy=getattr(getattr(model,"explorer",None),"metadata",None), countries=COUNTRIES)

    @app.get("/api/species")
    def species(q: str = "", mode: str = "broad"):
        if len(q) > 100 or mode not in {"broad", "specialized"}:
            raise HTTPException(400,"Invalid species search.")
        if mode == "broad":
            return app.state.model.explorer.search(q, mode)
        matches = [s for s in app.state.model.labels if q.casefold() in (s["common"]+" "+s["scientific"]).casefold()]
        return dict(total=len(matches), results=matches[:50], mode=mode)

    @app.get("/api/region")
    async def region(country: str, indices: str):
        try:
            ids = list(dict.fromkeys(int(x) for x in indices.split(",")))
            if country not in COUNTRIES or not 1 <= len(ids) <= 20:
                raise ValueError()
            if any(i < 0 or i >= 14795 or app.state.model.explorer.entries[i]["kind"] == "sound_event" for i in ids):
                raise ValueError()
        except ValueError:
            raise HTTPException(400,"Choose a supported country and up to 20 native taxa.")
        return await run_in_threadpool(region_context,app.state.model.explorer,ids,country)

    @app.post("/api/analyze")
    async def analyze(request:Request, country: str = ""):
        if country and country not in COUNTRIES:
            raise HTTPException(400,"Unsupported country context.")
        if request.headers.get("content-type","").split(";")[0].lower() != "multipart/form-data":
            raise HTTPException(415,"Use a multipart file upload.")
        try:
            size = int(request.headers.get("content-length","0"))
        except ValueError:
            raise HTTPException(400,"Invalid content length.")
        size_error = f"Upload exceeds the {max_bytes // 1024**2} MiB limit."
        if size > max_bytes + 65536:
            raise HTTPException(413,size_error)
        if app.state.busy.locked():
            raise HTTPException(429,"Another recording is processing. Please retry shortly.",headers={"Retry-After":"5"})

        async def chunks():
            received = 0
            async for chunk in request.stream():
                received += len(chunk)
                if received > max_bytes + 65536:
                    raise MultiPartException(size_error)
                yield chunk

        async with app.state.busy:
            try:
                form = await MultiPartParser(request.headers,chunks(),max_files=1,max_fields=0).parse()
            except MultiPartException as exc:
                raise HTTPException(413 if exc.message == size_error else 400,exc.message) from exc
            except ValueError as exc:
                raise HTTPException(400,"Invalid multipart data.") from exc
            try:
                upload = form.get("file")
                if not isinstance(upload,UploadFile) or not upload.filename:
                    raise HTTPException(400,"Choose a recording in the file field.")
                if (upload.size or 0) > max_bytes:
                    raise HTTPException(413,size_error)
                if Path(upload.filename).suffix.lower()[1:] not in EXTENSIONS:
                    raise HTTPException(415,"Use one of the supported audio or video formats.")
                try:
                    method = (app.state.model.analyze_with_playback if request.headers.get("x-audio-preview") == "wav" else app.state.model.analyze)
                    result = await run_in_threadpool(method,upload.file)
                    if country and result.get("unified"):
                        indices = list(dict.fromkeys(s["native_index"] for s in result["unified"]["candidates"] if s.get("native_index") is not None))[:12]
                        if indices:
                            context = await run_in_threadpool(region_context,app.state.model.explorer,indices,country)
                            result["unified"]["geography"] = context
                        else:
                            result["unified"]["geography"] = dict(country=country,country_name=COUNTRIES[country],results=[],disclosure="No native candidates available for occurrence lookup.")
                    return result
                except InvalidAudio as exc:
                    raise HTTPException(422,str(exc)) from exc

            finally:
                await form.close()

    static = Path(os.getenv("STATIC_DIR","/app/static"))
    if static.is_dir():
        app.mount("/",StaticFiles(directory=static,html=True),name="dashboard")
    return app


app = create_app()

