# Public dashboard

[Open Wildlife AI Studio](https://wildlife-ai-audio-lab.vercel.app) · [Explore saved results](https://wildlife-ai-audio-lab.vercel.app/?examples=1)

The React application, model information and licensed recordings are served as static files by the `wildlife-ai-audio-lab` Vercel project. Uploads and species searches route to the `wildlife-ai-studio` project. FastAPI runs the existing CPU inference code in a container with 2,048 MB of memory. The model files occupy 447.98 MiB. Vercel reported a private 1,482,920,090-byte image with no team shares. The public file server exposes only the frontend directory. The owner’s PC can be offline.

Both projects run on the personal, noncommercial Hobby plan. The account-wide monthly allowances include four active CPU hours, 360 GB-hours of provisioned memory, and one million function invocations. Reaching a limit can interrupt service until the allowance resets. Static saved examples can be explored during an inference outage, subject to the static hosting quota. [Hobby plan and limits](https://vercel.com/docs/plans/hobby).

Live uploads are limited to 4 MiB and 20 seconds. The service enforces six analysis attempts per minute per warm worker, plus one concurrent analysis per worker. Multiple workers can each serve their own allowance. Submitted audio is processed in memory or temporary files.

## Anonymous browser verification

| Public recording | Unified primary | Research alerts | Upload-to-response |
| --- | --- | ---: | ---: |
| Indian Nightjar | Indian Nightjar | 0 | 4.64 s |
| Overlapping chorus | Abstained | 0 | 3.87 s |
| Silence | Abstained | 0 | 2.45 s |

The chorus contains wildlife. Its abstention reproduces a known recognition limitation. All three recordings matched the archived candidate rankings and decisions. Across 1,016 focal scores, soundscape percentiles and native candidate scores, the largest absolute difference was below 0.0000001. These checks establish deployment parity, not new accuracy estimates.

Playback, timeline selection, spectrogram display, JSON and CSV downloads, mobile layout and saved-example labeling passed. A 21-second upload returned HTTP 422, an upload one byte over 4 MiB returned HTTP 413, and a burst returned HTTP 429 with a 60-second retry interval. Direct requests for model files, backend source and the environment file returned HTTP 404. Runtime telemetry recorded one 5.73-second cold start and up to 1,153 MB peak memory in the observed invocations. Timing varies with traffic and container state.

## Redeployment and shutdown

Use the same two Hobby projects. From a private checkout with the verified model files, build the frontend with `npm run build -- --mode public`. From the repository root, run `python tools/stage_public_host.py <private-api-directory>`, link that directory to `wildlife-ai-studio`, and deploy it with `vercel deploy --prod`. Keep the build context and container registry private.

For the static host, set `VITE_SAVED_EXAMPLES=1`, build in public mode with a separate Vite output directory, then run `python tools/stage_public_frontend.py <static-directory> https://wildlife-ai-studio.vercel.app`. Link that directory to `wildlife-ai-audio-lab` and deploy. Only the static directory belongs on the frontend host.

To take the service offline, remove the two Wildlife AI projects from the Vercel dashboard under **Settings → General → Delete Project**. Deleting a project removes its deployments. The private Git repository and local models are stored separately.
