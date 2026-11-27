"""Read-only freeze check; source-text line endings normalize to LF, model bytes do not."""
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[1]
expected = json.loads((root / 'evaluation/release-final/frozen-sha256.json').read_text(encoding='utf-8'))
for name, digest in expected.items():
    data = (root / name).read_bytes()
    if not name.startswith('assets/'):
        data = data.replace(b'\r\n', b'\n')
    actual = hashlib.sha256(data).hexdigest()
    if actual != digest:
        raise SystemExit(f'Frozen artifact mismatch: {name}')
print(f'Verified {len(expected)} frozen inference/model artifacts; no files modified.')
