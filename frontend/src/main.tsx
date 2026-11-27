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
import { Coverage, Exploration, ExplorationWindow } from "./Exploration";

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
            <b>{name(s)}</b>
            {s.scientific && s.scientific !== name(s) && <i>{s.scientific}</i>}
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
      <section className="card"><h2>Broad exploration</h2><p>14,795 native Perch outputs: 14,593 species-name labels, four complexes/hybrids and 198 sound events. Names are from the pinned native taxonomy; current accepted taxonomic status has not been independently audited for every label. Broad scores are uncalibrated and do not inherit the specialized benchmarks.</p><Coverage mode="broad" info={info}/></section>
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
  const [mode, setMode] = useState("broad");
  const player = useRef<HTMLAudioElement>(null),
    stop = useRef<number | null>(null);
  useEffect(() => {
    fetch("/api/info")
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
    if (f.size > 64 * 1024 * 1024) { setError("Choose a file up to 64 MiB."); return; }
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
  async function analyze() {
    if (!file || busy) return;
    setBusy(true);
    setError("");
    try {
      const data = new FormData();
      data.append("file", file);
      const response = await fetch("/api/analyze", {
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
          <div className="stack">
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
            <section className="card">
              <div className="sectionhead">
                <Icon id="headphones" />
                <h2>Audio input</h2>
              </div>
              <div className="mode-picker" role="group" aria-label="Recognition mode">
                <button type="button" aria-pressed={mode === "broad"} onClick={()=>setMode("broad")}>Broad exploration<small>14,597 native taxa · exploratory</small></button>
                <button type="button" aria-pressed={mode === "specialized"} onClick={()=>setMode("specialized")}>Specialized research<small>206 focal / 234 soundscape classes</small></button>
              </div>
              <p className="muted">{mode === "broad" ? "Explore unfamiliar wildlife without forcing it into our regional research taxonomy. Changing modes reuses the same inference." : "Regional research models with historical validation. Unfamiliar species or environments can still produce confidently wrong predictions."}</p>
              <Coverage mode={mode} info={info}/>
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
                <small className="mono">
                  WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4, WEBM, MPEG, MPG <span>·</span> 2 MIN / 64 MiB
                </small>
                <button
                  className="primary"
                  onClick={analyze}
                  disabled={!file || busy}
                >
                  {busy ? "Analyzing…" : "Analyze recording"}
                  <Icon id={busy ? "audio" : "arrow"} />
                </button>
              </div>
              {busy && (
                <p className="notice" role="status">
                  <span className="pulse" />
                  Analyzing the audio and matching species across windows…
                </p>
              )}
              {error && (
                <p role="alert" className="error">
                  {error}
                </p>
              )}
            </section>
            {file && url && (
              <section className="card">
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
                {mode === "broad" && result.exploration && <Exploration result={result} info={info} onSelect={playWindow}/>}
                {mode === "specialized" && <div className="twocol">
                  <section className="card">
                    <div className="eyebrow">COMPLETE RECORDING</div>
                    <h2 className="species">
                      {result.primary ? name(result.primary) : "Uncertain"}
                    </h2>
                    {result.primary?.scientific && (
                      <p className="latin">{result.primary.scientific}</p>
                    )}
                    <p className="muted">
                      {result.primary
                        ? "Specialized hypothesis · model score " +
                          result.primary.score?.toFixed(3)
                        : "No confident primary species identification."}
                    </p>
                    <details>
                      <summary>Recording rankings</summary>
                      <SpeciesList items={result.recording_alternatives} />
                    </details>
                  </section>
                  <section className="card">
                    <div className="eyebrow">MULTI-LABEL SOUNDSCAPE</div>
                    <h2 className="species">
                      {result.species_present.length} threshold alerts
                    </h2>
                    <p className="muted">
                      Thresholds have historical development support, not validation for arbitrary countries. Select a species to play its first flagged window.
                    </p>
                    <div className="chips">
                      {result.species_present.map((s) => (
                        <button key={s.id} type="button"
                          title={s.scientific}
                          aria-label={`Play first detection of ${name(s)}`}
                          onClick={() => {
                            const index = result.windows.findIndex(win => win.detections.some(d => d.id === s.id));
                            if (index >= 0) void playWindow(index);
                          }}>
                          <span aria-hidden="true">▷</span> {name(s)}
                        </button>
                      ))}
                    </div>
                  </section>
                </div>}
                <section className="card">
                  <div className="sectionhead">
                    <Icon id="layers" />
                    <h2>Species activity timeline</h2>
                  </div>
                  <p className="muted">
                    Select a window to hear the audio and inspect its
                    predictions. Times describe predicted window activity, with
                    five-second resolution.
                  </p>
                  <div className="timeline">
                    {result.windows.map((a, i) => (
                      <button
                        onClick={() => playWindow(i)}
                        key={a.start}
                        aria-pressed={selected === i}
                        className={
                          (selected === i ? "selected " : "") +
                          (mode === "specialized" && a.detections.length ? "has-alert" : "")
                        }
                        title={mode === "broad" ? "Inspect exploratory candidates" : a.detections.map(name).join(", ") || "No alerts"}
                      >
                        <Icon id="play" size={12} />
                        <span>
                          {clock(a.start)}–{clock(a.end)}
                        </span>
                        <b>{mode === "broad" ? "Explore" : `${a.detections.length} alerts`}</b>
                      </button>
                    ))}
                  </div>
                  {w && (mode === "broad" ? <ExplorationWindow window={w}/> : <WindowDetail window={w} />)}
                </section>
                {result.spectrogram && (
                  <section className="card">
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
