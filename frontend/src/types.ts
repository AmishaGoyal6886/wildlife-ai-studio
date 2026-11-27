export type Species = {
  id: string;
  common?: string;
  scientific?: string;
  score?: number;
  percentile?: number;
};
export type Activity = {
  start: number;
  end: number;
  focal: Species[];
  detections: Species[];
  soundscape_scores?: number[];
  soundscape_alternatives?: Species[];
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
};
export type Info = {
  model_version?: string;
  alert_classes?: number;
  focal_classes?: number;
  soundscape_classes?: number;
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
    type: "model_score" | "reference_percentile",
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
        type === "model_score" ? (s.score ?? "") : (s.percentile ?? ""),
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
            },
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
