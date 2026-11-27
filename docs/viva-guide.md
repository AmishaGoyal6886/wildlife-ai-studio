# Viva preparation — Wildlife AI Studio

**60-second explanation:** I built an end-to-end bioacoustic dashboard around recovered Perch V2 features and task-specific heads. It accepts audio/video, scores independent windows and simultaneous species, combines model evidence without mixing incompatible score scales, and exposes playback, temporal scores and exports. I separated historical research benchmarks from an external browser stress test, documented failures, and packaged a reproducible CPU Docker deployment.

| Likely question | Defensible answer |
|---|---|
| What is your contribution versus Perch? | Perch is third-party pretrained representation learning. Our work covers feature/head reuse, focal/soundscape ensembles, evaluation audits, conservative decision rules, deployment and the interactive workflow. We did not train Perch. |
| Why 160 features? | 40 MFCCs × mean/std for coefficients and first differences. Extraction is verified; the retained classifier notebook has no saved metric. No 320-feature score is asserted. |
| Why not quote 93.153% as general accuracy? | It is recording-aware accuracy with context on a historical population. Independent-window accuracy is 76.054%; external unified recognition was 6/8 exact-label new recordings, a much smaller and different test. |
| How are multiple animals handled? | Independent class scores and thresholds from the multi-label soundscape head, plus exploratory native candidates. A softmax dominant-species summary is not used as the multi-species detector. |
| What does 0.87190 mean? | Calibrated pooled macro ROC-AUC on 75 evaluable classes. It measures ranking, not 87.19% accuracy or precision of deployed alerts. |
| Is a percentile a probability? | No. It is the score's rank in a stored class reference distribution. |
| Does model agreement prove a species? | No. Both branches share the same Perch representation, so errors are correlated. |
| Why abstain? | To avoid forced IDs when evidence conflicts, margins are small, or sound context is non-wildlife. This sacrifices recall; the known cicada and tailorbird illustrate the cost. |
| How was leakage addressed? | Recording-group splits, duplicate exclusions, frozen development-selected rules and separate final records where available. Historical exposure and unknown Perch pretraining overlap remain explicitly disclosed. |
| Is it true temporal SED? | It provides five-second activity with padded half-window evidence. It does not validate exact onset/offset or continuous frame-level detection. |
| Why not RegNetY or more Noisy Student? | Development evidence did not support promotion. RegNetY's selected weight was zero; progressive student learning reduced development AUC. More compute was not justified. |
| What is wrong today? | Insect recognition, Myna, unfamiliar habitats and mixtures remain unreliable. The French pond has a suspect retained frog alert. Zero observed noise alerts in a small convenience set is not a guarantee. |
| Is it permanently hosted? | No. The current HTTPS endpoint is a password-protected temporary tunnel to local Docker. A public recorded demo works independently. |
| Can someone reproduce it? | Authorized users can obtain the private model bundle, retrieve the hash-pinned backbone and run Docker. Public source or video does not grant access to restricted data/models. |

**Five-minute live demonstration:** open species search → load Nightjar → Analyze → explain tentative primary → select timeline/playback/spectrogram → export JSON and CSV → load chorus to show uncertainty rather than claiming all callers → load silence/test tone → show Advanced Analysis and the external failure table. The private annotated frog example can show simultaneous alerts when presenting from the authorized local machine; do not redistribute its audio.

**Bring to the presentation:** [technical report](technical-report.md), [architecture](architecture.md), [43-case table](../evaluation/final-stress-v1.2/ALL_CASES.md), [metrics](../evaluation/final-stress-v1.2/metrics.json), [startup](local-setup.md), and the recorded demo in case the tunnel is offline.
