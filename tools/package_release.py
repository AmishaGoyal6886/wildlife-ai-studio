"""Build a portable, checksummed project release without the separately retrieved backbone."""
import hashlib
import json
import zipfile
import argparse
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2.0"
OUT = ROOT.parent / f"WildlifeAI_Studio_v{VERSION}.zip"
SIDECAR = OUT.with_suffix(OUT.suffix + ".sha256")
MANIFEST = OUT.with_suffix(".manifest.json")


def include(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    parts = set(rel.parts)
    if parts & {".git", "__pycache__", "node_modules", "dist", ".venv"}:
        return False
    if path.name.startswith('.env') or path.name in {'viewer.json', 'htpasswd', 'kaggle.json', '.netrc'} or path.suffix.lower() in {'.pem', '.key'}:
        return False
    if rel.parts[0] == 'assets':
        return rel.as_posix() == 'assets/model.zip'
    if rel.parts[:2] == ("assets", "model"):
        return False
    if rel.as_posix() == "assets/perch_v2.onnx" or rel.suffix in {".pyc", ".log"}:
        return False
    return path.is_file()


def main() -> None:
    global OUT, SIDECAR, MANIFEST
    parser = argparse.ArgumentParser()
    parser.add_argument('--final', action='store_true', help='Add a final edition without replacing the original rollback ZIP')
    args = parser.parse_args()
    if args.final:
        OUT = ROOT.parent / f"WildlifeAI_Studio_v{VERSION}-final.zip"
        SIDECAR = OUT.with_suffix(OUT.suffix + '.sha256')
        MANIFEST = OUT.with_suffix('.manifest.json')
    files = sorted(p for p in ROOT.rglob("*") if include(p))
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in files:
            zf.write(path, (Path(f"wildlife-ai-studio-v{VERSION}") / path.relative_to(ROOT)).as_posix())
    with OUT.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    SIDECAR.write_text(f"{digest}  {OUT.name}\n", encoding="ascii")
    data = {
        "version": VERSION,
        "edition": "final" if args.final else "original",
        "source_commit": subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
        "built_on": date.today().isoformat(),
        "archive": OUT.name,
        "bytes": OUT.stat().st_size,
        "sha256": digest,
        "files": len(files),
        "perch_onnx_included": False,
        "perch_reason": "The separately retrieved ONNX matches the Apache-2.0 justinchuby/Perch-onnx artifact; tools/prepare.py retrieves it from its pinned source and verifies SHA-256.",
    }
    MANIFEST.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
