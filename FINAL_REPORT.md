# Final release assessment — v1.2.0

Current documents: [technical report](docs/technical-report.md), [final stress test and failures](evaluation/final-stress-v1.2/REPORT.md), [release verification](evaluation/release-final/README.md), [startup and restart](docs/local-setup.md). Models, thresholds and the unified policy are frozen.

The archival sections below describe older versions and are not the current format/hosting or licensing specification. The pinned Perch conversion has verified Apache-2.0 provenance as documented in the current README; historical “unknown license” text below records an earlier investigation state.

---

# Wildlife AI V3 product release report

## Version 1.0.3

The production Docker build completed with 4/4 backend tests and 3/3 frontend tests passing. Edge verified MP3, single-species WAV, overlapping calls, silence and malformed audio through the authenticated HTTPS dashboard. The three non-silent cases exercised actual model inference. Valid cases exercised spectrogram rendering, timeline playback and both exports. [HTTPS browser evidence](demo/v1.0.3-https.json)

At a 375-pixel viewport the analyzer and results fit without horizontal page overflow. Pressing Enter on a species alert played the corresponding window, and reduced-motion mode disabled the window transition. The recorded demo and screenshots come from the running v1.0.3 container. No new training or threshold selection was performed.

## Version 1.0.2

Docker and Edge completed real upload, inference, timeline playback, spectrogram and CSV/JSON export checks for WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4 and WEBM. Both video samples contained a video track and an audio track. Audio duration and time windows reflect the decoded samples, including codec padding. See the [format test evidence](demo/v1.0.2-local.json).

Through the password-protected Cloudflare HTTPS endpoint, the MP3 and WAV both returned Guyalna cuta (ID 1161364). The overlap returned four matching alerts for five annotated species. Silence returned no primary or alerts. Malformed audio returned 422. Duration over 120 seconds and video without audio also returned 422 in the local Docker tests. The existing four API tests passed. The HTTPS gateway returned 401 without viewer credentials, and the tested model file paths returned 404. See the [HTTPS evidence](demo/v1.0.2-https.json) and [hosting and licensing review](docs/hosting-v1.0.2.md).

The models, class order, and alert thresholds are the v1.0.1 artifacts. These release checks used development examples to verify software behavior. The research metrics below come from earlier evaluations.

## Archived v1.0.1 report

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

The Windows CPU-only Python runtime was verified with the recovered production bundle and the exact Torch 2.11.0 CPU pin. The live local browser UI was exercised with a labeled single-species recording, a real overlapping soundscape, silence and malformed audio. The single-species primary prediction matched the recording label (Guyalna cuta, class 1161364); four of five annotated overlapping-soundscape labels appeared among alerts; silence produced no primary or alert; malformed audio returned HTTP 422 with a decode message. Playback, timeline navigation, spectrogram/waveform, and CSV/JSON exports were checked. After restarting the API process, the single-species result was identical. The 20-second demo walkthrough is rendered from these verified UI outputs; it is a designed results walkthrough, not a raw screen capture. Evidence and exports are in `demo/local-browser-verification.json`, `demo/local-restart-verification.json` and `demo/browser-*`.

## Release status

The authenticated deployment attempt was rejected by Hugging Face with HTTP 402: “Static Spaces are free for everyone, but hosting Gradio and Docker Spaces on free cpu-basic requires a PRO subscription.” No Space was created and no model files were uploaded. No paid compute or subscription was purchased.

The local Dockerfile now pins Torch 2.11.0 CPU, matching the verified Kaggle inference runtime. Docker Engine in Ubuntu on WSL 2 built image `wildlife-ai-studio:1.0.1` (`sha256:0ee077053295f8cd6e1afd5fc489b216c63c6db4e51e1b7c15b91764464ac358`). All four upload cases passed on the running container. After a Docker restart, the single-species prediction and all five-second outputs matched the pre-restart Docker result. See [container browser checks](demo/docker-browser-verification.json) and [restart evidence](demo/docker-restart-verification.json). The [live dashboard recording](demo/live-dashboard.mp4) shows the Windows browser workflow using permitted synthetic audio. The CPU-only Python launch path is documented and was verified against live uploads. The package includes the application source, final inference notebook, reusable inference entry point, threshold audit, model manifest, private model heads, saved API outputs and permitted synthetic audio. The unknown-license Perch conversion is retrieved by checksum and omitted from the portable archive.
