"""Replay the predeclared alert policies on frozen, disjoint recording partitions.

Usage: python evaluate_alerts.py --artifacts <WildlifeAI_V3> --annotations <official_csv> --out <new_folder>
Install numpy, pandas, scipy, scikit-learn, joblib and threadpoolctl.
"""
import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import Ridge
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from threadpoolctl import threadpool_limits


def digest(x):
    return hashlib.sha256(x).hexdigest()


def ratio(a, b):
    a, b = np.broadcast_arrays(a, b)
    return np.divide(a, b, out=np.full(a.shape, np.nan), where=b != 0)


def ranks(raw, reference):
    return np.stack([np.searchsorted(np.sort(r), s, side='right') / len(r)
                     for r, s in zip(reference.T, raw.T)], axis=1)


def raw_scores(model, views, native, groups, starts):
    v = (views.reshape(-1, 1536) - model['mean']) / model['std']
    frame = model['model'].predict(v).reshape(len(views), 2, -1)
    pool = np.max if model['pool'] == 'max' else np.mean
    x, n = pool(frame, axis=1), pool(native, axis=1)
    k, w = model['native_covered'], model['native_weight']
    x[:, k] = (1 - w) * x[:, k] + w * n[:, k]
    smooth = x.copy()
    if model['smoothing']:
        for g in np.unique(groups):
            ix = np.flatnonzero(groups == g)
            ix = ix[np.argsort(starts[ix])]
            adjacent = np.diff(starts[ix]) == 5
            left, right = ix[:-1][adjacent], ix[1:][adjacent]
            smooth[left] += .15 * (x[right] - x[left])
            smooth[right] += .15 * (x[left] - x[right])
    return smooth


def thresholds(scores, target, groups, legacy):
    t = np.full(target.shape[1], np.inf)
    for j, (s, y) in enumerate(zip(scores.T, target.T)):
        pos = len(set(groups[y]))
        if pos < (2 if legacy else 3):
            continue
        if not legacy and len(set(groups)) - pos < 3:
            continue
        candidates = (.95, .975, .99, 1.) if legacy else np.unique(s[s >= .5])
        best = None
        for cutoff in candidates:
            hit = s >= cutoff
            count = hit.sum()
            if count < (2 if legacy else 5):
                continue
            tp = (hit & y).sum()
            precision = tp / count
            if precision < (.5 if legacy else .8):
                continue
            if legacy:
                t[j] = cutoff
                break
            if len(set(groups[hit & y])) < 2:
                continue
            key = (tp, precision, cutoff)
            if best is None or key > best:
                best = key
                t[j] = cutoff
    return t


def measures(counts):
    tp, fp, fn = counts[..., 0], counts[..., 1], counts[..., 2]
    return dict(tp=tp, false_alerts=fp, missed=fn, precision=ratio(tp, tp+fp),
                recall=ratio(tp,tp+fn), f1=ratio(2*tp,2*tp+fp+fn))


def jsonval(x):
    if isinstance(x, dict):
        return {k: jsonval(v) for k,v in x.items()}
    if isinstance(x, (float, np.floating)):
        return float(x) if np.isfinite(x) else None
    return int(x) if isinstance(x, np.integer) else x


def interval(values):
    finite = values[np.isfinite(values)]
    return [float(x) for x in np.percentile(finite, [2.5, 97.5])] if len(finite) else [None, None]


def assess(scores, target, groups, cutoffs, ids, label, boot, taxonomy):
    hit = scores >= cutoffs
    grouped = []
    for g in np.unique(groups):
        a, b = hit[groups == g], target[groups == g]
        grouped.append(np.stack([(a & b).sum(0), (a & ~b).sum(0), (~a & b).sum(0)], axis=1))
    counts = np.stack(grouped)
    point = measures(counts.sum(0))
    aggregate = {k: v.item() for k,v in measures(counts.sum((0,1))).items()}
    bcounts = (boot @ counts.reshape(len(counts), -1)).reshape(len(boot), len(ids), 3)
    bmetrics = measures(bcounts)
    micro = measures(bcounts.sum(1))
    for key in ['precision','recall','f1','false_alerts']:
        aggregate[key + '_ci95'] = interval(micro[key])
    aggregate.update(eligible_classes=int(np.isfinite(cutoffs).sum()), classes_triggered=int(hit.any(0).sum()),
                     classes_with_test_positives=int(target.any(0).sum()), windows_without_alerts=int((~hit.any(1)).sum()),
                     abstention_rate=float((~hit.any(1)).mean()), annotated_windows=len(hit),
                     false_alerts_per_annotated_hour=float(aggregate['false_alerts'] *720 / len(hit)))
    records = []
    for j, code in enumerate(ids):
        row = dict(policy=label, species=code, common_name=taxonomy.loc[code,'common_name'],
                   enabled=bool(np.isfinite(cutoffs[j])),rank_threshold=cutoffs[j] if np.isfinite(cutoffs[j]) else None,
                   test_positive_recordings=len(set(groups[target[:,j]])),test_pos_windows=int(target[:,j].sum()))
        for k, values in point.items():
            row[k] = values[j]
            if k in ('precision','recall','f1','false_alerts'):
                row[k+'_lo95'], row[k+'_hi95'] = interval(bmetrics[k][:,j])
        records.append(row)
    return aggregate, records


def run(root, ann, out):
    out.mkdir(parents=True, exist_ok=True)
    p = root/'phase3/WildlifeAI_V3_Phase3_release'
    z = np.load(root/'phase2/artifacts/soundscape_temporal_features.npz')
    o = np.load(p/'soundscape_phase3_oof.npz')
    m = joblib.load(p/'soundscape_phase3_sed.joblib')
    ids, groups, starts = z['classes'], z['groups'], z['start']
    v, native, y = z['views'], expit(z['native_logits']), z['target'].astype(bool)
    assert np.isfinite(v).all() and np.isfinite(native).all()
    for field, array in [('classes',ids),('groups',groups),('starts',starts),('target',y)]:
        assert np.array_equal(o[field],array)
    tax = pd.read_csv(root/'final/results/model/taxonomy.csv',dtype=str).set_index('primary_label')
    assert np.array_equal(m['classes'],ids) and set(tax.index)==set(ids) and tax.index.is_unique
    annot = pd.read_csv(ann,dtype=str)
    unique = annot.drop_duplicates().copy()
    unique['s'] = pd.to_timedelta(unique.start).dt.total_seconds()
    assert ((pd.to_timedelta(unique.end).dt.total_seconds()-unique.s)==5).all()
    official = unique.set_index(['filename','s']).primary_label
    assert official.index.is_unique and set(official.index)==set(zip(groups,starts))
    for g,s,row in zip(groups,starts,y):
        assert set(str(official.loc[g,s]).split(';'))==set(ids[row])
    eligible = y.any(0) & (~y).any(0)
    historical_auc = roc_auc_score(y[:,eligible],o['calibrated'][:,eligible],average='macro')
    fit0, cal0 = next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=6508).split(y,groups=groups))
    prod_raw = raw_scores(m,v,native,groups,starts)
    assert np.allclose(prod_raw[cal0], m['cdf_reference'],atol=2e-6)
    # Calibration references were created with a different BLAS build. Use the
    # exact archived reference on its own rows when reproducing the historical rule.
    prod_t = thresholds(ranks(m['cdf_reference'],m['cdf_reference']),y[cal0],groups[cal0],True)
    stored = np.load(root/'final/results/model/thresholds.npy')
    # Archived deployment used per-recording inference; small BLAS variation on a tied CDF
    # boundary may change legacy activation. Report agreement instead of modifying it.
    order = sorted(set(groups),key=lambda g:digest(('wildlife-threshold-replay-v1/'+g).encode()))
    assert len(order)==66
    sets = dict(fit=order[:28],calibration=order[28:36],development=order[36:52],evaluation=order[52:])
    rows = {k:np.flatnonzero(np.isin(groups,g)) for k,g in sets.items()}
    fingerprints = {k:{digest(view.tobytes()) for view in v[ix].reshape(-1,1536)} for k,ix in rows.items()}
    assert all(fingerprints[a].isdisjoint(fingerprints[b]) for a in sets for b in sets if a<b)
    x = v[rows['fit']].reshape(-1,1536)
    mean, std = x.mean(0), np.maximum(x.std(0),1e-5)
    head = Ridge(alpha=1000).fit((x-mean)/std,np.repeat(y[rows['fit']].astype(np.uint8),2,axis=0))
    raw = raw_scores(dict(m,model=head,mean=mean,std=std),v,native,groups,starts)
    s = ranks(raw,raw[rows['calibration']])
    dev,test = rows['development'],rows['evaluation']
    policies = {label:thresholds(s[dev],y[dev],groups[dev],legacy) for label,legacy in [('legacy_replay',True),('precision_replay',False)]}
    frozen = pd.DataFrame({'species':ids,**{k:np.where(np.isfinite(t),t,np.nan) for k,t in policies.items()}})
    frozen.to_csv(out/'frozen_replay_thresholds.csv',index=False)
    np.random.seed(20261127)
    ntest = len(sets['evaluation'])
    boot = np.random.multinomial(ntest,np.full(ntest,1/ntest),size=2000)
    reports, class_rows = {}, []
    for label,t in policies.items():
        reports[label], per = assess(s[test],y[test],groups[test],t,ids,label,boot,tax)
        class_rows.extend(per)
    pd.DataFrame(class_rows).to_csv(out/'per_class.csv',index=False)
    split_rows = [{'recording_sha256':digest(g.encode()),'split':k,'windows':int((groups==g).sum())}
                  for k,gs in sets.items() for g in gs]
    pd.DataFrame(split_rows).to_csv(out/'split_manifest.csv',index=False)
    summary = dict(protocol='wildlife-threshold-replay-v1',split_recordings={k:len(g) for k,g in sets.items()},
        split_windows={k:len(i) for k,i in rows.items()},official_annotation_rows=len(annot),unique_window_keys=len(unique),
        classes_scored=len(ids),auc_evaluable_classes=int(eligible.sum()),archived_oof_pooled_macro_auc=historical_auc,
        production_fit_recordings=len(set(groups[fit0])),production_calibration_selection_recordings=len(set(groups[cal0])),
        historically_untouched_labeled_recordings=0,production_enabled_before=int(np.isfinite(stored).sum()),
        production_enabled_after=int(np.isfinite(stored).sum()),production_reference_replay_exact_threshold_agreement=int((prod_t==stored).sum()),
        threshold_file_sha256=digest((root/'final/results/model/thresholds.npy').read_bytes()),
        frozen_replay_threshold_sha256=digest((out/'frozen_replay_thresholds.csv').read_bytes()), policy_replay=reports,
        permutation='prespecified SHA256 order', intervals='percentiles from resampling whole test recordings; undefined denominators omitted',
        decision='Preserve production thresholds. The disjoint replay has a different fit and reference. No new independently labeled recordings available.',
        limits='Historical model choices used these 66 recordings. Replay estimates conditional performance on annotated five-second windows; labels may miss quiet calls. Published model pretraining overlap and near-duplicate audio cannot be certified.')
    (out/'evaluation.json').write_text(json.dumps(jsonval(summary),indent=2),encoding='utf-8')
    print(json.dumps(jsonval(summary),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('artifacts','annotations','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    a=parser.parse_args()
    with threadpool_limits(limits=2):
        run(a.artifacts,a.annotations,a.out)
