# Wildlife AI V3 architecture

```mermaid
flowchart LR
  A[Audio or video upload] --> B[React dashboard]
  B -->|multipart request| C[FastAPI single-job worker]
  C --> D[Bounded decode to mono 32 kHz]
  D --> E[Persistent Perch V2 ONNX]
  E --> N[Native logits: 14,597 taxa + 198 sound events]
  N --> O[Exploratory ranks, peak windows, descriptive uncertainty]
  O --> M
  E --> F[Five-second focal windows]
  F --> G[Probes + regularized/angular heads]
  G --> H[Ranked species and recording summary]
  E --> I[Padded 2.5-second half views]
  I --> J[Native Perch mapping + ridge SED]
  J --> K[Per-class empirical calibration]
  K --> L[15 threshold-enabled alerts + 219 exploratory scores]
  H --> M[Timeline, spectrogram, exports]
  L --> M
```

## Inference path

The API accepts one audio file up to 120 seconds and 64 MiB. The upload is parsed once, bounded, decoded once, resampled to the evaluated 32 kHz mono representation, and released after processing. A persistent worker runs the frozen Perch V2 ONNX backbone and both existing task heads. Only one recording runs at a time; concurrent requests receive HTTP 429.

The focal head scores independent five-second windows and presents a recording-level summary separately. The soundscape head produces a 234-class score vector for each five-second output window. Its calibrated values are empirical per-class percentiles, not probabilities. Only the existing 15 supported classes can produce production alerts. The other 219 scores remain exploratory. Timeline ranges are five-second window activity estimates, not verified call boundaries.

## Data flow and privacy

Audio remains in the request worker's temporary storage. Responses carry `Cache-Control: private, no-store`; there is no result retrieval endpoint or server-side recording library. The browser keeps the selected recording and results until the user clears them or closes the page. The Docker Compose port binds to loopback for local use.

The frontend does not infer soundscape alerts from focal predictions. It renders the independent multi-label output, focal alternatives, waveform, spectrogram and aligned five-second windows separately.

## Broad native exploration

The v1.1 native branch reuses the full-window logits; it performs no additional backbone inference. Optional GBIF context is queried only after user selection and filters display without changing model output. See [mapping, evidence and limitations](broad-exploration-v1.1.md).

## Automatic decision layer (v1.2)

`backend/unified.py` consumes existing window outputs and does not call the backbone. It uses discrete membership/agreement decisions and separate within-model margin checks; the recording primary counts accepted window decisions. Historical alert intervals are kept separate from exploratory candidate intervals. The main dashboard uses only the unified result. Model-specific scores and diagnostics live in collapsed Advanced Analysis. Optional GBIF evidence annotates results without changing probability or treating absence of records as absence of a species. See [the frozen policy, evaluation and limitations](unified-v1.2.md).

The deployed focal blend and mathematical scoring are specified in [technical report](technical-report.md). The full-window and two half-window Perch views already existed; native taxonomy exploration and the unified decision reuse their outputs. This is window-level SED, not validated frame-onset localization.
