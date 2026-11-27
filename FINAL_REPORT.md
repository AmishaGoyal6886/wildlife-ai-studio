# Wildlife AI V3 product release report

Version: 1.0.0

## Preserved research benchmarks

| Result | Value | Unit |
| --- | ---: | --- |
| Independent five-second top-one accuracy | 76.054% | Individual focal audio window |
| Recording-aware accuracy | 93.153% | Window-weighted recording prediction |
| Recording-level accuracy | 91.052% | One prediction per focal recording |
| Calibrated pooled soundscape macro ROC-AUC | 0.87190 | 739 annotated intervals, 66 recordings, 75 evaluable species |
| Soundscape mean-fold raw macro ROC-AUC | 0.88675 | Recording-group validation folds |

The product release reuses the existing frozen models. It does not change or retune the reported champions.

## Alert coverage and evaluation limits

The dashboard scores 234 soundscape classes. It enables automatic alerts for the existing 15 production classes. The other 219 are shown as exploratory candidates. All 66 annotated soundscapes had previous research exposure, including the 52 recordings used to fit the original ridge and the remaining 14 used for percentile reference and threshold-selection evidence. Therefore the historical 0.87190 AUC is not presented as a fresh independent estimate, and exact production-threshold precision has no independent estimate.

A frozen threshold-procedure replay used separate recording groups for model fit, percentile reference, threshold selection and held-out assessment. On its 14-recording final group, the historical policy replay had precision 0.811, recall 0.189, F1 0.306 and 25 false class-window alerts. A stricter precision-target policy replay had precision 0.902, recall 0.277, F1 0.424 and 17 false class-window alerts. Its lower confidence bound did not reach the 0.80 precision target, and supported alert coverage fell from 10 classes to 8. This was a procedure replay on historically exposed data, not an independent test. No threshold change was promoted.

See [evaluation/REPORT.md](evaluation/REPORT.md), [evaluation/protocol.json](evaluation/protocol.json) and [evaluation/per_class.csv](evaluation/per_class.csv) for alignment, class-level results and uncertainty details.

## Application scope

The dashboard supports WAV, OGG and FLAC uploads up to 120 seconds and 64 MiB. It reports the main focal prediction or an uncertain result, independent five-second focal predictions, a separately computed multi-label soundscape timeline, ranked alternatives, audio playback, waveform, spectrogram and JSON/CSV downloads. Scores are not probabilities. Timeline detections indicate predicted five-second window activity, not verified call onset and offset.

The third-party Perch V2 ONNX conversion is pinned to a Kaggle dataset version and SHA-256 digest in [model-manifest.json](model-manifest.json). Its source metadata lists the license as unknown, so the portable release does not redistribute that ONNX file. The app does not bundle BirdCLEF source recordings or feature shards.

## Verification

Frontend checks: `npm test` passed 3/3 tests. `npm run build` completed successfully. Responsive dashboard and empty-state screenshots are saved in `demo/`.

The private Kaggle CPU verification notebook, version 3, completed with all 4 backend tests passing. It exercises multipart upload, WAV/OGG/FLAC decoding, stereo resampling, invalid inputs, silence, overlapping soundscape labels, single-species audio, determinism, score parity, runtime and peak memory. The overlapping 5-second example had five reference labels; four were returned as alerts and each matched a reference label. The focal example returned Rufous Gnateater with a model score of 0.9528; its five ranked raw scores matched the saved reference to within 2e-9. On a 60-second real soundscape, all 2,808 outputs (12 windows × 234 classes) matched the saved reference exactly.

Measured on Kaggle CPU (Xeon 2.20 GHz): model load 8.69 seconds, first five-second request 0.96 seconds, warm five-second request 0.74 seconds, warm 60-second soundscape request 6.90 seconds, and peak process RSS 1,251.3 MiB. The verification used CPU only. Detailed versions, timings, input scopes and result summaries are in [demo/verification.json](demo/verification.json). Full predictions are saved in [demo/focal-five-second.json](demo/focal-five-second.json), [demo/overlapping-five-second.json](demo/overlapping-five-second.json) and [demo/soundscape-60s.json](demo/soundscape-60s.json). The examples are project development recordings with prior research exposure; these are software and parity checks, not independent accuracy estimates.

## Release status

This package includes the application source, final inference notebook, reusable inference entry point, threshold audit, model manifest, reproducible local setup, and permitted synthetic demo audio. A live HTTPS deployment requires a Hugging Face account token with Space write permission and account access to CPU-basic Spaces. The deployment is intended to be private because the source heads and project artifacts are private; the unknown-license Perch conversion is not included in the portable release archive. Live hosting and a real upload through that live UI remain unverified.
