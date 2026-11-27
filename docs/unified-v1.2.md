# Unified recognition — v1.2.0

One upload and one Analyze button now produce the automatic decision. No user selects a model or compares score scales. The main view presents a suggested species or abstention, historical multi-label alerts, ranked exploratory alternatives, temporal evidence, playback and spectrogram. Original model outputs remain in **Advanced Analysis** and in exports.

## Decision policy and score integrity

Both existing specialist heads and all 14,795 native Perch outputs share the **unchanged backbone passes**. Native scores, specialist scores and calibrated reference percentiles are never directly compared or averaged. The new layer uses discrete evidence:

1. The existing digital-silence gate yields no candidates.
2. Speech, weather or mechanical sound context withholds the primary species suggestion. This context comes from the highest-ranked native sound-event output, not a comparison between its score and a specialist score.
3. For species within the focal taxonomy, the native and specialist first choices must agree; their **separate** score margins must meet the frozen checks.
4. Outside the focal taxonomy, a forced specialist alternative is not treated as contradictory evidence. Native rank separation and first-choice repetition in at least two windows are required; resulting identification is labeled **tentative**.
5. Recording summaries count accepted window decisions. Ties abstain rather than forcing one primary species. Brief species evidence remains available in individual windows and alternatives.

The development-selected margin checks are native top-two raw-logit gap ≥1 and specialist top-two ensemble-score gap ≥0.2. Their units are distinct. Nine small combinations were compared using development outputs only, minimizing erroneous accepted IDs and then maximizing correct accepted IDs. The policy and its SHA-256 were frozen before final/challenge scoring. No weights or historical class thresholds changed.

This is a **limited-data conservative suggestion policy**, not a calibrated universal OOD detector. Agreement is correlated because the models share Perch. The policy abstained on three of six labeled wildlife development recordings, including a previously correct Guyalna cuta clip. It trades coverage for caution. Embedding distances are retained as diagnostics; the failed distance rejection experiment was not repeated.

Candidates and alerts are deduplicated by verified scientific-name mapping. Every original historical alert remains available. Alerts without native corroboration or occurring in noise context are marked **review required**, never quietly upgraded to confirmed detections. Candidate intervals and threshold-crossing intervals are stored separately. Alternative ordering uses evidence tiers, repetition and within-model ranks, not mixed-scale scores.

Optional country context queries exact GBIF species matches and recorded occurrences. It annotates the evidence without changing identification confidence, excluding species, or treating missing records as absence. No geographic decision threshold has been validated. Only candidate names and country are sent to GBIF; audio remains on the inference server.

## Separate development and evaluation

All v1.1 recordings, including its former final probes, are considered development-exposed for v1.2. Cached results were reused. New development material was limited to one tailorbird recording and raw-output replay of existing project examples. The 13 development items include six labeled wildlife clips, six negative/silence clips and one previously exposed overlap without a complete target set in this protocol. No locked focal audit or historical soundscape corpus was used to tune the new policy.

Final data consisted of **15 evaluation files**: four source-labeled species recordings, ten noise/speech files and synthetic silence. Two wind files are takes from the same Freesound source; they are not independent observations. Two additional synthetic mixtures reuse the final source files and are reported separately. Source-recording identities and hashes are in the [frozen manifest](../evaluation/unified-v1.2/protocol.json); [selection evidence](../evaluation/unified-v1.2/selection.json) records that final and challenge predictions were unseen during rule selection.

This is a convenience smoke-test set, not a representative accuracy audit. Labels describe the source recording, not every five-second window or every background caller. Public recordings may overlap Perch pretraining; independence from pretraining is unverified. No confidence interval or population improvement is claimed from this small sample.

## Primary decision comparison

For this comparison only, the native-only baseline's top candidate is interpreted as a species ID. v1.1 correctly displayed those candidates as exploratory; this table does not retroactively describe them as validated alerts. The specialist baseline retains its existing primary-score gate. Metrics use recording-level target labels and nominal non-wildlife event labels.

| Measure on the 15 evaluation files | Specialized only | Native top candidate | Unified decision |
| --- | ---: | ---: | ---: |
| Correct target on four species files | 3/4 | 4/4 | 4/4 |
| Erroneous IDs on ten noise/speech files | 0/10 | 10/10 | 0/10 |
| Silence: no ID | 1/1 | 1/1 | 1/1 |
| Exact record decision match, including rejection | 14/15 | 5/15 | 15/15 |
| Species-identification precision | 1.000 | 0.286 | 1.000 |
| Species-identification recall | 0.750 | 1.000 | 1.000 |
| Species-identification F1 | 0.857 | 0.444 | 1.000 |
| Decision coverage | 3/15 (20.0%) | 14/15 (93.3%) | 4/15 (26.7%) |
| Abstention coverage | 12/15 (80.0%) | 1/15 (6.7%) | 11/15 (73.3%) |

Precision counts correct species IDs over all non-abstained IDs; recall counts correctly identified positive files over all positive files. Wrong species incur both FP and FN. These are micro identification metrics, not macro F1 on the 206-class audit. Negative labels are based on corpus event annotation rather than exhaustive listening. **Perfect matches on four positive files do not establish general wildlife accuracy.**

Existing historical soundscape thresholds produced zero alert windows on these negative-designated files; the unified system retains that result. False primary identifications and historical threshold false alerts are separate measurements. There is no new ROC-AUC claim. [Full comparison and decisions](../evaluation/unified-v1.2/final-evaluation.json).

## Multi-species and reported failures

In a House Sparrow + Common Blackbird mixture, specialized/native/unified top-five target retrieval was **1/2, 2/2, 2/2**. In a Scinax nasicus + Rufous Gnateater mixture it was **2/2, 1/2, 2/2**. These are deterministic ten-second mixtures of source-labeled recordings, not independent natural soundscapes. Exhaustive labels for incidental background species are unavailable, so candidate precision/recall/F1 as real multi-label detections is not asserted.

The actual reported files were recovered from Downloads and tested only after freezing the policy:

| Challenge | Preserved specialist behavior | Automatic result and limit |
| --- | --- | --- |
| Indian Peafowl | Collared Forest-Falcon primary | **Indian Peafowl**, tentative; accepted in 3/4 windows. Matches the source label. |
| Fontainebleau forest | No primary/alerts | **Abstains**; exploratory alternatives include Eurasian Wren. No exhaustive species annotation. |
| Dordogne pond | Paraguayan Swimming Frog historical alert | Tentative **Pelophylax perezi** suggestion; the old frog alert remains visible with **review required**. Neither species identity is independently verified here. |
| Simulated chorus, four-second excerpt | No primary/alerts | **Abstains on a single primary**; top candidates include Strix aluco, Hyla arborea, Alytes obstetricans, Fringilla coelebs and Bicolorana bicolor. These names occur in the original source's 15-species list, but that list describes a longer chorus; it cannot establish recall for this excerpt. |

These cases are diagnostics, not added to the held-out comparison. There was no retuning after seeing them. [Challenge outputs](../evaluation/unified-v1.2/challenge-evaluation.json).

Sources: [Indian Peafowl](https://commons.wikimedia.org/wiki/File:Indian_Peafowl.ogg), [French forest](https://commons.wikimedia.org/wiki/File:Birds_forest.ogg), [Dordogne pond](https://commons.wikimedia.org/wiki/File:Nature_sounds_ambience_in_a_Dordogne_pond.ogg), [simulated chorus and original paper attribution](https://commons.wikimedia.org/wiki/File:Rapid-Acoustic-Survey-for-Biodiversity-Appraisal-pone.0004065.s013.ogg). Their audio is not redistributed. ESC-50 metadata identifies CC BY-NC 3.0 recordings; FSDD is CC BY-SA 4.0. Wikimedia and Xeno-Canto source links are preserved in the manifest; use each recording's original license.

## Preservation and reproduction

Frozen research benchmarks remain **76.054% independent-window accuracy**, **93.153% recording-aware accuracy**, **91.052% recording-level accuracy**, **0.87190 calibrated pooled macro ROC-AUC**, and **0.88675 mean-fold raw AUC**. They apply to the preserved specialist evaluations, not the new unified abstention policy. All 15 model/threshold asset hashes match v1.1.0; no training, backbone replacement or competition submission occurred.

Run `python -m unittest backend.test_api backend.test_exploration backend.test_unified` for the 13 upload, mapping, fusion and regression-contract checks. `tools/evaluate_unified.py` recomputes decision comparisons from cached outputs without rerunning Perch. The decision policy is `backend/unified_policy.json`; original model outputs remain unchanged under their existing API keys, and the new result is under `unified`. CSV rows distinguish `unified_primary`, `unified_candidate`, original model scores and original historical alerts.

Docker image: `wildlife-ai-studio:1.2.0`, local dashboard port **7861**. The existing password-protected HTTPS tunnel remains temporary and depends on the PC, Docker, gateway and tunnel staying running. GitHub stays private. Releases **v1.0.2** and **v1.1.0** remain available for rollback; the previous v1.1.0 container is retained locally.

## Browser and deployment verification

Thirteen unit/API checks passed in the actual Docker image. Real browser uploads passed locally and through HTTPS for the Peafowl file, a two-species overlap, human speech, silence and MP3; malformed audio returned HTTP 422. Playback, temporal selection, spectrogram, CSV/JSON, optional India occurrence context and a 390-pixel layout passed with zero browser runtime errors. Advanced Analysis is collapsed by default and opening it adds no inference request. The live Peafowl legacy model outputs match v1.1.0 exactly; only the new decision view differs. [Hosted browser evidence](../evaluation/unified-v1.2/browser-https.json).

![Automatic result on the Peafowl challenge](showcase/unified-peafowl.png)

![Unified candidates on the two-species mixture](showcase/unified-overlap.png)
