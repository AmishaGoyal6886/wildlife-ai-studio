# Wildlife AI Studio

## Résumé

Built and deployed a Dockerized wildlife audio analyzer with React, FastAPI and Perch V2. Integrated five-second focal classification (76.054% duplicate-cleaned top-one accuracy) with a 234-class soundscape pipeline and interactive playback of simultaneous alerts. Measured 0.74 s per warm five-second request on Kaggle CPU.

## Portfolio summary

Wildlife AI Studio helps a listener locate species in field recordings. One model ranks the dominant animal; another tracks overlapping activity across time. The dashboard pairs each alert with its audio window, a spectrogram and downloadable scores. The work grew from handcrafted MFCC baselines into a CPU inference service built on Tarang and Amisha’s trained models. The historical pooled soundscape macro ROC-AUC was 0.87190 across 75 evaluable species. Automatic alerts are enabled for 15 species with threshold evidence.
