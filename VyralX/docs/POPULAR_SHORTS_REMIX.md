# VyralX: popular Shorts remix workflow

Current owner direction (21 Dec 2026): **work from existing Shorts only.**
Find popular candidates, select an existing clip cleared for edits and channel
upload, cut it for retention, add styled captions and fitting background music,
review the finished file, and then use VyralX's approved upload path. Do not
generate a new video from a topic or use stock/generative footage as a fallback.

## Operator flow

1. **Find leads:** `POST /api/shorts/remix/candidates` with a query, or use the
   dashboard. It ranks short-duration YouTube metadata by public view counts.
   Search access does not supply a downloadable copy or verify Shorts format,
   permission, ownership, or suitability. The fifty-nine-second workflow limit
   is a channel setting, not a statement about YouTube's platform limit.
2. **Clear and import the exact clip:** Register the original YouTube URL and
   permission reference through `POST /api/sources`, then upload the approved
   export or file via `POST /api/assets/upload`. Evidence must cover the edit,
   original audio retained in the clip, and channel upload. Skip unclear cases.
   Do not use an unofficial downloader or mark popularity as rights evidence.
3. **Edit:** `POST /api/shorts/remix` takes the YouTube ID, imported asset ID,
   trim boundaries and an optional background-music mood. The worker edits a verified copy of the exact queued asset; if the source changed or the job predates this check, re-import or queue it again. Timed caption cues are optional. The worker
   applies a vertical frame and styled ASS captions. It uses a cleared matching
   library track when available or a labelled synthesized preview bed. It does not generate replacement footage or narration. If no cues are supplied, the worker transcribes speech from the selected trim with local Whisper and uses its word timings. Supply manual cues when the selected audio has no clear speech or transcription is unavailable. With the default Auto setting, the worker chooses a mood from caption cues, uses a calm bed if cues conflict or are unclear, and records the result in the render options. An editor-selected mood always overrides Auto. Review the fit before approving upload.
4. **Review:** Inspect the completed current-attempt file and the captions,
   music, attribution, and permission scope. A render receipt is not approval.
5. **Upload:** Use `POST /api/publish` and the existing explicit
   `POST /api/publish/{id}/execute` approval step. OAuth and publishing must be
   enabled for the worker; no upload is attempted by discovery or rendering.
   Add explicit `remix_permission` to a matching entry in the active music
   catalog: `edit_and_channel_upload: true`, `credit_required: false`, an HTTPS
   `evidence_url`, and the exact file's lowercase `sha256`. The entry's
   `moods` must include the selected remix mood. Bare files do not qualify.
   The result records the track and evidence. `GET /api/render` shows the music label and title, or reports `synth_preview` if
   the track is unavailable, changed, or cannot be rendered. Duplicate catalog
   entries for a filename block remix clearance until only one remains. The queue, approval endpoint, and worker check the exact catalog entry, current grant, and file again. If clearance or the file changes, re-render from a currently cleared track. Library-backed edits remain review-only until they pass the final upload QA path.
   The current synthesized bed is for review. Immediate and scheduled public
   uploads require a category-matched library track and final media QA.
   The workflow reports a missing library track before requesting approval.

The former topic-to-video create/retry and autonomous start/produce API routes
return 410. Historical jobs remain readable. Earlier narrative/remix research
under `docs/` is reference material, not the active workflow. The old direct
YouTube download and auto-reupload helper is removed.
