"""Prepare verified private model assets before a Docker build. Requires a signed-in Kaggle CLI."""
import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'

def verify(path, expected):
    with path.open('rb') as stream:
        got = hashlib.file_digest(stream, 'sha256').hexdigest()
    if got != expected:
        raise ValueError(f'Integrity mismatch for {path.name}')

def prepare(onnx=None, check_only=False):
    manifest = json.loads((ROOT / 'model-manifest.json').read_text())
    ASSETS.mkdir(exist_ok=True)
    heads = manifest['heads']
    archive = ASSETS / 'model.zip'
    if not archive.exists() and not check_only:
        subprocess.run(['kaggle','kernels','output',heads['source'],'--file-pattern',
                        '^WildlifeAI_models[.]zip$','-p',str(ASSETS)],check=True)
        downloaded = ASSETS / heads['file']
        # Kaggle zip metadata can differ from the locally packed archive. Verify each member.
        downloaded.replace(archive)
    with zipfile.ZipFile(archive) as bundle:
        names = {i.filename for i in bundle.infolist() if not i.is_dir()}
        # The private source bundle may include extra files. Only extract verified manifest members.
        for name, expected in heads['members'].items():
            if name not in names: raise ValueError(f'Missing {name}')
            data=bundle.read(name)
            if hashlib.sha256(data).hexdigest()!=expected: raise ValueError(f'Head mismatch: {name}')
            dest=ASSETS/'model'/name
            if check_only:
                verify(dest, expected)
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(data)
    backbone=manifest['backbone']
    dest=ASSETS/backbone['file']
    if onnx and Path(onnx).resolve()!=dest.resolve():
        verify(Path(onnx),backbone['sha256'])
        shutil.copyfile(onnx,dest)
    if not dest.exists() and not check_only:
        subprocess.run(['kaggle','datasets','download',backbone['dataset'],'-f',dest.name,'-p',str(ASSETS)],check=True)
    verify(dest,backbone['sha256'])
    print('Verified Perch, both heads, thresholds, class order and taxonomy.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--onnx',help='Reuse a previously downloaded Perch ONNX file')
    p.add_argument('--check-only',action='store_true',help='Use local files only')
    prepare(**vars(p.parse_args()))
