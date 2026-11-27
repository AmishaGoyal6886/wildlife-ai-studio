# Complete target mismatch and abstention log

A mismatch means the primary did not match the source focal label. Background species may be present. Native top candidates are treated as IDs only for comparison; they were displayed as exploratory. An abstention is a missed target identification, not proof that the species was absent.

| ID | Exposure | Method | Finding | Expected | Returned | Target in top 3 | Evidence |
|---|---|---|---|---|---|---|---|
| 01 | known | specialized | target_mismatch | Pavo cristatus | Micrastur semitorquatus | False | [JSON](predictions/01.json) · [Screenshot](screenshots/01.png) |
| 08 | known | specialized | abstained_target | Orthotomus sutorius | Abstained | False | [JSON](predictions/08.json) · [Screenshot](screenshots/08.png) |
| 08 | known | unified | abstained_target | Orthotomus sutorius | Abstained | True | [JSON](predictions/08.json) · [Screenshot](screenshots/08.png) |
| 09 | known | specialized | abstained_target | Turdus merula | Abstained | False | [JSON](predictions/09.json) · [Screenshot](screenshots/09.png) |
| 10 | known | native | target_mismatch | Guyalna cuta | Cryptotympana atrata | False | [JSON](predictions/10.json) · [Screenshot](screenshots/10.png) |
| 10 | known | unified | abstained_target | Guyalna cuta | Abstained | False | [JSON](predictions/10.json) · [Screenshot](screenshots/10.png) |
| 12 | new_external | specialized | abstained_target | Caprimulgus asiaticus | Abstained | False | [JSON](predictions/12.json) · [Screenshot](screenshots/12.png) |
| 13 | new_external | specialized | abstained_target | Acridotheres tristis | Abstained | False | [JSON](predictions/13.json) · [Screenshot](screenshots/13.png) |
| 13 | new_external | native | target_mismatch | Acridotheres tristis | Orthotomus sutorius | False | [JSON](predictions/13.json) · [Screenshot](screenshots/13.png) |
| 13 | new_external | unified | abstained_target | Acridotheres tristis | Abstained | False | [JSON](predictions/13.json) · [Screenshot](screenshots/13.png) |
| 14 | new_external | specialized | abstained_target | Rana temporaria | Abstained | False | [JSON](predictions/14.json) · [Screenshot](screenshots/14.png) |
| 15 | new_external | specialized | abstained_target | Corvus corax | Abstained | False | [JSON](predictions/15.json) · [Screenshot](screenshots/15.png) |
| 16 | new_external | specialized | abstained_target | Parus major | Abstained | False | [JSON](predictions/16.json) · [Screenshot](screenshots/16.png) |
| 17 | new_external | specialized | abstained_target | Eudynamys scolopaceus | Abstained | False | [JSON](predictions/17.json) · [Screenshot](screenshots/17.png) |
| 18 | new_external | native | negative_species_suggestion | No wildlife label | Pan troglodytes | False | [JSON](predictions/18.json) · [Screenshot](screenshots/18.png) |
| 19 | new_external | native | negative_species_suggestion | No wildlife label | Lithobates catesbeianus | False | [JSON](predictions/19.json) · [Screenshot](screenshots/19.png) |
| 20 | new_external | specialized | abstained_target | Gryllus campestris | Abstained | False | [JSON](predictions/20.json) · [Screenshot](screenshots/20.png) |
| 20 | new_external | native | target_mismatch | Gryllus campestris | Mareca strepera | False | [JSON](predictions/20.json) · [Screenshot](screenshots/20.png) |
| 20 | new_external | unified | abstained_target | Gryllus campestris | Abstained | False | [JSON](predictions/20.json) · [Screenshot](screenshots/20.png) |
| 27 | new_external | native | negative_species_suggestion | No wildlife label | Conocephalus fuscus | False | [JSON](predictions/27.json) · [Screenshot](screenshots/27.png) |
| 28 | new_external | native | negative_species_suggestion | No wildlife label | Nycticorax nycticorax | False | [JSON](predictions/28.json) · [Screenshot](screenshots/28.png) |
| 29 | new_external | native | negative_species_suggestion | No wildlife label | Panthera tigris | False | [JSON](predictions/29.json) · [Screenshot](screenshots/29.png) |
| 30 | new_external | native | negative_species_suggestion | No wildlife label | Agelaius phoeniceus | False | [JSON](predictions/30.json) · [Screenshot](screenshots/30.png) |
| 31 | new_external | native | negative_species_suggestion | No wildlife label | Coragyps atratus | False | [JSON](predictions/31.json) · [Screenshot](screenshots/31.png) |
| 32 | new_external | native | negative_species_suggestion | No wildlife label | Canis latrans | False | [JSON](predictions/32.json) · [Screenshot](screenshots/32.png) |
| 33 | new_external | native | negative_species_suggestion | No wildlife label | Agelaius phoeniceus | False | [JSON](predictions/33.json) · [Screenshot](screenshots/33.png) |
| 34 | new_external | native | negative_species_suggestion | No wildlife label | Corvus brachyrhynchos | False | [JSON](predictions/34.json) · [Screenshot](screenshots/34.png) |
| 35 | new_external | native | negative_species_suggestion | No wildlife label | Pelobates fuscus | False | [JSON](predictions/35.json) · [Screenshot](screenshots/35.png) |
| 37 | derived_new | specialized | abstained_target | Acridotheres tristis | Abstained | False | [JSON](predictions/37.json) · [Screenshot](screenshots/37.png) |
| 37 | derived_new | native | target_mismatch | Acridotheres tristis | Cardinalis cardinalis | False | [JSON](predictions/37.json) · [Screenshot](screenshots/37.png) |
| 37 | derived_new | unified | abstained_target | Acridotheres tristis | Abstained | False | [JSON](predictions/37.json) · [Screenshot](screenshots/37.png) |
| 38 | derived_new | specialized | abstained_target | Acridotheres tristis | Abstained | False | [JSON](predictions/38.json) · [Screenshot](screenshots/38.png) |
| 38 | derived_new | native | target_mismatch | Acridotheres tristis | Cardinalis cardinalis | False | [JSON](predictions/38.json) · [Screenshot](screenshots/38.png) |
| 38 | derived_new | unified | abstained_target | Acridotheres tristis | Abstained | False | [JSON](predictions/38.json) · [Screenshot](screenshots/38.png) |

## Missed historical alerts and unsupported alerts

These are distinct from exploratory rank retrieval. For singly labeled recordings the background labels are incomplete; an additional alert is unverified, not automatically a biological false positive. Absence of a historical alert for species without an enabled threshold is a coverage limitation.

- **01** known: target species without a historical alert: Pavo cristatus. Additional/unverified alerts: none. Missing from unified top 3: none.
- **05** known: target species without a historical alert: Passer domesticus. Additional/unverified alerts: none. Missing from unified top 3: none.
- **06** known: target species without a historical alert: Scinax nasicus. Additional/unverified alerts: none. Missing from unified top 3: none.
- **07** known: target species without a historical alert: Conopophaga lineata. Additional/unverified alerts: none. Missing from unified top 3: none.
- **08** known: target species without a historical alert: Orthotomus sutorius. Additional/unverified alerts: none. Missing from unified top 3: none.
- **09** known: target species without a historical alert: Turdus merula. Additional/unverified alerts: none. Missing from unified top 3: none.
- **10** known: target species without a historical alert: Guyalna cuta. Additional/unverified alerts: none. Missing from unified top 3: Guyalna cuta.
- **11** known: target species without a historical alert: Scinax acuminatus. Additional/unverified alerts: none. Missing from unified top 3: Pseudis platensis, Scinax acuminatus.
- **12** new_external: target species without a historical alert: Caprimulgus asiaticus. Additional/unverified alerts: none. Missing from unified top 3: none.
- **13** new_external: target species without a historical alert: Acridotheres tristis. Additional/unverified alerts: none. Missing from unified top 3: Acridotheres tristis.
- **14** new_external: target species without a historical alert: Rana temporaria. Additional/unverified alerts: none. Missing from unified top 3: none.
- **15** new_external: target species without a historical alert: Corvus corax. Additional/unverified alerts: none. Missing from unified top 3: none.
- **16** new_external: target species without a historical alert: Parus major. Additional/unverified alerts: none. Missing from unified top 3: none.
- **17** new_external: target species without a historical alert: Eudynamys scolopaceus. Additional/unverified alerts: none. Missing from unified top 3: none.
- **20** new_external: target species without a historical alert: Gryllus campestris. Additional/unverified alerts: none. Missing from unified top 3: Gryllus campestris.
- **21** new_external: target species without a historical alert: Passer domesticus. Additional/unverified alerts: none. Missing from unified top 3: none.
- **36** derived_new: target species without a historical alert: Acridotheres tristis, Gryllus campestris, Rana temporaria. Additional/unverified alerts: Pseudis platensis. Missing from unified top 3: Acridotheres tristis, Gryllus campestris.
- **37** derived_new: target species without a historical alert: Acridotheres tristis. Additional/unverified alerts: none. Missing from unified top 3: Acridotheres tristis.
- **38** derived_new: target species without a historical alert: Acridotheres tristis. Additional/unverified alerts: none. Missing from unified top 3: Acridotheres tristis.

## Unscored scenes

Exact accuracy/recall is unavailable for these inputs; all model outputs are retained rather than counted as successes.

- **02** 02-Birds_forest.ogg: unified primary abstained; historical alerts none. [All predictions](predictions/02.json).
- **03** 03-Nature_sounds_ambience_in_a_Dordogne_pond.ogg: unified primary Pelophylax perezi; historical alerts Pseudis platensis. [All predictions](predictions/03.json).
- **04** 04-Rapid-Acoustic-Survey-for-Biodiversity-Appraisal-pone.0004065.s013.ogg: unified primary abstained; historical alerts none. [All predictions](predictions/04.json).
- **22** 22-RainforestDawnChorus_Selaliparai_DM.ogg: unified primary Gallus sonneratii; historical alerts none. [All predictions](predictions/22.json).
- **23** 23-source-3-136288-A-0.wav: unified primary abstained; historical alerts none. [All predictions](predictions/23.json).
- **24** 24-source-3-146964-A-5.wav: unified primary abstained; historical alerts none. [All predictions](predictions/24.json).
- **25** 25-source-3-102908-A-4.wav: unified primary abstained; historical alerts Pseudis platensis. [All predictions](predictions/25.json).
- **26** 26-source-3-129338-A-13.wav: unified primary abstained; historical alerts none. [All predictions](predictions/26.json).
