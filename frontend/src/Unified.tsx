import React from "react";
import { Result, UnifiedCandidate, UnifiedWindow, clock, name } from "./types";
import { ScientificName, SpeciesName } from "./SpeciesName";

const labels:Record<string,string>={historical_alert:"Research alert",agreement:"Models agree",tentative:"Tentative match",exploratory:"Possible match"};

function Candidate({s,onSelect}:{s:UnifiedCandidate;onSelect:(i:number)=>void}) {
  const intervals=s.reliability==="historical_alert" ? s.alert_intervals??s.intervals : s.intervals;
  const times=intervals.map(x=>`${clock(x.start)}–${clock(x.end)}`);
  return <li className="unified-candidate"><div><SpeciesName species={s}/>
    <small className={"reliability "+s.reliability}>{labels[s.reliability]}{s.review_required ? " · review needed" : ""}</small>
    {times.length>2 ? <details className="interval-details"><summary>{times[0]} · +{times.length-1} intervals</summary><small>{times.join(" · ")}</small></details> : <small className="candidate-time">{times.join(" · ")}</small>}
  </div><button className="candidate-play" aria-label={`Play evidence for ${name(s)}`} title={`Listen to ${name(s)}`} onClick={()=>onSelect(s.first_window)}>▷</button></li>;
}

export function UnifiedOverview({result,onSelect}:{result:Result;onSelect:(i:number)=>void}) {
  const u=result.unified;if(!u)return null;
  const primary=u.primary,alerts=u.historically_supported_alerts;
  // Presentation only: alerts already shown at left need not repeat as alternatives.
  const alertNames=new Set(alerts.map(s=>s.scientific));
  const others=u.candidates.filter(s=>s.scientific!==primary?.scientific&&!alertNames.has(s.scientific));
  return <section className="card unified-overview">
    <div className="eyebrow">PRIMARY IDENTIFICATION</div>
    <div className="unified-primary"><div><h2 className="species">{primary ? name(primary) : "No reliable identification"}</h2>{primary&&<ScientificName species={primary}/>}
      <div className="primary-meta"><span className={"reliability "+(primary?.reliability??"uncertain")}>{primary ? labels[primary.reliability]+(primary.review_required?" · review needed":"") : "Uncertain · no species confirmed"}</span>{primary&&<small>Suggested in {primary.support_windows}/{primary.total_windows} windows</small>}</div>
    </div>{primary&&<button className="outline" onClick={()=>onSelect(primary.first_window)}>▷ Listen</button>}</div>
    <details className="decision-details"><summary>About this result</summary><p>{u.reason}</p><p>Window counts describe consistency, not confidence. Research alerts use existing class thresholds; they are not verified sightings. Possible matches may reflect overlap or confusion.</p></details>
    <div className="unified-grid"><div className="alerts-panel"><div className="panel-title"><h3>Multiple-species alerts</h3><span className="count-badge">{alerts.length}</span></div><p className="muted panel-note">Research signals · review by listening.</p>
      {alerts.length ? <ul className="unified-list">{alerts.map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ul> : <div className="quiet-state">No alerts.<small>Wildlife may still be present.</small></div>}
    </div><div className="alternatives-panel"><div className="panel-title"><h3>Other possible matches</h3><span className="count-badge">{Math.min(3,others.length)}</span></div><p className="muted panel-note">Ranked suggestions · not confirmed detections.</p>
      <ol className="unified-list top-alternatives">{others.slice(0,3).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ol>
      {!others.length&&<div className="quiet-state">No additional matches.</div>}
      {others.length>3&&<details className="more-alternatives"><summary>Show {others.length-3} more alternatives</summary><ol className="unified-list">{others.slice(3).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ol></details>}
    </div></div>
    {u.geography&&<details className="decision-details"><summary>Country context · {u.geography.country_name}</summary><p>Recorded occurrences were found for {u.geography.results.filter(x=>x.status==="recorded").length} of {u.geography.results.length} queried candidates. This does not increase confidence or exclude species.</p><p>{u.geography.disclosure}</p><ul>{u.geography.results.map(x=><li key={x.id}><SpeciesName species={u.candidates.find(s=>`native:${s.native_index}`===x.id)??{id:x.id}}/>{x.status.replaceAll("_"," ")} {x.source&&<a href={x.source} target="_blank" rel="noreferrer">GBIF source</a>}</li>)}</ul></details>}
  </section>;
}

export function UnifiedWindowDetail({window:w,onSelect}:{window:UnifiedWindow;onSelect:(i:number)=>void}) {
  return <div className="windowdetail compact-window"><div className="eyebrow">SELECTED WINDOW</div><h3>{w.primary ? name(w.primary) : "No reliable identification"}</h3>
    {w.primary && <ScientificName species={w.primary}/>}
    <span className={"reliability "+(w.primary?.reliability??"uncertain")}>{w.primary?labels[w.primary.reliability]:"Uncertain"}</span>
    {!!w.historically_supported_alerts.length&&<div className="window-alerts"><strong>Research alerts</strong><ul>{w.historically_supported_alerts.map(s=><li key={s.id}><SpeciesName species={s}/></li>)}</ul></div>}
    <details><summary>Window details &amp; candidates</summary><p>{w.reason}</p>{w.sound_context&&<p className="muted">Suggested sound context: {w.sound_context}. Not a verified annotation.</p>}<ul className="unified-list">{w.candidates.slice(0,3).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ul>{w.candidates.length>3&&<details><summary>More window candidates</summary><ul className="unified-list">{w.candidates.slice(3).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ul></details>}</details>
  </div>;
}
