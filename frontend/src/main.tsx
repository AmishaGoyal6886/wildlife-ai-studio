import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  Info,
  Result,
  Species,
  clock,
  download,
  name,
} from "./types";
import "./style.css";
import { demoPath, examplesOnly, savedExamplesAvailable } from "./hosting";
import { SpeciesName } from "./SpeciesName";
import { Coverage, ExplorationWindow } from "./Exploration";
import { UnifiedOverview, UnifiedWindowDetail } from "./Unified";

type IconName =
  | "logo"
  | "upload"
  | "audio"
  | "arrow"
  | "info"
  | "lab"
  | "play"
  | "file"
  | "check"
  | "close"
  | "download"
  | "headphones"
  | "layers";
const paths: Record<IconName, React.ReactNode> = {
  logo: (
    <>
      <path d="M2 17c4-1 5-7 9-9 2-1 4 0 5 1l5-1-4 4c-1 5-6 8-12 6" />
      <path d="M4 15c4 0 6-1 8-3" />
    </>
  ),
  upload: (
    <>
      <path d="M12 16V3m-5 5 5-5 5 5M4 16v4h16v-4" />
    </>
  ),
  audio: (
    <>
      <path d="M3 10v4m4-8v12m5-16v20m5-15v10m4-7v4" />
    </>
  ),
  arrow: <path d="M4 12h15m-6-6 6 6-6 6" />,
  info: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 11v6m0-10v.5" />
    </>
  ),
  lab: (
    <>
      <path d="M3 6h18M3 12h18M3 18h18" />
      <path d="M7 4v4m9 2v4m-7 2v4" strokeWidth="3.5" />
    </>
  ),
  play: <path d="m8 5 10 7-10 7z" />,
  file: (
    <>
      <path d="M5 3h9l5 5v13H5zM14 3v5h5M8 14v2m3-4v6m3-5v4" />
    </>
  ),
  check: <path d="m4 12 5 5L20 6" />,
  close: <path d="m5 5 14 14m0-14L5 19" />,
  download: <path d="M12 3v12m-5-5 5 5 5-5M4 19v2h16v-2" />,
  headphones: (
    <>
      <path d="M3 15v-3a9 9 0 0 1 18 0v3M3 14h4v7H3zm14 0h4v7h-4z" />
    </>
  ),
  layers: <path d="m2 9 10-5 10 5-10 5zm0 5 10 5 10-5" />,
};
function Icon({ id, size = 18 }: { id: IconName; size?: number }) {
  return (
    <svg
      aria-hidden="true"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {paths[id]}
    </svg>
  );
}
function Contours() {
  return (
    <svg
      className="contours"
      aria-hidden="true"
      viewBox="0 0 500 220"
      preserveAspectRatio="xMaxYMid slice"
    >
      <g fill="none" stroke="currentColor" strokeWidth="1">
        {Array.from({ length: 32 }, (_, i) => (
          <path
            key={i}
            d={`M ${70 - i * 4} ${250 + i * 7} C ${150 - i * 2} ${140 - i * 7}, ${205 + i * 1.7} ${256 - i * 4}, ${255 + i * 4} ${98 - i * 3} S ${420 - i * 2} ${75 + i * 5}, ${525 + i * 2} ${-25 + i * 3}`}
          />
        ))}
      </g>
    </svg>
  );
}
function SpeciesList({
  items,
  rank = false,
}: {
  items: Species[];
  rank?: boolean;
}) {
  return items.length ? (
    <ol className="ranklist">
      {items.map((s, i) => (
        <li key={s.id}>
          <span className="rank">{String(i + 1).padStart(2, "0")}</span>
          <span className="min-w-0">
            <SpeciesName species={s}/>
          </span>
          <strong>
            {rank
              ? ((s.percentile ?? 0) * 100).toFixed(1)
              : (s.score ?? 0).toFixed(3)}
          </strong>
        </li>
      ))}
    </ol>
  ) : (
    <p className="muted">No candidates returned.</p>
  );
}
function Wave({ values, progress }: { values: number[]; progress: number }) {
  return (
    <svg
      role="img"
      aria-label="Recording waveform"
      className="wave"
      viewBox="0 0 800 80"
      preserveAspectRatio="none"
    >
      <path d="M0 40h800" stroke="#9eb39d" />
      {values.map((v, i) => (
        <line
          key={i}
          x1={(800 * (i + 0.5)) / values.length}
          x2={(800 * (i + 0.5)) / values.length}
          y1={40}
          y2={40 - 38 * Math.max(-1, Math.min(1, v))}
          strokeWidth={Math.max(1, 800 / values.length)}
          stroke={i / values.length <= progress ? "#d4773d" : "#417b65"}
        />
      ))}
      <line className="playhead" x1="0" x2="0" y1="5" y2="75" style={{ transform: "translateX(" + (800 * Math.min(1, Math.max(0, progress))) + "px)" }} />
    </svg>
  );
}
function Information({ info }: { info: Info }) {
  return (
    <div className="stack">
      <div className="hero">
        <div>
          <div className="eyebrow light">REFERENCE</div>
          <h1>Model information</h1>
          <p>Coverage, evaluation protocols and interpretation.</p>
        </div>
        <Contours />
      </div>
      <section className="card">
        <div className="sectionhead">
          <Icon id="layers" />
          <h2>Species coverage</h2>
        </div>
        <p>
          The focal classifier ranks {info.focal_classes ?? 206} classes. The
          multi-label soundscape model scores {info.soundscape_classes ?? 234}{" "}
          classes. Automatic alerts use development-supported per-class
          thresholds.{" "}
          {info.alert_classes != null && (
            <b>{info.alert_classes} classes have active alert thresholds.</b>
          )}
        </p>
        <p className="muted">
          Model scores describe relative preference. Soundscape percentiles
          compare a window with the reference score distribution. Neither
          measures the probability that a species is present.
        </p>
      </section>
      <section className="card"><h2>Automatic recognition and native coverage</h2><p>14,795 native Perch outputs: 14,593 species-name labels, four complexes/hybrids and 198 sound events. Names are from the pinned native taxonomy; current accepted taxonomic status has not been independently audited for every label. The automatic decision uses taxonomy membership, agreement, separate score margins, sound context and repeated evidence. It may abstain. Native scores are uncalibrated and do not inherit the specialized benchmarks.</p><Coverage mode="broad" info={info}/></section>
      <section className="card">
        <h2>Reported evaluation</h2>
        <div className="metrics">
          {[
            [
              "76.054%",
              "Independent five-second accuracy",
              "Each window classified using its own audio on the duplicate-cleaned focal audit.",
            ],
            [
              "93.153%",
              "Recording-aware accuracy",
              "Window classification with information from the same recording.",
            ],
            [
              "91.052%",
              "Recording-level accuracy",
              "One focal species prediction per recording.",
            ],
            [
              "0.87190",
              "Calibrated pooled macro ROC-AUC",
              "Multi-label soundscape ranking across scored classes with positive and negative examples.",
            ],
          ].map(([v, t, d]) => (
            <div key={v}>
              <strong>{v}</strong>
              <b>{t}</b>
              <p>{d}</p>
            </div>
          ))}
        </div>
        <p className="muted">
          The focal audit covered 32,114 windows from 4,269 recordings.
          Soundscape evaluation grouped 739 windows by 66 recordings, with 75
          classes eligible for pooled AUC. These historical recordings were
          consulted in earlier phases. Field conditions, overlapping calls and
          species outside the taxonomy can affect recognition. ROC-AUC does not
          measure alert precision.
        </p>
      </section>
    </div>
  );
}
function App() {
  const [page, setPage] = useState(
      location.hash === "#model" ? "model" : "lab",
    ),
    [info, setInfo] = useState<Info>({}),
    [file, setFile] = useState<File | null>(null),
    [url, setUrl] = useState(""),
    [preview, setPreview] = useState<Blob | null>(null),
    [result, setResult] = useState<Result | null>(null),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false),
    [drag, setDrag] = useState(false),
    [time, setTime] = useState(0),
    [selected, setSelected] = useState(0),
    [audioIssue, setAudioIssue] = useState("");
  const [country, setCountry] = useState("");
  const [demoLoading, setDemoLoading] = useState(false);
  const player = useRef<HTMLAudioElement>(null),
    stop = useRef<number | null>(null);
  const maxBytes = info.max_bytes ?? (import.meta.env.MODE === "public" ? 4 : 64) * 1024 ** 2;
  const maxSeconds = info.max_seconds ?? (import.meta.env.MODE === "public" ? 20 : 120);
  useEffect(() => {
    if (!examplesOnly) fetch("/api/info")
      .then((r) => (r.ok ? r.json() : {}))
      .then(setInfo)
      .catch(() => {});
    const change = () => setPage(location.hash === "#model" ? "model" : "lab");
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  useEffect(() => {
    if (!file) {
      setUrl("");
      return;
    }
    const u = URL.createObjectURL(preview ?? file);
    setUrl(u);
    return () => URL.revokeObjectURL(u);
  }, [file, preview]);
  function choose(f?: File) {
    if (!f || busy) return;
    setError("");
    if (!/\.(wav|ogg|flac|mp3|m4a|aac|opus|wma|aiff|amr|mp4|webm|mpeg|mpg)$/i.test(f.name)) {
      setError("Choose one of the supported audio or video formats.");
      return;
    }
    if (f.size > maxBytes) { setError(`Choose a file up to ${maxBytes / 1024 ** 2} MiB.`); return; }
    if (!f.size) {
      setError("This file is empty. Choose another recording.");
      return;
    }
    setPreview(null);
    setFile(f);
    setResult(null);
    setSelected(0);
    setTime(0);
    setAudioIssue("");
    stop.current = null;
  }
  function clear() {
    setPreview(null);
    setFile(null);
    setResult(null);
    setError("");
    setAudioIssue("");
    setTime(0);
    stop.current = null;
  }
  async function loadExample(filename: string) {
    if (busy || demoLoading) return;
    setDemoLoading(true);
    setError("");
    try {
      const response = await fetch(demoPath(filename));
      if (!response.ok) throw Error("The example could not be loaded. Please upload a recording.");
      const blob = await response.blob();
      const recording = new File([blob], filename, { type: blob.type });
      if (examplesOnly) {
        const saved = await fetch(demoPath(filename + ".json"));
        if (!saved.ok) throw Error("The saved analysis could not be loaded.");
        const analysis: Result = await saved.json();
        choose(recording);
        setResult(analysis);
      } else {
        choose(recording);
      }
    } catch (e) { setError(e instanceof Error ? e.message : "Example unavailable."); }
    finally { setDemoLoading(false); }
  }
  async function analyze() {
    if (!file || busy || demoLoading) return;
    setBusy(true);
    setError("");
    try {
      const data = new FormData();
      data.append("file", file);
      const response = await fetch("/api/analyze" + (country ? "?country="+encodeURIComponent(country) : ""), {
        method: "POST",
        headers: { "X-Audio-Preview": "wav" },
        body: data,
      });
      if (!response.ok) {
        const e = await response.json().catch(() => ({}));
        throw Error(
          typeof e.detail === "string"
            ? e.detail
            : "Analysis failed (HTTP " +
                response.status +
                "). Please try again.",
        );
      }
      const { playback_wav, ...out } = await response.json();
      if (playback_wav) {
        const bytes = Uint8Array.from(atob(playback_wav), c => c.charCodeAt(0));
        setPreview(new Blob([bytes], { type: "audio/wav" }));
        setAudioIssue("");
      }
      setResult(out);
      setSelected(0);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed. Try again.");
    } finally {
      setBusy(false);
    }
  }
  async function playWindow(index: number) {
    if (!result || !player.current) return;
    const w = result.windows[index];
    setSelected(index);
    stop.current = w.end;
    player.current.currentTime = w.start;
    try {
      await player.current.play();
    } catch {
      setAudioIssue(
        "Your browser could not play this audio format. The window predictions remain available.",
      );
    }
  }
  const w = result?.windows[selected];
  return (
    <>
      <header>
        <div className="shell nav">
          <a href="#lab" className="brand">
            <span>
              <Icon id="logo" size={25} />
            </span>
            Wildlife AI
          </a>
          <nav>
            <a href="#lab" aria-current={page === "lab" ? "page" : undefined}>
              <Icon id="lab" />
              Audio lab
            </a>
            <a
              href="#model"
              aria-current={page === "model" ? "page" : undefined}
            >
              <Icon id="info" />
              Model info
            </a>
          </nav>
        </div>
      </header>
      <main className="shell">
        {page === "model" ? (
          <Information info={info} />
        ) : (
          <div className={"stack lab-layout"+(file ? " has-file" : "")}>
            <section className="hero">
              <div>
                <div className="eyebrow light">
                  <Icon id="audio" size={14} /> BIOACOUSTICS LAB
                </div>
                <h1>Recording analyzer</h1>
                <p>
                  Identify wildlife and explore species activity across a
                  recording.
                </p>
              </div>
              <Contours />
            </section>
            <section className="card input-card">
              <div className="sectionhead">
                <Icon id="headphones" />
                <h2>{examplesOnly ? "Explore a saved analysis" : "Audio input"}</h2>
              </div>
              {examplesOnly ? <>
                <p>Play a recording and inspect its saved model output, or <a href="./">upload your own recording for live analysis</a>.</p>
                <div className="demo-actions">{[["Indian Nightjar","indian-nightjar.ogg"],["Overlapping chorus","overlapping-chorus.ogg"],["Silence","silence.wav"]].map(([label,filename])=><button key={filename} disabled={demoLoading} onClick={()=>loadExample(filename)}>{label}</button>)}</div>
                <small role="status">{demoLoading ? "Loading example…" : file ? "Saved result · " + file.name : "Select an example to see its timeline and predictions."}</small>
                <p><a href={demoPath("ATTRIBUTION.html")}>Recording credits</a></p>
              </> : <>
              <p className="muted input-caption">Upload audio or video. Explore matches and uncertainty.</p>
              {!file ? (
                <div
                  className={"drop " + (drag ? "drag" : "")}
                  onDragOver={(e) => {
                    e.preventDefault();
                    setDrag(true);
                  }}
                  onDragLeave={() => setDrag(false)}
                  onDrop={(e) => {
                    e.preventDefault();
                    setDrag(false);
                    choose(e.dataTransfer.files[0]);
                  }}
                >
                  <span className="iconbox">
                    <Icon id="upload" size={24} />
                  </span>
                  <b>Drop your recording here</b>
                  <input
                    className="recording-picker"
                    type="file"
                    aria-label="Choose a recording file"
                    disabled={busy}
                    onChange={(event) => {
                      choose(event.currentTarget.files?.[0]);
                      event.currentTarget.value = "";
                    }}
                  />
                </div>
              ) : (
                <div className="file">
                  <span className="iconbox">
                    <Icon id="file" />
                  </span>
                  <div>
                    <b>{file.name}</b>
                    <small>{(file.size / 1024 / 1024).toFixed(2)} MB</small>
                  </div>
                  <button
                    className="plain"
                    disabled={busy}
                    onClick={clear}
                    aria-label="Remove recording"
                  >
                    <Icon id="close" />
                  </button>
                </div>
              )}
              <div className="actions">
                <details className="format-help"><summary>14 formats · {maxSeconds === 120 ? "2 min" : maxSeconds + " s"} · {maxBytes / 1024 ** 2} MiB</summary><p>WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4, WEBM, MPEG and MPG. Video uses its first audio track.</p></details>
                <button
                  className="primary"
                  onClick={analyze}
                  disabled={!file || busy || demoLoading}
                >
                  {busy ? "Analyzing…" : "Analyze recording"}
                  <Icon id={busy ? "audio" : "arrow"} />
                </button>
              </div>
              <details className="input-settings"><summary>Species search, country &amp; examples</summary>
              <details className="coverage"><summary>Country context</summary><label>Recording country (optional)<select aria-label="Recording country (optional)" disabled={busy} value={country} onChange={e=>setCountry(e.target.value)}><option value="">No country context</option>{Object.entries(info.countries??{}).map(([id,label])=><option value={id} key={id}>{label}</option>)}</select></label><p className="muted">Adds GBIF occurrence evidence without excluding species or increasing confidence. Only candidate names and country are queried; audio is not sent to GBIF.</p></details>
              <Coverage mode="broad" info={info}/>
              <details className="coverage"><summary>Quick guide &amp; shareable examples</summary>
                <ol><li>Choose a recording, or load an example below, then select Analyze recording.</li><li>Read the primary suggestion and its reliability label. Exploratory candidates and historical threshold alerts are not confirmed sightings.</li><li>Select timeline windows to listen, inspect the spectrogram, and export CSV or JSON. Advanced Analysis keeps the original model scores.</li></ol>
                <div className="demo-actions">{[["Indian Nightjar", "indian-nightjar.ogg"], ["Overlapping chorus", "overlapping-chorus.ogg"], ["Silence", "silence.wav"], ["Unsupported test tone", "unsupported-tone.wav"]].map(([label, filename]) => <button key={filename} type="button" disabled={busy || demoLoading} onClick={() => loadExample(filename)}>{label}</button>)}</div>
                <p className="muted" role="status">{demoLoading ? "Loading example…" : "Examples demonstrate behavior, including missed calls and abstention; they are not an accuracy test."}</p>
                <p className="muted">Nightjar: Gypsypkd, public domain. Chorus: Sueur, Pavoine, Hamerlynck &amp; Duvail (2008), CC BY 2.5; four-second source excerpt. <a href={demoPath("ATTRIBUTION.html")} target="_blank" rel="noreferrer">Sources, licenses &amp; downloads</a>.</p>
              </details>
              </details>
              </>}
              {busy && (
                <div className="processing" role="status"><span className="wave-bars" aria-hidden="true"><i/><i/><i/><i/><i/></span><span>Listening to your recording…<small>Finding matches across each window.</small></span></div>
              )}
              {error && (
                <p role="alert" className="error">
                  {error} {savedExamplesAvailable && !examplesOnly && <a href="?examples=1">Explore saved examples</a>}
                </p>
              )}
            </section>
            {file && url && (
              <section className="card player-card">
                <div className="sectionhead">
                  <Icon id="audio" />
                  <h2>Audio player</h2>
                </div>
                {result && (
                  <Wave
                    values={result.waveform}
                    progress={time / result.duration}
                  />
                )}
                <audio
                  controls
                  ref={player}
                  src={url}
                  preload="metadata"
                  onTimeUpdate={(e) => {
                    const el = e.currentTarget;
                    setTime(el.currentTime);
                    if (
                      stop.current !== null &&
                      el.currentTime >= stop.current
                    ) {
                      el.pause();
                      stop.current = null;
                    }
                  }}
                  onError={() =>
                    setAudioIssue(
                      "Preview playback is unavailable for this file in your browser. You can still analyze the recording.",
                    )
                  }
                />
                {audioIssue && (
                  <p className="muted" role="status">
                    {audioIssue}
                  </p>
                )}
              </section>
            )}
            {result && (
              <>
                <div className="resultshead" role="region" aria-label="Analysis results">
                  <div>
                    <div className="eyebrow">ANALYSIS</div>
                    <h2>Recording results</h2>
                  </div>
                  <div className="exports">
                    {(["csv", "json"] as const).map((f) => (
                      <button
                        key={f}
                        className="outline"
                        onClick={() => download(result, f)}
                      >
                        <Icon id="download" size={14} />
                        {f.toUpperCase()}
                      </button>
                    ))}
                  </div>
                </div>
                <UnifiedOverview result={result} onSelect={playWindow}/>
                <section className="card timeline-card">
                  <div className="sectionhead">
                    <Icon id="layers" />
                    <h2>Species activity timeline</h2>
                  </div>
                  <p className="muted">
                    Select a five-second window to listen and explore.
                  </p>
                  <div className="timeline">
                    {result.windows.map((a, i) => {
                      const primary = result.unified?.windows[i]?.primary;
                      return (
                      <button
                        onClick={() => playWindow(i)}
                        key={a.start}
                        aria-pressed={selected === i}
                        className={
                          (selected === i ? "selected " : "") +
                          (result.unified?.windows[i]?.historically_supported_alerts.length ? "has-alert" : "")
                        }
                        title={primary ? `Suggested · ${name(primary)}` : "Identification withheld"}
                      >
                        <Icon id="play" size={12} />
                        <span>
                          {clock(a.start)}–{clock(a.end)}
                        </span>
                        {primary ? <SpeciesName species={primary}/> : <b>Uncertain</b>}
                      </button>
                    );})}
                  </div>
                  {result.unified?.windows[selected] && <UnifiedWindowDetail window={result.unified.windows[selected]} onSelect={playWindow}/>}
                </section>

                {result.spectrogram && (
                  <section className="card spectrogram-card">
                    <div className="sectionhead">
                      <Icon id="audio" />
                      <h2>Spectrogram</h2>
                    </div>
                    <img
                      className="spectrogram"
                      src={
                        result.spectrogram.startsWith("data:")
                          ? result.spectrogram
                          : "data:image/png;base64," + result.spectrogram
                      }
                      alt="Time-frequency spectrogram of the uploaded recording"
                    />
                  </section>
                )}
                <details className="card advanced-analysis"><summary>Advanced Analysis</summary><p className="notice">Raw native logits, specialized ensemble scores and calibration percentiles use different scales. They are never directly compared or averaged in the automatic decision.</p><div className="twocol"><div><h3>Specialized recording rankings</h3><small>Ensemble score · not presence probability</small><SpeciesList items={result.recording_alternatives}/></div><div><h3>Native recording rankings</h3><small>Peak raw logit · uncalibrated</small><SpeciesList items={result.exploration?.candidates.slice(0,5)??[]}/></div></div>{w&&<><WindowDetail window={w}/><ExplorationWindow window={w}/></>}</details>
                <p className="footnote">
                  Model {result.model_version} · {result.windows.length} windows
                  · {clock(result.duration)} duration
                </p>
              </>
            )}
          </div>
        )}
      </main>
      <footer>
        <div className="shell">
          <span>Wildlife AI</span>
          <a href="#model">
            Model information <Icon id="arrow" size={13} />
          </a>
        </div>
      </footer>
    </>
  );
}
function WindowDetail({ window: w }: { window: Activity }) {
  return (
    <div className="windowdetail">
      <div className="eyebrow">
        SELECTED WINDOW · {clock(w.start)}–{clock(w.end)}
      </div>
      <div className="twocol">
        <div>
          <h3>Independent focal predictions</h3>
          <small>Ranked by model score</small>
          <SpeciesList items={w.focal} />
        </div>
        <div>
          <h3>Simultaneous species alerts</h3>
          <small>Reference percentile (0–100)</small>
          {w.detections.length ? (
            <SpeciesList items={w.detections} rank />
          ) : (
            <p className="muted">No confident detections in this window.</p>
          )}
          <details>
            <summary>Exploratory soundscape candidates</summary>
            <SpeciesList items={w.soundscape_alternatives || []} rank />
          </details>
        </div>
      </div>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
