export type Species = {
  id: string;
  common?: string;
  scientific?: string;
  score?: number;
  percentile?: number;
  index?: number;
  peak_window?: number;
  alert_eligible?: boolean;
};
export type NativeWindow = {candidates: Species[]; sound_events: Species[]; uncertainty: {focal_margin:number; native_margin:number|null; native_focal_disagreement:boolean; standardized_embedding_rms:number}};
export type UnifiedCandidate = Species & {reliability:string; review_required:boolean; evidence:string[]; sources:string[]; native_index?:number; first_window:number; window_indices:number[]; intervals:{start:number;end:number}[]; alert_intervals?:{start:number;end:number}[]; support_windows?:number; total_windows?:number};
export type UnifiedWindow = {primary:UnifiedCandidate|null;abstained:boolean;reason:string;sound_context:string|null;historically_supported_alerts:UnifiedCandidate[];candidates:UnifiedCandidate[]};
export type UnifiedResult = UnifiedWindow & {policy_version:string;decision_coverage:number;windows:UnifiedWindow[];geography?:{country_name:string;disclosure:string;results:{id:string;status:string;source?:string}[]}};
export type Activity = {
  start: number;
  end: number;
  focal: Species[];
  detections: Species[];
  soundscape_scores?: number[];
  soundscape_alternatives?: Species[];
  exploration?: NativeWindow;
};
export type Result = {
  duration: number;
  primary: Species | null;
  recording_alternatives: Species[];
  species_present: Species[];
  windows: Activity[];
  model_version: string;
  waveform: number[];
  spectrogram: string;
  soundscape_classes?: Species[];
  exploration?: {candidates: Species[]; status:string; score_type:string; aggregation:string};
  unified?: UnifiedResult;
};
export type Info = {
  max_bytes?: number;
  max_seconds?: number;
  model_version?: string;
  alert_classes?: number;
  focal_classes?: number;
  soundscape_classes?: number;
  native_taxonomy?: {taxon_count:number};
  countries?: Record<string,string>;
};
export const name = (sp: Species) => sp.common || sp.scientific || sp.id;
export function clock(s: number) {
  const t = Math.max(0, s);
  return (
    Math.floor(t / 60) +
    ":" +
    String(Math.floor(t % 60)).padStart(2, "0") +
    (t % 1 >= 0.01
      ? "." +
        Math.floor((t % 1) * 100)
          .toString()
          .padStart(2, "0")
      : "")
  );
}
export function csv(result: Result) {
  const rows: Array<Array<string | number>> = [
    [
      "model_version",
      "start_s",
      "end_s",
      "scope",
      "species_id",
      "common_name",
      "scientific_name",
      "score_type",
      "value",
    ],
  ];
  function add(
    start: number,
    end: number,
    scope: string,
    species: Species[],
    type: "model_score" | "reference_percentile" | "native_logit_uncalibrated",
  ) {
    for (const s of species)
      rows.push([
        result.model_version,
        start,
        end,
        scope,
        s.id,
        s.common || "",
        s.scientific || "",
        type,
        type !== "reference_percentile" ? (s.score ?? "") : (s.percentile ?? ""),
      ]);
  }
  add(
    0,
    result.duration,
    "primary",
    result.primary ? [result.primary] : [],
    "model_score",
  );
  add(
    0,
    result.duration,
    "recording_alternatives",
    result.recording_alternatives,
    "model_score",
  );
  for (const w of result.windows) {
    add(w.start, w.end, "native_exploratory_not_alert", w.exploration?.candidates ?? [], "native_logit_uncalibrated");
    add(w.start, w.end, "native_sound_event", w.exploration?.sound_events ?? [], "native_logit_uncalibrated");
    add(w.start, w.end, "independent_window", w.focal, "model_score");
    add(
      w.start,
      w.end,
      "soundscape_alert",
      w.detections,
      "reference_percentile",
    );
    if (w.soundscape_scores && result.soundscape_classes) {
      const all = result.soundscape_classes.map((sp, i) => ({
        ...sp,
        percentile: w.soundscape_scores![i],
      }));
      add(w.start, w.end, "soundscape_class", all, "reference_percentile");
    } else {
      add(
        w.start,
        w.end,
        "soundscape_candidate",
        w.soundscape_alternatives || [],
        "reference_percentile",
      );
    }
  }
  for (const [i,u] of (result.unified?.windows ?? []).entries()) {
    const w=result.windows[i];
    rows.push([result.model_version,w.start,w.end,"unified_primary",u.primary?.id??"",u.primary?.common??"",u.primary?.scientific??"","decision",u.primary?.reliability??"abstained"]);
    for(const s of u.candidates) rows.push([result.model_version,w.start,w.end,"unified_candidate",s.id,s.common??"",s.scientific??"","evidence_status",s.reliability+(s.review_required?";review_required":"")]);
  }
  return rows
    .map((row) =>
      row.map((v) => '"' + String(v).replaceAll('"', '""') + '"').join(","),
    )
    .join("\r\n");
}
export function download(result: Result, format: "json" | "csv") {
  const data =
    format === "csv"
      ? csv(result)
      : JSON.stringify(
          {
            ...result,
            score_types: {
              score: "model_score",
              percentile: "reference_percentile",
              native_score: "uncalibrated raw native logit; exploratory, not a validated alert or probability",
            },
            country_context: "Occurrence context never changes model scores or turns missing records into species absence.",
            time_unit: "seconds",
          },
          null,
          2,
        );
  const url = URL.createObjectURL(
    new Blob([data], {
      type: format === "csv" ? "text/csv;charset=utf-8" : "application/json",
    }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = "wildlife-ai-results." + format;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
