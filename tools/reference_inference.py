"""Wildlife AI file inference. Scores are model outputs, soundscape ranks are percentiles."""
import argparse,json,sys
from pathlib import Path
import numpy as np,pandas as pd,joblib,librosa
from scipy.special import expit

def sed_scores(model,views,native,starts):
    n=len(views)
    frame=model['model'].predict((views.reshape(-1,1536)-model['mean'])/model['std']).reshape(n,2,-1)
    pool=np.max if model['pool']=='max' else np.mean
    def fuse(a,b):
        out=a.copy()
        ok=model['native_covered']
        out[...,ok]=(1-model['native_weight'])*a[...,ok]+model['native_weight']*b[...,ok]
        return out
    raw=fuse(pool(frame,axis=1),pool(native,axis=1))
    seg=fuse(frame,native)
    smooth=raw.copy()
    if model['smoothing']:
        left=np.where(np.isclose(np.diff(starts),5))[0]
        right=left+1
        smooth[left]+=.15*(raw[right]-raw[left])
        smooth[right]+=.15*(raw[left]-raw[right])
    ranks=np.stack([np.searchsorted(np.sort(r),s,side='right')/len(r) for r,s in zip(model['cdf_reference'].T,smooth.T)],axis=1)
    return ranks,seg

def recognize(audio,bundle,onnx,out):
    import matplotlib.pyplot as plt
    root=Path(bundle); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(root/'independent_five_second_champion'))
    from inference_audio import IndependentFocal
    f=IndependentFocal(root/'independent_five_second_champion',onnx)
    m=joblib.load(root/'soundscape_phase3_sed.joblib')
    names=pd.read_csv(root/'taxonomy.csv',dtype=str).fillna('').set_index('primary_label')
    def species(k):
        return dict(id=str(k),common=names.at[k,'common_name'],scientific=names.at[k,'scientific_name']) if k in names.index else dict(id=str(k))
    wave,_=librosa.load(audio,sr=32000,mono=True)
    if not len(wave) or not np.isfinite(wave).all(): raise ValueError('Empty or invalid audio')
    duration=len(wave)/32000
    starts=np.arange(0,len(wave),160000)/32000
    probs=[]; views=[]; mapped=[]; valid=[]
    def perch(x):
        x=np.pad(x,(0,160000-len(x)))
        x=x*(.25/max(abs(x).max(),1e-12))
        return f.engine.run(['embedding','label'],{f.engine.get_inputs()[0].name:x[None].astype('float32')})
    for start in starts:
        i=round(start*32000); w=wave[i:i+160000]; valid.append(abs(w).max()>1e-5)
        e,l=perch(np.floor(np.clip(w,-1,32767/32768)*32768)/32768)
        probs.append(f.classify_features(e,l)); ev=[]; nv=[]
        for half in np.array_split(np.pad(w,(0,160000-len(w))),2):
            e,l=perch(half); ev.append(e.ravel()); v=np.zeros(len(m['classes'])); ok=m['native_covered']; v[ok]=expit(l.ravel()[m['native_index'][ok]]); nv.append(v)
        views.append(ev); mapped.append(nv)
    ranks,segments=sed_scores(m,np.array(views),np.array(mapped),starts)
    ids=m['classes']; thresholds=np.load(root/'thresholds.npy')
    active=(ranks>=thresholds)&np.array(valid)[:,None]
    def top(p):
        return [dict(**species(f.classes[j]),score=float(p[j])) for j in np.argsort(-p)[:5]]
    record=top(np.mean(probs,axis=0))
    timeline=[dict(start=float(t),end=min(t+5,duration),focal=top(probs[i]),detections=[dict(**species(ids[j]),percentile=float(ranks[i,j])) for j in np.where(active[i])[0]]) for i,t in enumerate(starts)]
    primary=record[0] if any(valid) and record[0]['score']>=.5 else None
    result=dict(duration=duration,primary=primary,recording_alternatives=record,species_present=[species(ids[j]) for j in np.where(active.any(0))[0]],windows=timeline)
    (out/'recognition.json').write_text(json.dumps(result,indent=2))
    np.savez_compressed(out/'scores.npz',starts=starts,ends=np.minimum(starts+5,duration),segment_starts=starts[:,None]+[0,2.5],segment_valid=starts[:,None]+[0,2.5]<duration,focal=probs,focal_classes=f.classes,soundscape=ranks,soundscape_classes=ids,segment_raw=segments)
    fig,ax=plt.subplots(figsize=(9,3)); ax.specgram(np.pad(wave,(0,max(0,512-len(wave)))),NFFT=512,Fs=32000,noverlap=256); ax.set(xlabel='Time (s)',ylabel='Frequency (Hz)',xlim=(0,duration)); fig.tight_layout(); fig.savefig(out/'spectrogram.png'); plt.close(fig)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('audio','bundle','onnx','out'):p.add_argument(key)
    recognize(**vars(p.parse_args()))
