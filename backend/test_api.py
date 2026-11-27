"""Focused upload, codec and inference-contract checks; run python -m unittest backend.test_api."""
import io
import unittest
import numpy as np
import soundfile as sf
from fastapi.testclient import TestClient
from .api import create_app
from .infer import decode, InvalidAudio, MAX_BYTES, RATE


def audio_bytes(wave,rate,fmt="WAV"):
    data = io.BytesIO()
    sf.write(data,wave,rate,format=fmt)
    return data.getvalue()


class Stub:
    labels = list(range(234))
    focal_labels = list(range(206))
    eligible = np.arange(234)<15
    def analyze(self,file):
        return {"duration":len(decode(file))/RATE}


class AudioTests(unittest.TestCase):
    def test_codecs_stereo_resampling(self):
        for fmt in ("FLAC","OGG","WAV"):
            data = audio_bytes(np.full((3307,2),.1),22050,fmt)
            result = decode(io.BytesIO(data))
            self.assertEqual(result.shape,(4800,))
            self.assertTrue(np.isfinite(result).all())
            self.assertAlmostEqual(float(result.mean()),.1,places=2)

    def test_invalid(self):
        for b in (b"x",audio_bytes(np.zeros(121*8000),8000),audio_bytes(np.zeros(0),8000)):
            with self.assertRaises(InvalidAudio):
                decode(io.BytesIO(b))

    def test_private_uploads(self):
        data = audio_bytes(np.zeros(4000),8000)
        with TestClient(create_app(Stub)) as api:
            for name,b,expected in [("x.wav",data,200),("x.csv",data,415),("x.flac",b"invalid",422)]:
                response = api.post("/api/analyze",files={"file":(name,b)})
                self.assertEqual(response.status_code,expected,response.text)
                self.assertEqual(response.headers["cache-control"],"private, no-store")
            self.assertEqual(api.post("/api/analyze",content=b"invalid").status_code,415)
            self.assertEqual(api.post("/api/analyze",files={"wrong":("a.wav",data)}).status_code,400)
            self.assertEqual(api.post("/api/analyze",headers={"content-length":str(MAX_BYTES+70000)},files={"file":("a.wav",data)}).status_code,413)
            self.assertEqual(api.get("/api/info").json()["focal_classes"],206)

    def test_concurrency(self):
        import threading
        entered, release = threading.Event(), threading.Event()
        class Slow(Stub):
            def analyze(self,file):
                entered.set()
                release.wait(10)
                return super().analyze(file)
        files = {"file":("a.wav",audio_bytes(np.zeros(4000),8000))}
        with TestClient(create_app(Slow)) as api:
            first = threading.Thread(target=lambda:api.post("/api/analyze",files=files))
            first.start()
            try:
                self.assertTrue(entered.wait(3))
                self.assertEqual(api.post("/api/analyze",files=files).status_code,429)
            finally:
                release.set()
                first.join()


if __name__ == "__main__":
    unittest.main()
