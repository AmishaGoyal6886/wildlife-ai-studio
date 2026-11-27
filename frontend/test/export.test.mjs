import { test } from "node:test";
import assert from "node:assert/strict";
import { clock, csv, name } from "../src/types.ts";

test("exports separate focal, simultaneous and exploratory scores with model and clipped timestamps", () => {
  const frog = { id: "f", common: "Frog, spotted", scientific: "A. test" };
  const rail = { id: "r", common: "Rail" };
  const focal = { ...frog, score: 0.61 };
  const input = {
    model_version: "v-test",
    duration: 3.25,
    primary: focal,
    recording_alternatives: [focal],
    soundscape_classes: [frog, rail],
    windows: [
      {
        start: 0,
        end: 3.25,
        focal: [focal],
        detections: [
          { ...frog, percentile: 0.98 },
          { ...rail, percentile: 0.96 },
        ],
        soundscape_scores: [0.98, 0.96],
      },
    ],
  };
  const out = csv(input);
  assert.match(
    out,
    /"v-test","0","3.25","independent_window","f","Frog, spotted","A. test","model_score","0.61"/,
  );
  assert.equal(out.split('"soundscape_alert"').length - 1, 2);
  assert.equal(out.split('"soundscape_class"').length - 1, 2);
});
test("uncertain recordings do not acquire alerts from the focal classifier", () => {
  const result = {
    model_version: "v",
    duration: 5,
    primary: null,
    recording_alternatives: [],
    windows: [
      { start: 0, end: 5, focal: [{ id: "f", score: 0.2 }], detections: [] },
    ],
  };
  assert.doesNotMatch(csv(result), /"primary"|"soundscape_alert"/);
});
test("partial-window display and unlabelled taxonomy entries", () => {
  assert.equal(clock(65.25), "1:05.25");
  assert.equal(name({ id: "abc" }), "abc");
});
