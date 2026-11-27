# Broad wildlife exploration — v1.1.0

This release adds access to native Perch predictions. It does **not** establish general-purpose wildlife detection accuracy, retrain a model, or alter any specialist threshold. Broad exploration is the default view; specialized research remains available with its original outputs.

## Verified taxonomy

The 14,795 ordered output names match byte-for-byte after normalizing line endings across two pinned public distributions:

- [Perch labels CSV](https://huggingface.co/cgeorgiaw/Perch/resolve/c3c3c816976a6c1bb75140b8fbaef7397a6f708f/assets/labels.csv)
- [Independent labels copy](https://huggingface.co/tphakala/Perch-v2/resolve/d1eca4ca7e1fd0f65f50eba85fd58ce91b75219c/labels.txt)
- [Original Google model and training sources](https://www.kaggle.com/models/google/bird-vocalization-classifier/tensorFlow2/perch_v2)

There are **14,597 named taxa**: 14,593 species-name labels and four complexes/hybrids, plus **198 sound-event labels**. This is a native label inventory, not an independent global audit of current accepted species names. Historical synonyms may remain. All 202 mapped focal species and all 203 mapped soundscape species exactly match their scientific names at startup; a mismatch stops loading.

| Native zero-based index | Scientific name | Common name |
| ---: | --- | --- |
| 9791 | Pavo cristatus | Indian Peafowl |
| 64 | Acridotheres tristis | Common Myna |
| 3470 | Corvus splendens | House Crow |
| 11404 | Psittacula krameri | Rose-ringed Parakeet |
| 4550 | Elephas maximus | Asian Elephant |
| 9611 | Panthera tigris | Tiger |

The native inventory has an output for these species; this is not a claim that any particular call will be recognized. Indian Peafowl's name is independently documented by [ITIS](https://itis.gov/servlet/SingleRpt/SingleRpt?print_version=PRT&search_topic=TSN&search_value=176113&source=to_print). Common-name lookup is incomplete; scientific-name search covers every native taxon.

## Inference and interpretation

The existing normalized full five-second view already produces a 14,795-value vector. The new branch reuses that vector; it adds **zero backbone passes**. The two existing half-window passes and all specialized computations are unchanged. Switching modes in the browser makes no inference request.

Native candidates are ranked by **raw logits**, avoiding sigmoid saturation and false ties. Logits are not calibrated probabilities, and scores need not sum to one. Each window exposes 20 potential taxa and five sound events. The recording list takes the maximum score across windows and links to each candidate's peak window, preserving brief calls rather than averaging them away. These are **exploratory candidates, never validated alerts**. The unchanged digital-silence gate suppresses broad candidates on silent audio.

The interface shows specialized/native disagreement, focal and native margins, and standardized embedding RMS distance to the existing training center. These are diagnostic descriptions, not validated novelty scores. Development noise distances overlapped or fell below known supported audio; disagreement flagged a correct Guyalna cuta example. Two supported development recordings cannot establish a safe margin/event rejection rule. **No new OOD rejection threshold was promoted.**

Optional country context checks up to 20 ranked taxa through exact GBIF species matches and georeferenced PRESENT occurrences. It offers India, France, United Kingdom, United States and Brazil. The filter is an explicit display aid based on recorded occurrences—not a native-range map, and not evidence of absence. Introduced/captive observations and sampling gaps are possible. Missing/service-error matches stay unknown. Unrestricted results remain accessible; exports always retain them. Only taxon names and the selected country are sent to GBIF, never audio. [GBIF occurrence API](https://techdocs.gbif.org/en/openapi/v1/occurrence).

## Functional verification

![Broad exploration on a real Common Blackbird recording](showcase/broad-exploration.png)

Nine Docker unit/API checks passed. Actual browser uploads through localhost and the password-protected HTTPS tunnel passed for an external forest recording, existing multi-species audio, MP3 and silence. Species search found Indian Peafowl at index 9791; the France occurrence filter, unrestricted fallback, timeline playback, spectrogram, CSV/JSON exports and 390-pixel responsive layout passed with no browser runtime errors. Mode switching made zero new inference requests. [Hosted checks](../evaluation/exploration-v1.1/browser-https.json).

## Frozen external checks

[Protocol and source/checksum manifest](../evaluation/exploration-v1.1/protocol.json) were fixed before inference. ESC-50 fold 1 supplied development clips; fold 5 supplied final clips. Their source-recording IDs do not cross folds. Speech uses different FSDD speakers. The [development decision](../evaluation/exploration-v1.1/development-decision.json) froze the no-rejection policy before final scoring. None of the actual user-reported failure files was available or used for tuning.

The saved development file predates the raw-logit presentation correction; its native sigmoid scores must not be compared numerically with final raw logits. Embedding deviation, focal margins and disagreement diagnostics used for the no-rejection decision are unaffected.

Development used ten external recordings plus one same-split synthetic overlap, alongside two existing labeled project clips as regression anchors. Final testing used twelve external recordings, one same-split synthetic overlap and digital silence. Conditions include bird calls, frogs, crickets, dogs, cats, rain, wind, engine/car-horn noise, human speech, a Finnish forest and suburban Finnish sparrows. Derivatives are not counted as independent recordings. Existing project clips are development-exposed, not new independent evaluation.

| Check | Specialized before | Broad exploration after |
| --- | --- | --- |
| House Sparrow, 3 windows | Correct top species in 3/3 | Correct top candidate in 3/3 |
| Common Blackbird, 5 windows | Species outside focal taxonomy; 0/5 | Correct top candidate in 5/5 |
| Two named-species recordings combined | 3/8 matching window top predictions | 8/8 matching window top candidates |
| Five final non-wildlife recordings | No threshold alerts | Still returned animal candidates on all five; **not** detections |
| Digital silence | No primary or alerts | No native candidates |
| Existing labeled single-species / four-species overlap | Reference outputs | All focal scores, soundscape scores and alerts exactly identical |

Ground truth for the named probes is the source recording label, not manually annotated activity in every window. The eight windows come from only **two recordings**, are correlated, and are not a population accuracy estimate. Perch may have seen these public sources during pretraining; that overlap cannot be excluded. The extra bird/frog/cricket clips have coarse category labels, so their species ranks cannot be counted as correct species detections. The cat probe incorrectly ranked an owl taxon. Broad candidates on speech, traffic and weather confirm that generalization limitations remain. The mixture retained bird and frog candidates, but its inferred species are not independently annotated ground truth.

Historical champions remain **76.054% independent-window accuracy**, **93.153% recording-aware accuracy**, **91.052% recording-level accuracy**, **0.87190 pooled calibrated soundscape macro ROC-AUC**, and **0.88675 mean-fold raw AUC**. They were neither rerun nor reinterpreted as worldwide accuracy. [Raw final results](../evaluation/exploration-v1.1/final.json) · [Summary](../evaluation/exploration-v1.1/summary.json).

## Reproduction, licensing and rollback

`python -m unittest backend.test_api backend.test_exploration` checks upload limits, decoding, taxonomy, independent multi-label ranking, silence, input validation, exact-order preservation at large logits and unknown region results. `tools/evaluate_exploration.py` replays one selected manifest split through a running API and verifies fixture hashes before upload. Recordings remain outside the release; source URLs and licenses are in the manifest. ESC-50 clips are CC BY-NC 3.0, FSDD is CC BY-SA 4.0, and both named-species Wikimedia recordings were placed in the public domain by Oona Räisänen (Mysid). Existing private recordings are not redistributed.

The existing model bundle and Apache-2.0 Perch artifact are unchanged. Model file hashes are saved in `evaluation/exploration-v1.1/preserved-model-sha256.json`. No training, paid compute, or competition submission was performed.

GitHub **v1.0.2** remains the rollback release; v1.0.3 and its local Docker image are also retained. The new image is `wildlife-ai-studio:1.1.0`. The HTTPS dashboard remains a password-protected temporary Cloudflare Tunnel: the PC, Docker, gateway and tunnel must remain running. Credentials are not embedded in documentation or releases.
