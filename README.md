---
title: Wildlife AI Studio
emoji: 🐦
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
---
# Wildlife AI Studio

![Wildlife AI Studio, a toucan over a forest canopy and an animated five-second waveform](docs/showcase/forest.svg)

**Explore wildlife audio, with uncertainty in view.** Choose broad native Perch exploration or the preserved specialized research models. Inspect ranked candidates, sound context and a five-second activity timeline. Broad candidates are hypotheses, not validated detections; unfamiliar species can still fool both modes.

[**Watch the recorded demo**](https://github.com/Tarang06go/Tarang06go/blob/main/wildlife-ai-studio/dashboard.mp4) · [Temporary HTTPS dashboard](https://hunt-cabinet-roads-incomplete.trycloudflare.com) · [Download v1.1.0](https://github.com/Tarang06go/wildlife-ai-studio/releases/tag/v1.1.0)

![Python](https://img.shields.io/badge/Python-3.12-214a38) ![Perch](https://img.shields.io/badge/Perch-V2-49644c) ![ONNX Runtime](https://img.shields.io/badge/ONNX_Runtime-CPU-334c44) ![FastAPI](https://img.shields.io/badge/FastAPI-inference-36715f) ![React](https://img.shields.io/badge/React-TypeScript-405a52) ![Docker](https://img.shields.io/badge/Docker-Linux-6a6247)

## Native exploration in v1.1.0

**14,597 named taxa + 198 sound events**, with verified index mappings, species search, per-window candidates, uncertainty diagnostics and optional GBIF country-occurrence context. The native branch reuses existing Perch outputs, and changing modes does not rerun inference. Native logits are not probabilities. Country filtering is disclosed and reversible.

Two external named-species probes produced 8/8 matching native window top candidates versus 3/8 specialized top predictions; these are eight correlated windows from two recordings, not a general accuracy estimate. Animal candidates still appeared on speech, traffic and weather. No OOD rejection rule was validated or enabled. The historical models, thresholds and metrics are unchanged. [Evaluation, before/after results and limitations](docs/broad-exploration-v1.1.md) · [v1.0.2 rollback](https://github.com/Tarang06go/wildlife-ai-studio/releases/tag/v1.0.2).

## From recording to result

[![Real dashboard recording showing upload, species identification, overlapping alerts and timeline playback](docs/showcase/dashboard.webp)](docs/showcase/dashboard.mp4)

The first development clip returns *Guyalna cuta*. In the second, the soundscape head flags Lesser Snouted Tree Frog, Chaco Tree Frog, Dwarf Tree Frog and Paraguayan Swimming Frog in the same window. All four alerts match the annotations. A fifth annotated species was missed. The silent recording shows both real inference requests and playback controls. Source audio stays private.

| Single-species recording | Overlapping calls |
| --- | --- |
| ![The focal result identifies Guyalna cuta](docs/showcase/single.png) | ![Four frog species alerted in one interval](docs/showcase/overlap.png) |

## Measurements

![Independent accuracy 76.054 percent, focal macro F1 0.64531, soundscape macro ROC-AUC 0.87190, warm five-second CPU inference 0.74 seconds](docs/showcase/benchmarks.svg)

| Task | Metric | Evaluation unit |
| --- | ---: | --- |
| Independent focal prediction | **76.054%** top-one accuracy | 32,114 five-second windows from 4,269 recordings after duplicate exclusions |
| Independent focal prediction | **0.64531** macro F1 | Class-averaged F1 on the same focal audit |
| Recording-aware focal prediction | **93.153%** accuracy | Window-weighted prediction with access to the recording |
| Recording-level focal prediction | **91.052%** accuracy | One prediction per recording |
| Multi-label soundscapes | **0.87190** calibrated pooled macro ROC-AUC | 739 labeled intervals across 66 recordings and 75 evaluable species |
| Multi-label soundscapes | **0.88675** mean-fold raw macro ROC-AUC | Raw scores averaged across recording-group folds |

The model load took **8.69 s** on Kaggle CPU. A warm five-second request took **0.74 s**, a warm 60-second request **6.90 s**, and the process peaked at **1,251 MiB RSS**. These measurements include decoding and response serialization in the test client. Browser and tunnel latency vary. [Timing evidence](demo/verification.json) · [Focal audit](docs/showcase/focal-audit.json)

### What the scores cover

The 206-class focal head ranks the dominant species. The soundscape head scores **234 classes**, including **15** with evidence for automatic alerts and **219** exploratory candidates. Soundscape scores are reference percentiles. A high AUC measures ranking and does not establish precision at a chosen threshold. All 66 soundscape recordings had historical research exposure, and the focal audit informed earlier decisions. These are historical project evaluations. [Threshold evidence](evaluation/REPORT.md) · [Evaluation limits](FINAL_REPORT.md)

## How the system works

```mermaid
flowchart TD
    Audio["Audio or video upload"] --> Decode["FastAPI · bounded decode · mono 32 kHz"]
    Decode --> Perch["Perch V2 ONNX · persistent CPU worker"]
    Perch --> Native["14,795 native outputs · exploratory taxa + sound context"]
    Native --> UI
    Perch --> Focal["Five-second features · probes + neural heads"]
    Perch --> Scape["Overlapping views · native Perch scores + ridge SED"]
    Focal --> Top["206 focal classes · window and recording rankings"]
    Scape --> Cal["234 class percentiles · 15 eligible alerts"]
    Top --> UI["Interactive timeline · playback · CSV / JSON"]
    Cal --> UI
```

## The ML journey

| Stage | Engineering decision |
| --- | --- |
| 160-feature baseline | Summarized 40 MFCCs and their first differences using mean and standard deviation. The extraction notebook records a 35,549 × 160 matrix. Traditional classifiers included linear SVM and random forest. |
| 320-feature experiments | The project also explored a wider handcrafted representation. The retained Stage 1 notebooks verify the 160-feature pipeline. No comparable preserved 320-feature score was available for this release. |
| Perch V2 | Reused 1,039 cached feature shards to train lightweight heads. Native Perch predictions mapped to 202 of the 206 focal species. |
| Neural ensembles | Compared angular-margin and ResMLP-SE heads with probe predictions and native scores. Window and whole-recording aggregation were evaluated separately. |
| Knowledge distillation | Recovered and fine-tuned a distilled RegNetY student. Development selection assigned it zero blend weight. The independent verification slice contained 266 windows and is a different population from the locked focal audit. |
| Multi-label soundscapes | Overlapping windows, temporal scoring and classwise calibration supported simultaneous detections. Attention and a later teacher-agreement pseudo-label trial were investigated. The saved Phase 3 soundscape model retained the strongest supported result. |
| Deployment | A persistent CPU worker serves checked model assets through FastAPI. The React client plays the decoded WAV, displays the spectrogram and exports timestamped scores. Docker keeps the runtime reproducible. |

[Selected experimental evidence](docs/showcase/research.json) · [Inference notebook](notebooks/WildlifeAI.ipynb) · [Kaggle implementation](https://www.kaggle.com/code/tarang02agrawal/wildlifeai-college-audio-recognition)

## Quick start

Extract the [private portable release](https://github.com/Tarang06go/wildlife-ai-studio/releases/tag/v1.1.0). With Docker, Python 3.11+ and authenticated Kaggle CLI available, run these commands from the extracted directory:

```sh
python tools/prepare.py
docker compose up --build
```

Open [localhost:7861](http://127.0.0.1:7861). Preparation verifies the Perch backbone, model heads, label order and thresholds. To reuse a downloaded backbone, pass `--onnx /path/to/perch_v2.onnx`. A source checkout requires access to the private project artifacts. [Windows setup and dependencies](docs/local-setup.md)

**Inputs:** WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4, WEBM, MPEG and MPG. The first audio track is analyzed. Limits are 120 seconds and 64 MiB. [Format verification](demo/v1.0.2-local.json) · [v1.0.3 HTTPS checks](demo/v1.0.3-https.json)

**Hosting:** The password-protected HTTPS demo uses a temporary Cloudflare Tunnel. It requires the owner’s PC, Docker and connector to stay online. Restarting the connector can change the address. The public recorded demo works independently of the tunnel.

## Attribution and privacy

Tarang and Amisha’s research supplied the trained heads, private Perch features and calibration. Google Research developed Perch V2. The ONNX file matches the [Apache-2.0 conversion](https://huggingface.co/justinchuby/Perch-onnx/tree/da88bf8c37c0b3068fc706fe509f633b9fbd28c1) byte for byte. BirdCLEF+ 2026 supplied taxonomy and annotations. The release retrieves the backbone separately. Private training audio and feature shards stay outside the portable archive. The illustrated banner is original project artwork.

[Model manifest](model-manifest.json) · [License notice](docs/Perch-LICENSE.txt) · [Résumé and portfolio copy](docs/portfolio.md)
