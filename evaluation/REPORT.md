# Alert threshold evaluation

The production dashboard scores 234 soundscape classes and enables alerts for the same 15 species as the previous release. The other 219 remain exploratory. All 234 saved thresholds reproduced exactly from the archived reference and historical selection rule.

## What was checked

The official interval table contains 1,478 rows, including one exact duplicate of each annotation. After deduplication, all 739 recording/start keys, five-second durations and label sets matched the cached targets. Archived out-of-fold predictions matched the timestamps, recording IDs, target matrix and class order. The stored production class order and taxonomy matched. The saved pooled calibrated macro ROC-AUC reproduced as **0.87189948** across 75 classes with both positive and negative windows. Calibration transforms raw class scores into empirical percentiles. A percentile of 0.95 places a window in the top tail of its class reference distribution; it does not assign a 95% probability of presence.

All 66 labeled recordings had previous research exposure. In particular, the production ridge used 52, and the remaining 14 provided its percentile reference and threshold-selection evidence. There is **no independent estimate of alert precision for those exact 15 production thresholds**.

## Single frozen policy replay

We fit one replica of the existing ridge on 28 recordings, built its percentile reference on eight more, and selected thresholds on 16 further development recordings. Two policies were frozen to CSV before assessment on the final 14 recordings (138 annotated windows with 567 positive class-window pairs). No recording or byte-identical cached embedding view crossed partitions. Earlier architecture choices used this corpus, site/date grouping was not enforced and pretraining overlap is unknown. This replay tests the threshold procedure under a recording split. Its thresholds belong to the replica.

The historical policy required empirical precision of 0.50. The candidate required 0.80, at least three positive and three wholly negative development recordings per candidate species, five alert windows, and true alerts in two distinct recordings. It maximized recall among eligible cutoffs. See the frozen protocol for tie-breaking and search bounds.

| Held-out result | Historical rule replay | Precision rule replay |
|---|---:|---:|
| Eligible species | 10 | 8 |
| Species triggering alerts | 9 | 8 |
| Micro precision (95% interval) | 0.811 (0.560–1.000) | 0.902 (0.791–0.984) |
| Micro recall across all classes (95% interval) | 0.189 (0.104–0.285) | 0.277 (0.114–0.460) |
| Micro F1 (95% interval) | 0.306 (0.178–0.433) | 0.424 (0.201–0.615) |
| True / false class-window alerts | 107 / 25 | 157 / 17 |
| Missed positive class-windows | 460 | 410 |
| Windows without alerts | 41 / 138 | 60 / 138 |

The candidate concentrated alerts on fewer species. Its lower precision interval bound also fell below 0.80. A new production threshold set was not justified. A fresh annotated recording set is needed to evaluate an expansion while preserving the deployed classifier and calibration.

Intervals resample whole assessment recordings with replacement 2,000 times. They describe between-recording sampling uncertainty conditional on this fit and split. Undefined denominators are blank in per_class.csv. A false alert is one species/window absent from that window's reference labels. Adjacent alerts may describe one call. A no-alert window can contain real species.

## Reproduction

From the private project workspace with archived Phase 2/3 and final artifacts available, run:

```sh
python evaluate_alerts.py --artifacts /path/to/WildlifeAI_V3 --annotations /path/to/train_soundscapes_labels.csv --out ./replay
```

The replay took CPU resources only. The script checks the archived production reference to absolute tolerance 0.000002 and verifies annotation alignment. The archived scikit-learn estimator was created with scikit-learn 1.6.1. This replay ran on 1.9.1. The identical historical threshold choices, reference check and recalculated historical AUC support this readback. The model bundle used by the application was unchanged.
