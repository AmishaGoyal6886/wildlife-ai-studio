# Final v1.2.0 release verification — 28 November 2026 IST

**Frozen inference; final presentation and packaging.** No training, threshold change, model replacement or rule selection occurred. The prior [43-case stress test](../final-stress-v1.2/REPORT.md) was not repeated. Its scientific limitations remain unchanged.

| Check | Verified outcome |
|---|---|
| Docker build | `wildlife-ai-studio:1.2.0-final`, built successfully using pinned dependencies and existing cache |
| Backend tests | 13/13 existing decoder, taxonomy and unified-policy tests passed inside Docker |
| Frontend tests / build | 3/3 export tests; TypeScript and Vite production build passed |
| Advertised formats | 14/14 genuine browser file uploads: WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4, WEBM, MPEG and MPG |
| HTTPS demo workflow | Species search, one automatic Analyze action, all four shareable examples, annotated overlap, playback, timeline, spectrogram and exports passed |
| Multi-species display | Four preserved matching historical alerts on the known five-species frog development interval; one species remains missed |
| Shareable examples | Nightjar identified tentatively; chorus abstained with exploratory candidates; silence and 440 Hz tone had no primary or historical alerts |
| Restart | Exact equality of original and unified predictions, rankings, alerts and every window after Docker restart |
| Mobile | No horizontal overflow at 390-pixel width |
| Privacy | Anonymous demo request 401; tested model/backbone paths 404; viewer password not included |
| Fresh directory preparation | Head archive extracted and verified, cached backbone reused by hardlink, read-only integrity checks passed |
| Frozen artifacts | 15 model/threshold files unchanged; six inference/mapping/policy/manifest text hashes unchanged, LF-normalized for portable verification |
| Recorded demo | Actual 43.7-second H.264 screen recording, 1280×900, **no audio track**; anonymous playback verified directly from GitHub; animated WebP has 72 frames, 800×562 |

The final temporary URL is [https://premises-elderly-registered-notebook.trycloudflare.com](https://premises-elderly-registered-notebook.trycloudflare.com). The previous quick tunnel expired and was restored; this demonstrates why it is not permanent hosting. Existing viewer credentials and the owner's running PC/Docker/tunnel are still required. The new explicit gateway allowlist serves only the four licensed examples and their credits behind the same authentication.

Format tests use representative existing short codec fixtures; they do not guarantee every encoder profile or container variant. MP4/WEBM and the generated MPG fixture contain video and audio. MPEG is also checked using a real MPEG-audio bitstream. Malformed/over-limit tests and the broad external failure analysis remain in earlier evidence. Final software-check durations are not added to the historical inference benchmark.

Evidence: [browser workflow](browser-final.json), [formats](browser-formats.json), [restart](restart.json), [fresh preparation](portable-verification.json), [fitted architectures](model-inventory.json), [original notebook audit](baseline-notebook-audit.json), [freeze hashes](frozen-sha256.json), [actual screenshots](screenshots), [CSV/JSON downloads](exports). Browser check scripts are retained under `tools/` and expect the original workspace's cached fixtures and securely stored viewer credentials. They contain no password.

The final source and ZIP are supplemental artifacts under v1.2.0; original v1.2.0 and earlier rollback assets remain. The final ZIP includes authorized private heads and excludes the separately retrieved Perch backbone, original training audio, features and credentials. Public showcase assets include only the silent video, permitted demo audio and attribution. Cached Docker dependencies were reused: this is not a claim of a fresh uncached internet install or bit-for-bit reproducible OS packages.

[Public demonstration playback evidence](public-demo.json).
