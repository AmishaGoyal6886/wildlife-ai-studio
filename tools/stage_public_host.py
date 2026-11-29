"""Assemble a private Vercel build context from the existing, hash-checked model."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def stage(dest):
    manifest = json.loads((ROOT / "model-manifest.json").read_text())
    for name, expected in manifest["heads"]["members"].items():
        source = ROOT / "assets/model" / name
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Model integrity check failed for {name}")
        target = dest / "model" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (dest / "backend").mkdir(exist_ok=True)
    for name in ("__init__.py", "api.py", "public_api.py", "infer.py", "media.py", "exploration.py",
                 "unified.py", "species_names.py", "species_names.csv", "native_taxonomy.json",
                 "unified_policy.json", "requirements.txt"):
        shutil.copyfile(ROOT / "backend" / name, dest / "backend" / name)
    shutil.copytree(ROOT / "frontend/dist", dest / "static", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "docs/Perch-LICENSE.txt", dest / "Perch-LICENSE.txt")
    shutil.copyfile(ROOT / "tools/public.Dockerfile", dest / "Dockerfile.vercel")
    (dest / ".vercelignore").write_text(".env*\n.git\n**/__pycache__\n", encoding="utf-8")
    (dest / "vercel.json").write_text(json.dumps({
        "framework": "container", "public": False, "env": {"PORT": "7860"},
    }), encoding="utf-8")


if __name__ == "__main__":
    stage(Path(sys.argv[1]).resolve())
