# Wildlife AI Studio v1.2.0 — final HTTPS stress test

**The dashboard works, but species identification remains selective and incomplete.** All 43 file cases completed as expected through the actual authenticated HTTPS browser interface: 40 audio analyses and three invalid-file rejections. No application defect was confirmed. On eight newly sourced recordings with exact focal-species labels, unified recognition identified six (75%) and abstained on two. It also withheld a primary on all 11 new negative-designated recordings. These small convenience tests do not establish general field accuracy.

The frozen models and decision policy were not trained, tuned or changed. Historical research benchmarks and rollback releases are preserved. This report adds evidence; it does not replace the prior research evaluations.

[Live temporary dashboard](https://hunt-cabinet-roads-incomplete.trycloudflare.com) · [All 43 cases](ALL_CASES.md) · [Every scored failure and missed alert](FAILURES.md) · [Comparison CSV](comparison.csv) · [Screenshot gallery](gallery.html) · [Source references](SOURCES.md)

## Scope and independence

The main run was captured on 27 November 2026, 22:59–23:04 IST, using commit `c2c5db7`, release 1.2.0. It includes 35 source recordings and five constructed valid inputs, plus three malformed inputs:

| Exposure group | Cases | Treatment |
|---|---:|---|
| Previously used recordings | 11 | Includes the four reported failures and private development demos; never called independent evidence |
| New external source recordings | 24 | Selected and labeled before predictions; 8 exact focal-species labels, 11 negative-designated, 5 coarse/unannotated scenes |
| Derived new recordings | 3 | Bird/frog/insect mixture and two noisy variants; dependent on their source components |
| Synthetic silence | 2 | Digital silence and near-silent noise; analyzed separately |
| Malformed files | 3 | Invalid WAV, truncated MP3, empty WAV |

New external recordings were not used to adjust this project's rules or thresholds. Perch pretraining overlap is unknown. Source labels describe focal species, not all audible background species, and cropped source labels have not received independent expert acoustic annotation. Only one of the eight new exact-label recordings is inside the specialized 206-class taxonomy; seven are outside. Thus the mixed-taxonomy comparison is a system-coverage test, not a fair same-taxonomy comparison of classifier quality.

Eight coarse scenes and the two multi-species recordings are excluded from single-primary accuracy. No ROC-AUC is claimed for this set: it lacks a sufficiently broad, exhaustive multi-label reference. Country filtering stayed off throughout.

## Comparable decision results

**Definitions.** Specialized means the application's original `primary` decision, including its existing abstention. Native means the first *species candidate*, without adding a native-only rejection threshold; it is an exploratory rank baseline, not a validated alert system. Unified means the application's automatic primary decision. Treating native rank one as an identification is only an evaluation convention. All candidates and original scores remain available in saved JSON.

Target accuracy is correct primary IDs divided by exact-label positive recordings; abstentions count as missed IDs. Top-3 measures target retrieval in each method's returned ranked list, even if the primary abstained. Identification precision/recall/F1 are micro counts: wrong positive IDs add both a false positive and a false negative; a species suggestion on a negative-designated file adds a false positive. Open-set accuracy counts exact target matches plus negative rejections. Coverage is the fraction receiving a primary. None of these are the historical five-second audit accuracy or macro ROC-AUC.

### New external exact-label and negative subset

19 files: 8 positives + 11 nominal negatives. Percentages below are descriptive of this small selected set.

| Decision method | Target accuracy | Top-3 target retrieval | ID precision | ID recall | ID F1 | Open-set accuracy | Abstention / coverage | Species suggestions on negatives |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Specialized existing decision | 1/8 (12.5%) | 1/8 (12.5%) | 1/1 (100%) | 12.5% | 22.2% | 12/19 (63.2%) | 18/19 / 1/19 | 0/11 |
| Native species rank one, unthresholded | 6/8 (75%) | 6/8 (75%) | 6/19 (31.6%) | 75% | 44.4% | 6/19 (31.6%) | 0/19 / 19/19 | 11/11 exploratory suggestions |
| Unified automatic decision | 6/8 (75%) | 6/8 (75%) | 6/6 (100%) | 75% | 85.7% | 17/19 (89.5%) | 13/19 / 6/19 | 0/11 |

The unified system accepted six IDs and rejected 13/19 files (68.4% abstention, 31.6% coverage). Six correct accepted IDs do **not** establish 100% precision in general. Within the seven out-of-focal-taxonomy positives it identified 5/7; the one in-taxonomy House Sparrow matched all three methods. Full counts and split metrics are in [metrics.json](metrics.json).

The 11 negative-designated recordings comprise three spoken digits, two instrumental music clips, and six ESC-50 weather/vehicle/siren clips. The latter six have clip-level categories rather than exhaustive absence annotations, so zero observed alerts is not a verified ecological false-positive rate. On the five speech/music clips specifically, unified and specialized produced zero primary IDs and zero historical alerts; native ranking returned a species each time. Both synthetic silence files produced no primary, no native candidates and no historical alerts. Exploratory lists can still contain wrong species even when unified abstains.

### Known exact-label subset

Seven previously used positive recordings, reported separately:

| Decision method | Accuracy | Top-3 | Precision | Recall | F1 | Abstention |
|---|---:|---:|---:|---:|---:|---:|
| Specialized | 4/7 (57.1%) | 4/7 | 4/5 (80%) | 57.1% | 66.7% | 2/7 |
| Native rank one | 6/7 (85.7%) | 6/7 | 6/7 (85.7%) | 85.7% | 85.7% | 0/7 |
| Unified | 5/7 (71.4%) | 6/7 | 5/5 (100%) | 71.4% | 83.3% | 2/7 |

Unified misses Common Tailorbird despite the correct native leader, and rejects the known *Guyalna cuta* clip even though the specialist is correct. Native instead ranks *Cryptotympana atrata* for that cicada. This is a real recall tradeoff from requiring agreement, not an improvement on every input.

## Previously reported failures

| Case | Observed result | Assessment |
|---|---|---|
| 01 Indian Peafowl | Specialist still returns Collared Forest-Falcon; native and unified return *Pavo cristatus*, unified marked tentative | Correct primary for this known clip; outside specialized taxonomy, not a historically validated alert |
| 02 French forest | Unified abstains; no historical alerts; native leader *Anthus trivialis* | Exact species reference unavailable; abstention does not mean no birds |
| 03 Dordogne pond | Tentative *Pelophylax perezi* primary; *Pseudis platensis* historical alert remains, explicitly marked review required | The suspect Paraguayan Swimming Frog alert is **not fixed**. Neither species is independently verified for the recording |
| 04 Simulated chorus | No primary and no historical alerts; exploratory species retained | Only the available approximately four-second excerpt was tested. The source's full-recording species list is not valid exhaustive truth for that excerpt; no claimed recall |

## Multi-species and difficult audio

The known five-species annotated frog interval (11) returns four correct historical alerts, unchanged by unified presentation: *Scinax nasicus*, *Boana raniceps*, *Dendropsophus nanus* and *Pseudis platensis*. It misses *Scinax acuminatus*. Alert precision is 4/4, recall 4/5 and F1 0.889 **on this one known development interval only**. Two correct alerts are still marked for review because the native head does not corroborate them. Native and specialized top-three lists retrieve two of the five targets; the unified top three retrieve three. The five-label annotation limits precision claims to this particular interval.

The newly constructed bird/frog/insect overlap (36) is substantially worse: native and unified top-three lists retrieve only *Rana temporaria* (1/3 targets); *Acridotheres tristis* and *Gryllus campestris* are missed. The specialist list retrieves none. No unified primary is accepted. A *Pseudis platensis* historical alert appears and is marked review required; it does not match any intended source target and is suspect, although source backgrounds lack exhaustive annotation. This is not reliable simultaneous-species recovery.

The Common Myna recording (13) and field cricket recording (20) are the two new exact-label primary misses. Neither target appears in any method's top three. Native leaders are Common Tailorbird and Gadwall respectively. Myna mixed with engine noise at 0 dB and −5 dB SNR (37–38) is also missed by every method; native ranks Northern Cardinal and unified abstains. Since the clean Myna clip already fails, these variants do not isolate the effect of noise. The new Raven clip with background noise is correctly identified. ESC-50 dog, cat, frog and cricket recordings have only coarse labels; their exact-species outputs are retained as unverified, including another *Pseudis platensis* alert on the frog clip.

The complete log includes all 34 scored method-level errors/abstentions, target omissions from ranked results, historical-alert omissions, and all unscored scenes. [FAILURES.md](FAILURES.md), [failures.json](failures.json), [target coverage](target-coverage.json), and [overlap metrics](overlap-metrics.json) distinguish unsupported alert coverage from a missed enabled threshold. The two source-labeled targets with enabled historical thresholds but no alert were *Scinax nasicus* on case 06 and *Scinax acuminatus* on case 11. Absence of an alert for the 219 classes without an enabled historical threshold is not evidence of absence.

## Actual browser and operational verification

- All 40 valid files were selected through the real HTML file input and submitted with the single Analyze button over authenticated HTTPS, not an API-only replay.
- Every valid analysis made one inference request. Both original model outputs and unified decisions are in the same response. Opening Advanced Analysis triggered no new inference request. The frozen implementation shares the original backbone outputs.
- Playback, timeline selection, spectrogram rendering, window alignment, 234 soundscape outputs per window, unique taxa and preservation of all original historical alerts passed for every valid file.
- JSON and CSV downloads were exercised for the four reported problem files and field cricket. Exported JSON unified results matched the browser response exactly.
- All 43 cases have actual screenshots; all 40 valid cases have prediction JSON. No browser runtime errors or unexpected responses occurred in the main run. Invalid WAV and truncated MP3 returned HTTP 422; empty WAV was rejected by the browser before submission.
- Two simultaneous HTTPS browser requests produced one normal result and one clear HTTP 429 busy message. Retrying the latter succeeded. A real result at 390-pixel mobile width had no horizontal overflow. These repeat checks are excluded from accuracy counts.
- Observed click-to-full-JSON latency: **median 3.64 s, p95 10.37 s, range 0.75–15.24 s** across 40 valid files. This includes upload, decode, inference, serialization and tunnel latency; it is not isolated inference time or a controlled throughput benchmark.

[Main browser log](browser-results.json) · [Concurrency/recovery/mobile log](auxiliary-browser.json) · [Model and policy integrity](integrity.json)

No software fix or new release was warranted by these checks. The application remains at v1.2.0. This run is not a large-scale load, security or long-duration soak test. The temporary Cloudflare URL needs the owner's PC, Docker application and tunnel running, and the existing viewer credentials. Credentials are not included in evidence or documentation.

## Final reliability assessment

Useful as an assisted exploration and research dashboard, with review of recordings and alternatives. It is **not a dependable autonomous wildlife inventory or universal species detector**. Abstention prevents some unsupported primary identifications but also rejects real callers; native rankings and historical alerts can still mislead. Insect recognition, overlapping species, unfamiliar habitats, and geographic plausibility remain weaknesses. Shared-backbone agreement is correlated evidence. Scores and temporal consistency are not calibrated probabilities of correct identification.

The historical 76.054% independent-window, 93.153% recording-aware, 91.052% recording-level accuracy and 0.87190 calibrated pooled macro ROC-AUC remain intact and apply to their original research evaluations. They must not be presented as accuracy of this external unified pipeline. Further field-reliability claims require a larger independently annotated, geographically diverse evaluation, particularly for simultaneous callers and negative contexts. No final-test recording was used to tune this run.

## Evidence and reproduction

`protocol.json` freezes the 43 inputs, hashes, source labels, transformations and policy hash. `predictions/` contains full browser responses except decoded audio; `exports/` contains actual UI downloads. `source-metadata.json` preserves public source/license metadata. `tools/` contains the preparation, browser, analysis and packaging scripts used in this run; they expect the original workspace layout, local audio cache, Node Playwright and existing secure viewer credential file. They contain no credentials. Restoring that cache permits replay, but a replay is another exposed evaluation, not fresh independent evidence. Audio, model weights and credentials are excluded from this report bundle.
