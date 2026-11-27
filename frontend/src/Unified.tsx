import React from "react";
import { Result, UnifiedCandidate, UnifiedWindow, clock, name } from "./types";

const labels:Record<string,string>={historical_alert:"Historical threshold alert",agreement:"Corroborated suggestion",tentative:"Tentative identification",exploratory:"Exploratory alternative"};

function Candidate({s,onSelect}:{s:UnifiedCandidate;onSelect:(i:number)=>void}) {
  return <li className="unified-candidate"><div><b>{name(s)}</b>{s.scientific!==name(s)&&<i>{s.scientific}</i>}<small className={"reliability "+s.reliability}>{s.review_required ? "Review required · " : ""}{labels[s.reliability]}</small><small>{(s.reliability==="historical_alert" ? s.alert_intervals??s.intervals : s.intervals).map(x=>`${clock(x.start)}–${clock(x.end)}`).join(" · ")}</small></div><button className="outline" aria-label={`Play evidence for ${name(s)}`} onClick={()=>onSelect(s.first_window)}>▷ Listen</button></li>;
}

export function UnifiedOverview({result,onSelect}:{result:Result;onSelect:(i:number)=>void}) {
  const u=result.unified;if(!u)return null;
  const primary=u.primary;
  const others=u.candidates.filter(s=>s.scientific!==primary?.scientific);
  const alerts=u.historically_supported_alerts;
  return <section className="card unified-overview">
    <div className="eyebrow">AUTOMATIC RECOGNITION · EVIDENCE BEFORE CERTAINTY</div>
    <div className="unified-primary"><div><h2 className="species">{primary ? name(primary) : "No reliable identification"}</h2>{primary?.scientific!==name(primary??{id:""})&&<p className="latin">{primary?.scientific}</p>}<span className={"reliability "+(primary?.reliability??"uncertain")}>{primary ? (primary.reliability==="historical_alert" ? "Historical alert support · review context" : labels[primary.reliability]) : "Uncertain · identification withheld"}</span></div>{primary&&<button className="outline" onClick={()=>onSelect(primary.first_window)}>Listen to evidence ▷</button>}</div>
    <p className="decision-reason">{u.reason}</p>
    {primary&&<p className="muted">Suggestion supported in {primary.support_windows} of {primary.total_windows} five-second windows. This fraction describes consistency, not confidence.</p>}
    <div className="unified-grid"><div><h3>Multiple-species signals</h3><p className="muted">Historical thresholds are preserved. These alerts have research support, but are not validated for every habitat or country.</p>
      {alerts.length ? <ul className="unified-list">{alerts.map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ul> : <p className="notice">No historical species alerts. This does not establish that wildlife is absent.</p>}
    </div><div><h3>Ranked alternatives &amp; potential callers</h3><p className="muted">Automatically ordered by evidence. Several candidates may reflect overlap or confusion; they are not confirmed detections.</p>
      <ol className="unified-list">{others.slice(0,5).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ol>
      {!others.length&&<p className="muted">No additional candidates.</p>}
      {others.length>5&&<details><summary>More exploratory alternatives</summary><ol className="unified-list">{others.slice(5).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ol></details>}
    </div></div>
    {u.geography&&<div className="notice"><b>Country context: {u.geography.country_name}</b><p>Recorded occurrences were found for {u.geography.results.filter(x=>x.status==="recorded").length} of {u.geography.results.length} queried candidates. This does not increase identification confidence or restrict the result to that country.</p><details><summary>Occurrence evidence and limits</summary><p>{u.geography.disclosure}</p><ul>{u.geography.results.map(x=><li key={x.id}>{name(u.candidates.find(s=>`native:${s.native_index}`===x.id)??{id:x.id})}: {x.status.replaceAll("_"," ")} {x.source&&<a href={x.source} target="_blank" rel="noreferrer">GBIF source</a>}</li>)}</ul></details></div>}
  </section>;
}

export function UnifiedWindowDetail({window:w,onSelect}:{window:UnifiedWindow;onSelect:(i:number)=>void}) {
  return <div className="windowdetail"><div className="eyebrow">SELECTED WINDOW · AUTOMATIC DECISION</div><h3>{w.primary ? name(w.primary) : "Identification withheld"}</h3><p>{w.reason}</p>{w.sound_context&&<p className="muted">Sound context: {w.sound_context}. Context is a model suggestion, not a verified annotation.</p>}<ul className="unified-list">{w.candidates.slice(0,5).map(s=><Candidate key={s.id} s={s} onSelect={onSelect}/>)}</ul></div>;
}
