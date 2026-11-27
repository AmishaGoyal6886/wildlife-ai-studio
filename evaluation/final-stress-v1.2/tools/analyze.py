"""Summarize the frozen HTTPS stress run; no threshold/model selection."""
from pathlib import Path
import json,csv,statistics,hashlib,html,zipfile
R=Path('outputs/WildlifeAI_V3/product/evaluation/final-stress-v1.2');P=R.parents[1]
protocol=json.loads((R/'protocol.json').read_text(encoding='utf-8'));browser=json.loads((R/'browser-results.json').read_text(encoding='utf-8'));byid={x['id']:x for x in browser['cases']}
methods=['specialized','native','unified'];rows=[];failure_rows=[];evaluated=[]
def names(items):return [x['scientific'] for x in items]
def primary(x):return x['scientific'] if x else None
def ratio(a,b):return a/b if b else None
for c in protocol['cases']:
 b=byid.get(c['id'],{});path=R/'predictions'/f"{c['id']}.json";pred=json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
 record=dict(case=c,browser=b,result=pred)
 if pred:
  u=pred['unified'];record['predictions']={'specialized':primary(pred['primary']),'native':primary(pred['exploration']['candidates'][0]) if pred['exploration']['candidates'] else None,'unified':primary(u['primary'])}
  record['top3']={'specialized':names(pred['recording_alternatives'][:3]),'native':names(pred['exploration']['candidates'][:3]),'unified':names(u['candidates'][:3])}
  record['supported_alerts']=names(u['historically_supported_alerts']);record['review_alerts']=[s['scientific'] for s in u['historically_supported_alerts'] if s['review_required']]
  record['target_status']={}
  truth=c['truth']
  for method in methods:
   prediction=record['predictions'][method]
   if truth is None:status='Unscored: no exact species truth'
   elif len(truth)==0:status='Species suggested on negative-designated input' if prediction else 'Correct rejection / no species asserted'
   elif len(truth)==1:status='Target matched' if prediction in truth else ('Missed target ID: abstained' if prediction is None else 'Target mismatch: '+prediction)
   else:status='Multi-label: primary accuracy not defined'
   record['target_status'][method]=status
   if truth is not None and len(truth)<=1 and ((truth and prediction not in truth) or (not truth and prediction)):
    failure_rows.append(dict(id=c['id'],exposure=c['exposure'],method=method,type='abstained_target' if truth and not prediction else 'target_mismatch' if truth else 'negative_species_suggestion',expected=truth,prediction=prediction,top3=record['top3'][method],target_in_top3=bool(set(truth)&set(record['top3'][method])),source=c['source']))
  if truth:
   record['target_retrieval_at3']={m:{'matched':sorted(set(truth)&set(record['top3'][m])),'not_retrieved':sorted(set(truth)-set(record['top3'][m]))} for m in methods}
   record['alerts_not_matching_targets']=sorted(set(record['supported_alerts'])-set(truth));record['targets_without_supported_alert']=sorted(set(truth)-set(record['supported_alerts']))
  elif truth==[]:record['alerts_on_negative']=record['supported_alerts']
  if c['category']=='annotated_overlap':
   tp=len(set(truth)&set(record['supported_alerts']));fp=len(set(record['supported_alerts'])-set(truth));fn=len(set(truth)-set(record['supported_alerts']))
   record['supported_alert_metrics']=dict(tp=tp,fp=fp,fn=fn,precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn))
 evaluated.append(record)
 row={k:c.get(k) for k in ['id','filename','exposure','category','source','license','label_scope']};row.update(status=b.get('status'),software_failure=b.get('software_failure'),analysis_seconds=b.get('analysis_seconds'),truth=json.dumps(c['truth'],ensure_ascii=False))
 if pred:
  for m in methods:row[m+'_primary']=record['predictions'][m];row[m+'_top3']=json.dumps(record['top3'][m],ensure_ascii=False);row[m+'_assessment']=record['target_status'][m]
  row['historical_alerts']=json.dumps(record['supported_alerts'],ensure_ascii=False);row['review_alerts']=json.dumps(record['review_alerts'],ensure_ascii=False);row['unified_window_decision_coverage']=pred['unified']['decision_coverage'];row['targets_without_supported_alert']=json.dumps(record.get('targets_without_supported_alert',[]),ensure_ascii=False)
 rows.append(row)

def group_metrics(records):
 out={}
 scored=[x for x in records if x['result'] and x['case']['truth'] is not None and len(x['case']['truth'])<=1]
 for m in methods:
  z=dict(files=len(scored),positive=0,negative=0,tp=0,fp=0,fn=0,correct_rejections=0,abstentions=0,top3_hits=0,negative_species_suggestions=0)
  for x in scored:
   truth=x['case']['truth'];p=x['predictions'][m];pos=bool(truth);hit=bool(p and p in truth)
   z['positive']+=pos;z['negative']+=not pos;z['tp']+=hit;z['fp']+=bool(p and not hit);z['fn']+=bool(pos and not hit);z['correct_rejections']+=bool(not pos and not p);z['abstentions']+=not p
   z['top3_hits']+=bool(pos and set(truth)&set(x['top3'][m]));z['negative_species_suggestions']+=bool(not pos and p)
  z.update(target_accuracy=ratio(z['tp'],z['positive']),top3_target_accuracy=ratio(z['top3_hits'],z['positive']),open_set_accuracy=ratio(z['tp']+z['correct_rejections'],z['files']),precision=ratio(z['tp'],z['tp']+z['fp']),recall=ratio(z['tp'],z['tp']+z['fn']),f1=ratio(2*z['tp'],2*z['tp']+z['fp']+z['fn']),abstention=ratio(z['abstentions'],z['files']),coverage=ratio(z['files']-z['abstentions'],z['files']))
  out[m]=z
 return out
metrics={g:group_metrics([x for x in evaluated if x['case']['exposure']==g]) for g in ['known','new_external','derived_new','synthetic']}
for group,inside in [('new_focal_supported',True),('new_outside_focal',False)]:metrics[group]=group_metrics([x for x in evaluated if x['case']['exposure']=='new_external' and x['case']['truth'] and len(x['case']['truth'])==1 and next(iter(x['case']['focal_membership'].values()))==inside])
lat=[x['browser']['analysis_seconds'] for x in evaluated if x['result'] and 'analysis_seconds' in x['browser']]
negative=[x for x in evaluated if x['result'] and x['case']['truth']==[]]
false_alerts=[dict(id=x['case']['id'],exposure=x['case']['exposure'],category=x['case']['category'],species=x['supported_alerts'],review=x['review_alerts']) for x in negative if x['supported_alerts']]
summary=dict(files=len(browser['cases']),valid_recordings=sum(x['result'] is not None for x in evaluated),groups={g:sum(x['case']['exposure']==g for x in evaluated) for g in ['known','new_external','derived_new','synthetic','invalid']},software_failures=[x['case']['id'] for x in evaluated if x['browser'].get('software_failure') or x['browser'].get('page_errors')],metrics=metrics,historical_alerts_on_negative_designated_files=false_alerts,latency=dict(label='Observed HTTPS click-to-full-JSON latency; includes upload, queueing, decode, inference, serialization and network; not isolated model execution',median_s=statistics.median(lat) if lat else None,p95_s=sorted(lat)[max(0,int(.95*len(lat)+.999)-1)] if lat else None,min_s=min(lat) if lat else None,max_s=max(lat) if lat else None),policy_unchanged=hashlib.sha256((P/'backend/unified_policy.json').read_bytes()).hexdigest()==protocol['policy_sha256'])
(R/'metrics.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');(R/'all-decisions.json').write_text(json.dumps([{k:v for k,v in x.items() if k!='result'} for x in evaluated],indent=2,ensure_ascii=False),encoding='utf-8');(R/'failures.json').write_text(json.dumps(failure_rows,indent=2,ensure_ascii=False),encoding='utf-8')
fields=list(dict.fromkeys(k for row in rows for k in row))
with (R/'comparison.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
# Every source-label mismatch / abstention is enumerated, separately from unverified alerts.
text=['# Complete target mismatch and abstention log','', 'A mismatch means the primary did not match the source focal label. Background species may be present. Native top candidates are treated as IDs only for comparison; they were displayed as exploratory. An abstention is a missed target identification, not proof that the species was absent.','', '| ID | Exposure | Method | Finding | Expected | Returned | Target in top 3 | Evidence |','|---|---|---|---|---|---|---|---|']
for f in failure_rows:text.append(f"| {f['id']} | {f['exposure']} | {f['method']} | {f['type']} | {', '.join(f['expected']) or 'No wildlife label'} | {f['prediction'] or 'Abstained'} | {f['target_in_top3']} | [JSON](predictions/{f['id']}.json) · [Screenshot](screenshots/{f['id']}.png) |")
text+=['','## Missed historical alerts and unsupported alerts','', 'These are distinct from exploratory rank retrieval. For singly labeled recordings the background labels are incomplete; an additional alert is unverified, not automatically a biological false positive. Absence of a historical alert for species without an enabled threshold is a coverage limitation.','']
for x in evaluated:
 if not x['result']:continue
 c=x['case'];truth=c['truth']
 if truth:text.append(f"- **{c['id']}** {c['exposure']}: target species without a historical alert: {', '.join(x.get('targets_without_supported_alert',[])) or 'none'}. Additional/unverified alerts: {', '.join(x.get('alerts_not_matching_targets',[])) or 'none'}. Missing from unified top 3: {', '.join(x['target_retrieval_at3']['unified']['not_retrieved']) or 'none'}.")
 elif truth==[] and x['supported_alerts']:text.append(f"- **{c['id']}** {c['category']}: historical alerts on negative-designated input: {', '.join(x['supported_alerts'])}.")
text+=['','## Unscored scenes','', 'Exact accuracy/recall is unavailable for these inputs; all model outputs are retained rather than counted as successes.','']
for x in evaluated:
 if x['case']['truth'] is None and x['result']:text.append(f"- **{x['case']['id']}** {x['case']['filename']}: unified primary {x['predictions']['unified'] or 'abstained'}; historical alerts {', '.join(x['supported_alerts']) or 'none'}. [All predictions](predictions/{x['case']['id']}.json).")
(R/'FAILURES.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
# Compact full case table; raw predictions and source URLs remain one click away.
lines=['# All browser test cases','', '| ID | Exposure / type | Target | Specialized | Native top | Unified | Historical alerts | Seconds | Evidence |','|---|---|---|---|---|---|---|---:|---|']
for x in evaluated:
 c=x['case'];b=x['browser'];truth=c['truth'];target=', '.join(truth) if truth else 'Negative-designated' if truth==[] else 'Unannotated scene' if c['exposure']!='invalid' else 'Reject invalid input'
 pred=x.get('predictions',{});alert=', '.join(x.get('supported_alerts',[])) or 'None';timing=f"{b['analysis_seconds']:.2f}" if 'analysis_seconds' in b else '—'
 lines.append(f"| {c['id']} | {c['exposure']} / {c['category']} | {target} | {pred.get('specialized') or '—'} | {pred.get('native') or '—'} | {pred.get('unified') or ('Abstained' if x['result'] else str(b.get('status')))} | {alert} | {timing} | [Screen](screenshots/{c['id']}.png) · "+(f"[JSON](predictions/{c['id']}.json)" if x['result'] else '[Validation](browser-results.json)')+' |')
(R/'ALL_CASES.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Local gallery uses only saved screenshots and outputs; it never contacts the inference service.
body=[]
for x in evaluated:
 c=x['case'];u=x.get('predictions',{}).get('unified');status=x.get('target_status',{}).get('unified','Input-validation case');body.append(f'<article data-group="{c["exposure"]}"><h2>{c["id"]} · {html.escape(c["category"])}</h2><p>{html.escape(c["exposure"])} · {html.escape(u or "No primary identification")}</p><p>{html.escape(status)}</p><a href="screenshots/{c["id"]}.png"><img loading="lazy" src="screenshots/{c["id"]}.png" alt="Actual browser result {c["id"]}"></a><p><a href="predictions/{c["id"]}.json">Prediction JSON</a></p></article>')
gallery='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Wildlife AI — saved HTTPS stress test</title><style>body{font:16px system-ui;background:#f4f5ed;color:#183d2d;margin:30px}h1{font-family:Georgia}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:20px}article{background:#fffef9;padding:20px;border:1px solid #cbd8c2;border-radius:14px}img{width:100%;max-height:480px;object-fit:contain;object-position:top}a{color:#176247}select{font:inherit;padding:10px;margin-bottom:24px}</style><h1>Saved HTTPS stress test</h1><p>All cases, including incorrect suggestions and abstentions. Screenshots are captured from the real v1.2.0 dashboard; they are not mockups.</p><p><a href="REPORT.md">Assessment</a> · <a href="ALL_CASES.md">Complete table</a> · <a href="FAILURES.md">Every scored failure</a> · <a href="comparison.csv">CSV</a></p><label>Filter <select id="filter"><option value="">All groups</option><option>known</option><option>new_external</option><option>derived_new</option><option>synthetic</option><option>invalid</option></select></label><main>'''+''.join(body)+'''</main><script>document.querySelector('select').onchange=e=>document.querySelectorAll('article').forEach(x=>x.hidden=!!e.target.value&&x.dataset.group!==e.target.value)</script></html>'''

for x in evaluated:
 if not x['result']:
  i=x['case']['id'];gallery=gallery.replace(f'href="predictions/{i}.json">Prediction JSON', 'href="browser-results.json">Input validation evidence')
(R/'gallery.html').write_text(gallery,encoding='utf-8')
print(json.dumps({'tested':summary['files'],'valid':summary['valid_recordings'],'software_failures':summary['software_failures'],'new_metrics':metrics['new_external'],'historical_negative_alerts':false_alerts,'latency':summary['latency']},indent=2))
