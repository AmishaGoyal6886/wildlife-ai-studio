# Wildlife AI Studio v1.2.0 — technical report

## Purpose and release boundary

A CPU-deployed bioacoustic analysis platform for assisted identification and temporal exploration of field recordings. The final release freezes model weights, class ordering, thresholds, normalization and the unified decision policy. It adds presentation, licensed examples and reproduction evidence; no training or final-test tuning occurs. This is a college research system, not a validated universal fauna detector or a competition submission.

## Data and learning history

The original MFCC notebook computes 40 MFCC coefficients and first differences; concatenated mean and standard deviation vectors give 160 features. Its saved output is a 35,549 × 160 matrix. The traditional classifier notebook specifies scaled LinearSVC (C=1, balanced classes), optional RBF SVC, and a 300-tree RandomForest. It has no saved execution outputs, so classification scores are unavailable. No executed 320-feature result was recovered. [Notebook hashes and evidence](../evaluation/release-final/baseline-notebook-audit.json) distinguish implementation from verified results.

Later work reused 1,039 validated Perch V2 feature shards. Perch provides a 1,536-dimensional embedding and 14,795 native outputs. The 206-class focal taxonomy maps to 202 native outputs; the 234-class soundscape branch maps to 203. Unmapped classes are not assigned invented native indices. Native taxonomy includes 14,593 species-name labels, four complexes/hybrids and 198 sound events; output membership is not validation of all names or recognition accuracy.

Historical teacher experiments used an embedding MLP and residual MLP with squeeze-excitation gating. The recovered ResMLP-SE training script uses cross-entropy with label smoothing, AdamW, weight decay and a cosine schedule. Angular-margin learning separates normalized class directions. Frozen-backbone probing avoids expensive feature re-extraction. The final independent-window champion uses standardized embeddings, embedding and embedding+native-logit probes, a regularized neural head, an angular head and mapped native fusion. The regularized head has 1,000,546 parameters (1,738 inputs → 512 hidden → 206 outputs), while the angular head has 1,557,120 parameters (1,536 → 768 → 384 plus 206 learned class directions). Both probes are scikit-learn MLPClassifier models with 384 hidden units, alpha=0.03 and the Adam solver. Saved iteration counters are not treated as total historical epochs when incremental or warm-start training was used. Exact fitted module shapes and model parameters are recorded in [model inventory](../evaluation/release-final/model-inventory.json); the inference implementation and model-manifest hashes define the deployed artifact, rather than assuming every earlier architecture is in the final blend.

Model selection used development comparisons; recording groups and duplicate removal were used where supported. The duplicate-cleaned focal audit contains 32,114 windows from 4,269 recordings, but informed historical project decisions and is no longer an untouched future test. Soundscape evaluation used recording-group folds with inner selection/calibration; all 66 source recordings also have historical research exposure. Production ridge fit/reference groups were 52/14 recordings. These qualifications are retained instead of treating historical metrics as new external accuracy.

## Exact deployed processing

Bounded decoding checks size, duration, channels and sample rate. Audio is downmixed, resampled with soxr HQ to 32 kHz, divided into five-second windows and zero-padded at the end. The focal full-window view uses the preserved PCM16-compatible quantization. Each view is peak-normalized to 0.25. The existing silence validity gate is peak magnitude > 1e-5 before normalization.

Each five-second interval uses the existing three Perch views: one full window and two 2.5-second halves padded to five seconds. Full-view embedding/logits serve focal and native exploration jointly. Half-view embeddings/logits serve soundscape scoring. Native exploration and unified decisions introduce **no extra backbone passes**; this does not mean the original system has only one Perch view per interval.

For focal scores, let E be the embedding probe, H the hybrid embedding/native probe, R the regularized neural softmax, and A the angular neural softmax. The saved champion uses I = 0.5E + 0.5H; P = 0.75(0.5I + 0.5R) + 0.25A. For mapped species, final P_j = 0.6P_j + 0.4 M softmax(z/T)_j with T=1 and M equal to the pre-fusion probability mass on mapped species. Unmapped scores remain unchanged. These are within-task learned score combinations, distinct from the unified decision layer. The historical specialist primary uses the mean focal score across windows and its existing 0.5 gate; this is not simultaneous-species inference.

The soundscape head is a multi-output ridge regressor (alpha=1000) on standardized half-window embeddings. Training repeats each five-second weak multi-label target for its two half views; there are no independent half-window onset labels. Production uses max pooling, mapped native weight 0.5, adjacent-window smoothing of 0.15, and 161 reference rows. It pools the two frame predictions, blends mapped native sigmoid values using the saved configuration, optionally smooths neighboring five-second windows, and applies a class-specific empirical CDF from saved reference scores. Each class is tested independently against its unchanged threshold. Fifteen classes have enabled thresholds; 219 remain exploratory. These percentiles describe a reference score distribution, not calibrated probabilities of animal presence. The release has window-level SED, not a strongly supervised frame-onset detector.

## Unified decision algorithm

1. Reuse full-window native outputs and focal predictions; silence gives no candidates.
2. If the highest-ranked native sound-event context is in the frozen speech/weather/mechanical list, withhold the window primary. Sound-event ranking is not directly compared with species score magnitude.
3. Inside the focal taxonomy, require the same native and focal leader, native top-two logit margin ≥1, and focal top-two score margin ≥0.2.
4. Outside the focal taxonomy, require the native margin and native first choice in at least two windows; label accepted suggestions tentative. A forced focal alternative cannot disprove an out-of-taxonomy species.
5. Count accepted window primary decisions for the recording. Ties abstain. Preserve all historical soundscape alerts, mark conflicting/noise-context alerts for review, merge candidates by scientific name and retain separate candidate and alert intervals.

The three score scales are never directly averaged by this decision layer. Embedding-distance diagnostics did not justify a new rejection threshold. Agreement is correlated because the heads share Perch. Country context only annotates GBIF occurrence evidence. The policy was chosen on 13 development items and frozen before its reserved and challenge tests. This limited procedure is not a validated universal OOD detector.

## Metrics and comparisons

Accuracy = correct top-one predictions / labeled examples. Top-k accuracy = fraction whose true label occurs in the k returned ranks. Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN); macro F1 averages per-class F1, while micro metrics pool counts. A wrong primary species contributes FP and FN; an abstention on a positive contributes FN. Identification precision conditions on accepted predictions, so high precision with low coverage can conceal misses. Coverage = accepted primary decisions / all scored files; abstention = 1 − coverage.

Binary class AUC is the probability that a random positive is ranked above a random negative (half credit for ties). Macro ROC-AUC averages over classes having positives and negatives. Pooled AUC combines held-out scores across folds; mean-fold AUC averages fold AUCs and is not interchangeable. Neither is classification accuracy or threshold precision. Empirical calibration percentile F_c(s) = count(reference scores ≤ s)/N_c. Temporal scores are window activity estimates, not exact call boundaries.

| Historical research measure | Result | Scope |
|---|---:|---|
| Duplicate-cleaned independent five-second accuracy | 76.054% | 32,114 windows / 4,269 recordings |
| Same focal audit macro F1 | 0.64531 | 206 focal classes |
| Recording-aware accuracy | 93.153% | Window-weighted, uses recording context |
| Recording-level accuracy | 91.052% | One prediction per recording |
| Calibrated pooled soundscape macro ROC-AUC | 0.87190 | 739 intervals / 66 recordings / 75 evaluable species |
| Mean-fold raw soundscape macro ROC-AUC | 0.88675 | Different aggregation from pooled AUC |

The later 43-file HTTPS stress test is separate: 40 valid recordings and three malformed files. On eight newly sourced exact-label positives, unified identification matched 6/8 (75%; top three also 6/8). It abstained on 11/11 new negative-designated clips. On the 19-file positive+negative subset, accepted-ID precision was 6/6, recall 6/8, micro F1 0.857, coverage 6/19 and abstention 13/19. Only one of eight positives is in the focal taxonomy, so the specialist's 1/8 is mainly a coverage limitation. Native species rank one also matches 6/8 but suggests species on all 11 nominal negatives; it is an unthresholded exploratory comparator, not a validated native-only detector. Perch pretraining overlap and exhaustive background labels are unknown. [Full comparison and every failure](../evaluation/final-stress-v1.2/REPORT.md).

## Rejected experiments and scientific limits

Recovered RegNetY scored 59.77% versus the base 68.05% on its separate 266-window verification slice; development blend weight was zero. Hard-negative/prototype/confidence-weighted/augmentation work did not supersede the independent champion: a retained Phase 3 focal trial scored 74.80% versus 76.054%, and recording-aware 91.63% versus 93.153%. Do not compare these as a randomized ablation without the corresponding protocol. Later specialists/genus/weak-label trials and attention SED were investigated but not promoted without development evidence. The progressive Noisy Student trial used roughly 969–1,027 selected pseudo-views per fold; student-minus-teacher development AUC averaged −0.06384, so no second iteration or scale-up was justified. Full distillation and large backbone retraining were not repeated. No published winner checkpoint is part of the deployed ensemble. [Saved experimental evidence](showcase/research.json).

Failures remain: Common Myna and field cricket missed; native cicada confusion can override a correct specialist through abstention; French pond retains a suspect Paraguayan frog alert; a new three-target mixture retrieves only one target in the top three. Peafowl is now correctly suggested on the known clip but remains tentative. A known five-species frog interval yields four matching historical alerts and misses one; that is a development demonstration, not independent precision validation.

## Engineering and reproducibility

React/TypeScript renders a single automatic analysis flow. FastAPI uses one persistent CPU worker, bounded uploads and temporary storage. Concurrent requests receive a recoverable 429. FFmpeg fallback provides broad format decoding and WAV playback; no audio is sent to GBIF. Docker binds local port 7861 to loopback, limits memory to 3 GiB and drops root privileges. The private model bundle and separately retrieved, hash-pinned Perch ONNX remain out of public source. Native probabilities are not exposed as calibrated confidence.

Backend dependencies and frontend lockfile are pinned; Docker OS package mirrors are not a cryptographically frozen snapshot. Thus clean rebuilds are reproducible by declared versions and asset hashes, not guaranteed bit-for-bit identical container images. Startup, restart and recovery commands are in [local setup](local-setup.md). Verification evidence separates legacy full-format checks, the frozen 43-case test, and the final bounded release smoke checks. The temporary Cloudflare tunnel depends on the owner's PC and can change address; the shareable recorded demo does not.

## Conclusion

A complete, reproducible assisted bioacoustic workflow with honest abstention and transparent evidence. Suitable for a college presentation and engineering portfolio. Not established as an autonomous biodiversity census, clinical/safety instrument or broadly calibrated species recognizer. Models and policy are frozen; remaining generalization limitations are documented rather than tuned away on the final tests.
