"""Compare frozen decision policies on cached outputs, without repeating inference.

python tools/evaluate_unified.py CACHE.json OUTPUT.json --bundle assets/model
Source-recording labels do not establish per-window activity or exhaustive soundscape truth.
"""
import argparse
import csv
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.unified import UnifiedDecision


def evaluate(cache, bundle):
    names={r["primary_label"]:r["scientific_name"] for r in csv.DictReader((bundle/"taxonomy.csv").open(encoding="utf-8-sig"))}
    focal=[names[str(k)] for k in np.load(bundle/"independent_five_second_champion/focal_classes.npy")]
    fusion=UnifiedDecision(focal,[])
    methods=["specialized_only","native_only","unified"]
    counts={k:dict(records=0,positive_records=0,negative_records=0,tp=0,fp=0,fn=0,correct_rejections=0,abstentions=0,false_identifications_on_negative_records=0) for k in methods}
    cases=[]
    for key,v in cache.items():
        c=v["case"];r=v["result"];u=fusion.apply(r["windows"])
        native=r["exploration"]["candidates"]
        predictions={"specialized_only":r["primary"]["scientific"] if r["primary"] else None,
                     "native_only":native[0]["scientific"] if native else None,
                     "unified":u["primary"]["scientific"] if u["primary"] else None}
        truth=c.get("truth")
        row=dict(id=key,truth=truth,predictions=predictions,unified=u,
                 specialized_alerts=[s["scientific"] for s in r["species_present"]],
                 native_top5=[s["scientific"] for s in native[:5]])
        if truth is not None and len(truth)<=1 and c.get("category")!="synthetic_overlap":
            for k,pred in predictions.items():
                z=counts[k];positive=bool(truth);hit=bool(pred and pred in truth)
                z["records"]+=1;z["positive_records"]+=positive;z["negative_records"]+=not positive
                z["tp"]+=hit;z["fp"]+=bool(pred and not hit);z["fn"]+=bool(positive and not hit)
                z["correct_rejections"]+=bool(not positive and pred is None);z["abstentions"]+=pred is None
                z["false_identifications_on_negative_records"]+=bool(not positive and pred)
        if c.get("category")=="synthetic_overlap":
            # Retrieval diagnostics only: source labels are not exhaustive field annotation.
            pools={"specialized_top5":[s["scientific"] for s in r["recording_alternatives"]],
                   "native_top5":row["native_top5"],"unified_top5":[s["scientific"] for s in u["candidates"][:5]]}
            row["target_retrieval_at5"]={k:dict(matched=len(set(v)&set(truth)),targets=len(truth)) for k,v in pools.items()}
        cases.append(row)
    def div(a,b):return a/b if b else None
    for z in counts.values():
        tp,fp,fn=z["tp"],z["fp"],z["fn"]
        z.update(precision=div(tp,tp+fp),recall=div(tp,tp+fn),f1=div(2*tp,2*tp+fp+fn),
                 species_accuracy=div(tp,z["positive_records"]),open_set_record_accuracy=div(tp+z["correct_rejections"],z["records"]),
                 decision_coverage=div(z["records"]-z["abstentions"],z["records"]),abstention_coverage=div(z["abstentions"],z["records"]))
    negative=[v for v in cache.values() if v["case"].get("truth")==[]]
    false_alert_windows=sum(bool(w["detections"]) for v in negative for w in v["result"]["windows"])
    return dict(metrics=counts,cases=cases,historical_alert_windows_on_negative_designated_audio=false_alert_windows,
                policy=fusion.policy,
                interpretation="Record-level primary identification, not window accuracy or ROC-AUC. Native top candidate is treated as an ID solely for this comparison; its UI originally labeled it exploratory. Negative truth uses corpus event labels, not exhaustive annotation. Public-source pretraining overlap is unknown. Synthetic mixtures are dependent stress tests, not independent records.")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("cache",type=Path);p.add_argument("output",type=Path);p.add_argument("--bundle",type=Path,default=Path("assets/model"));a=p.parse_args()
    result=evaluate(json.loads(a.cache.read_text()),a.bundle);a.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(dict(metrics=result["metrics"],historical_alert_windows_on_negative_designated_audio=result["historical_alert_windows_on_negative_designated_audio"]),indent=2))
