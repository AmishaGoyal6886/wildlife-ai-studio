# Using Wildlife AI Studio

1. Open the dashboard and expand **Search supported species** on the upload screen. Search a common or scientific name. Taxonomy membership means an output exists, not that the species is accurately recognized. Native common-name coverage is incomplete.
2. Upload one file, drag it onto the input, or open **Quick guide & shareable examples** and load an example. Select **Analyze recording**. There is no model/mode selection.
3. Read the primary suggestion and reliability explanation. **Tentative** means native evidence without specialized coverage; **historical threshold alert** means a preserved research threshold crossed. Neither confirms a sighting. **Review required** flags disagreement or problematic context. **No reliable identification** is abstention, not proof of no wildlife.
4. Inspect simultaneous alerts and ranked alternatives. Click a species interval or timeline window to listen. The timeline is five-second activity scoring, not verified call boundaries. Inspect the spectrogram and use Advanced Analysis for original model outputs.
5. Export **JSON** for full structured evidence or **CSV** for timestamped scores. Do not compare a raw native logit, focal ensemble score and soundscape percentile as if they were probabilities.

Optional country context adds GBIF occurrence evidence; it does not make a hard species-range exclusion or increase confidence. Audio is not sent to GBIF. It is sent to the dashboard's inference server when you Analyze. The server has no recording library; temporary uploads are removed. Browser results last until cleared or the page closes.

Supported extensions: WAV, OGG, FLAC, MP3, M4A, AAC, OPUS, WMA, AIFF, AMR, MP4, WEBM, MPEG and MPG. FFmpeg extracts the first audio track from video. Limits: 64 MiB, 120 seconds, 1–8 channels, 1–192 kHz input. Extensions do not guarantee every codec/profile is supported; malformed, encrypted, audio-free and over-limit files are rejected. Native browser decoding is unnecessary because the server supplies WAV playback.

Only one recording runs at a time. A busy message means retry after the other request finishes. If the temporary HTTPS URL is offline, use the recorded demo or start the local Docker app. See [startup and restart](local-setup.md), [shareable examples](demo-audio.md), and [all observed stress-test failures](../evaluation/final-stress-v1.2/FAILURES.md).
