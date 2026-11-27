"""Replay a frozen local audio manifest; never select thresholds on the final split.

Audio is not redistributed. Manifest records source, license, split and SHA-256.
Run: python tools/evaluate_exploration.py MANIFEST AUDIO_DIR OUTPUT --split final
"""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen


def analyze(path, origin):
    boundary = "WildlifeExplorationEvaluationBoundary"
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode()+path.read_bytes()+f"\r\n--{boundary}--\r\n".encode()
    req = Request(origin+"/api/analyze",data=body,headers={"Content-Type":"multipart/form-data; boundary="+boundary})
    start=time.perf_counter()
    with urlopen(req,timeout=120) as response: result=json.load(response)
    result["wall_seconds"]=time.perf_counter()-start
    result.pop("waveform",None); result.pop("spectrogram",None)
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("manifest",type=Path);parser.add_argument("audio",type=Path);parser.add_argument("output",type=Path)
    parser.add_argument("--split",choices=["development","final","regression"],required=True)
    parser.add_argument("--origin",default="http://127.0.0.1:7862")
    args=parser.parse_args(); manifest=json.loads(args.manifest.read_text())
    results={}
    for case in manifest["cases"]:
        if case["split"] != args.split or case.get("download_error"): continue
        path=args.audio/case["filename"]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=case["sha256"]: raise RuntimeError("Fixture checksum mismatch")
        result=analyze(path,args.origin);results[case["id"]]=dict(case=case,result=result)
        args.output.write_text(json.dumps(results,indent=2),encoding="utf-8")
    print(json.dumps({"split":args.split,"recordings":len(results),"output":str(args.output)}))


if __name__ == "__main__": main()
