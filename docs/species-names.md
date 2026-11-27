# English species names

The local display cache joins exact scientific names. Each row records the source and its taxon ID. English and scientific searches resolve to the same native output index. For example, **Indian Nightjar** and *Caprimulgus asiaticus* both resolve to output 2203. Model outputs and thresholds remain keyed by their original IDs.

| Source in lookup order | Cached names | Selection |
| --- | ---: | --- |
| BirdCLEF+ 2026 model taxonomy | 231 | Existing specialist common name when distinct from the scientific name |
| Cornell eBird v2025 | 10,090 | Species rank, English locale |
| Mammal Diversity Database | 650 | Main common name for the exact binomial |
| iNaturalist, 1 November 2026 | 2,378 | Unique animal species with a globally listed English name. The first eligible name in the archive is used when several are attested |
| GBIF, Catalogue of Life record | 1 | English name for *Chiasmocleis mehelyi* |

The 13,350 distinct entries include 13,319 native taxa and some specialist species outside the native taxonomy. Unresolved taxa display the original scientific name once. The lookup does not infer names from similar spellings, genera, translations or geographic context.

### Dashboard verification

Live HTTPS browser uploads reproduced the archived prediction payloads for all three recordings after excluding the display-only `common` field. Indian Nightjar appeared in the primary result and both timeline windows. The annotated overlap retained four research alerts, and silence retained zero alerts and no primary identification. English and Latin searches found the same Nightjar entry. *Prionacris erosa* appeared once by scientific name. These checks verify presentation and prediction parity.

### Rebuild the cache

Download the three source snapshots and restore the project's existing `assets/model/taxonomy.csv`. Run from the repository root.

```sh
python tools/build_species_names.py --ebird ebird-2025.csv --mdd mdd.csv --inat inat.zip
```

| Snapshot | SHA-256 |
| --- | --- |
| [Cornell eBird species, English, v2025](https://api.ebird.org/v2/ref/taxonomy/ebird?cat=species&locale=en&fmt=csv&version=2025) | `3b6543e56d4cbf5d9b45d5650ea46f41dfe1e726e7007a8ec21354799054650a` |
| [Mammal Diversity Database](https://raw.githubusercontent.com/mammaldiversity/mammaldiversity.github.io/master/assets/data/mdd.csv) | `0d07a7e9409712fa86c1e3afadcf4c67bf4f9e16d5693a878e11ec1bf6860493` |
| [iNaturalist Taxonomy Darwin Core Archive](https://www.inaturalist.org/taxa/inaturalist-taxonomy.dwca.zip) | `b4601707565edacecbd21df83b1e3303a9b8497299dcf8b457d180fd168f1b89` |

The upstream MDD and iNaturalist downloads are updated periodically. The committed cache is the snapshot used by the deployed app. The supplementary frog entry comes from an English Catalogue of Life record exposed by GBIF. [GBIF vernacular names for taxon 2421924](https://api.gbif.org/v1/species/2421924/vernacularNames).
