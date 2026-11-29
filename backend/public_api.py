"""Public-host resource limits around the frozen inference service."""
from collections import deque
from time import monotonic
import os

from fastapi.responses import JSONResponse

from .api import create_app
from .infer import InvalidAudio, RATE, Recognizer
from .species_names import apply_display_names

UPLOAD_MIB = 4
MAX_SECONDS = 20


class PublicRecognizer(Recognizer):
    def analyze_wave(self, wave):
        if len(wave) > MAX_SECONDS * RATE:
            raise InvalidAudio(f"Choose a recording of {MAX_SECONDS} seconds or less for the public demo.")
        return super().analyze_wave(wave)


def load():
    model = PublicRecognizer(os.environ["MODEL_DIR"], os.environ["PERCH_ONNX"])
    apply_display_names(model)
    return model


app = create_app(load, max_bytes=UPLOAD_MIB * 1024**2, max_seconds=MAX_SECONDS)
requests = deque()


@app.middleware("http")
async def public_quota(request, call_next):
    if request.url.path == "/api/analyze" and request.method == "POST":
        now = monotonic()
        while requests and requests[0] <= now - 60:
            requests.popleft()
        if len(requests) >= 6:
            return JSONResponse({"detail": "The public demo is busy. Try again in a minute."},
                                status_code=429, headers={"Retry-After": "60"})
        requests.append(now)
    return await call_next(request)
