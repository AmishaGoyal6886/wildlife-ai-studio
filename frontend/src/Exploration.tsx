import React, { useEffect, useState } from "react";
import { Activity, Info, Result, Species, name } from "./types";
import { ScientificName, SpeciesName } from "./SpeciesName";

export function Coverage({ mode, info }: { mode: string; info: Info }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState(""), [found, setFound] = useState<{total:number; results:Species[]} | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    if (!open) return;
    const controller = new AbortController();
    const timer = setTimeout(() => {
      setFound(null); setError("");
      fetch(`/api/species?mode=${mode}&q=${encodeURIComponent(query)}`, {signal:controller.signal})
        .then(r => {if (!r.ok) throw Error(); return r.json()}).then(setFound)
        .catch(e => {if(e.name !== "AbortError") setError("Species search is temporarily unavailable.")});
    }, 250);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [query, mode, open]);
  return <details className="coverage" onToggle={event=>setOpen(event.currentTarget.open)}><summary>Search supported species · {mode === "broad" ? (info.native_taxonomy?.taxon_count ?? 14597).toLocaleString() + " native taxa" : "234 soundscape classes"}</summary>
    <label>Common or scientific name<input type="search" value={query} maxLength={100} onChange={e => setQuery(e.target.value)} placeholder="e.g. Indian Peafowl or Pavo cristatus" /></label>
    <p className="muted">Coverage means the model has an output, not verified recognition accuracy. Common names are provided only where mapped; scientific-name search covers all native taxa.</p>
    <p role="status">{error || (found ? `${found.total.toLocaleString()} matches${found.total > 50 ? " · first 50 shown" : ""}` : "Searching…")}</p>
    <ul className="coverage-list">{found?.results.map(s => <li key={s.id}><SpeciesName species={s}/><small>{s.id}{s.alert_eligible !== undefined ? (s.alert_eligible ? " · threshold-enabled" : " · exploratory only") : " · exploratory only"}</small></li>)}</ul>
  </details>;
}

function NativeList({items, onSelect}:{items:Species[]; onSelect?:(i:number)=>void}) {
  return <ol className="ranklist native-list">{items.map((s,i) => <li key={s.id}><span className="rank">{i+1}</span><span><SpeciesName species={s}/><small>Exploratory candidate</small></span><strong>{s.score?.toFixed(3)}</strong>{onSelect && s.peak_window !== undefined && <button className="outline" onClick={()=>onSelect(s.peak_window!)} aria-label={`Play peak window for ${name(s)}`}>▷</button>}</li>)}</ol>;
}

type Region = {country:string; country_name:string; disclosure:string; results:{id:string; status:string; count?:number; source?:string}[]};
export function Exploration({result, info, onSelect}:{result:Result; info:Info; onSelect:(i:number)=>void}) {
  const [country, setCountry] = useState(""), [region, setRegion] = useState<Region|null>(null), [pending,setPending] = useState(false), [error,setError] = useState("");
  const candidates = result.exploration?.candidates ?? [];
  useEffect(()=>{
    setRegion(null); setError(""); setPending(false);
    if(!country || !candidates.length) return;
    const controller = new AbortController(); setPending(true);
    fetch(`/api/region?country=${country}&indices=${candidates.map(s=>s.index).join(",")}`, {signal:controller.signal})
      .then(r=>{if(!r.ok) throw Error(); return r.json()}).then(setRegion)
      .catch(e=>{if(e.name !== "AbortError") setError("Country records unavailable. Unrestricted candidates are shown.")})
      .finally(()=>{if(!controller.signal.aborted) setPending(false)});
    return ()=>controller.abort();
  },[country,result]);
  const filtered = region ? candidates.filter(s=>region.results.some(x=>x.id===s.id && x.status === "recorded")) : candidates;
  return <section className="card exploration">
    <div className="eyebrow">BROAD WILDLIFE EXPLORATION · NOT VALIDATED ALERTS</div>
    <h2>{candidates.length ? name(candidates[0]) : "No audible signal"}</h2>
    {candidates[0] && <ScientificName species={candidates[0]}/>}
    <p>{candidates.length ? "Top unrestricted exploratory candidate. Several ranked candidates can reflect simultaneous calls, confusion, or background sound; their presence is unconfirmed." : "The existing silence gate suppressed native candidates. No species is asserted."}</p>
    <p className="notice">Native scores are uncalibrated raw logits, not probabilities. No broad-species alert thresholds or reliable out-of-distribution rejection have been established.</p>
    <div className="region-controls"><label>Optional country context<select value={country} onChange={e=>setCountry(e.target.value)}><option value="">Unrestricted · all regions</option>{Object.entries(info.countries ?? {}).map(([id,label])=><option key={id} value={id}>{label} · recorded occurrences</option>)}</select></label><span className="muted">Uses GBIF occurrence records. Candidate names and selected country are queried; audio stays on this server.</span></div>
    {pending && <p role="status">Checking country records; unrestricted candidates remain visible…</p>}
    {error && <p role="status">{error}</p>}
    {region && <p className="notice">{filtered.length}/{candidates.length} ranked candidates have recorded occurrences in {region.country_name}. Filtering is a display aid, not a range restriction. No records does not mean absence; introduced/captive records may be included. Scores and exports remain unrestricted.</p>}
    <h3>{region ? "Candidates with country records" : "Ranked candidates across the recording"}</h3>
    <small>Peak score over five-second windows · maximum, not average</small>
    <NativeList items={filtered.slice(0,5)} onSelect={onSelect}/>{filtered.length > 5 && <details><summary>Show {filtered.length-5} more exploratory candidates</summary><NativeList items={filtered.slice(5)} onSelect={onSelect}/></details>}
    {!filtered.length && candidates.length > 0 && <p>No matching occurrence records were confirmed. View unrestricted candidates below.</p>}
    {region && <details><summary>Unrestricted candidates and occurrence evidence</summary><NativeList items={candidates} onSelect={onSelect}/><ul>{region.results.map(x=><li key={x.id}><SpeciesName species={candidates.find(s=>s.id===x.id)??{id:x.id}}/>{x.status.replaceAll("_"," ")} {x.count !== undefined && `(${x.count.toLocaleString()})`} {x.source && <a href={x.source} target="_blank" rel="noreferrer">GBIF evidence</a>}</li>)}</ul></details>}
  </section>;
}

export function ExplorationWindow({window:w}:{window:Activity}) {
  const x = w.exploration; if(!x) return null;
  return <div className="windowdetail"><div className="eyebrow">SELECTED FIVE-SECOND WINDOW · EXPLORATORY</div>
    <div className="twocol"><div><h3>Potential simultaneous species</h3><small>Independent native scores · no presence threshold</small><NativeList items={x.candidates.slice(0,10)}/></div><div><h3>Sound context</h3><p className="muted">Native sound-event ranks provide context, not a validated wildlife rejection rule.</p><NativeList items={x.sound_events}/>
    <h3>Why remain uncertain?</h3><ul className="uncertainty"><li>Specialized and native top species {x.uncertainty.native_focal_disagreement ? "disagree" : "do not disagree"}; agreement alone does not confirm presence.</li><li>Specialized score margin: {x.uncertainty.focal_margin.toFixed(3)}. Native margin: {x.uncertainty.native_margin?.toFixed(3) ?? "not applicable"}.</li><li>Embedding deviation from training center: {x.uncertainty.standardized_embedding_rms.toFixed(3)} standardized RMS. No rejection cutoff is validated.</li></ul></div></div>
  </div>;
}
