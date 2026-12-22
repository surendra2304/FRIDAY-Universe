# Vetted Shorts workflow (review candidate; not deployed)

The official discovery lane provides **metadata leads**, not reuse grants, exact
downloads or guaranteed trending status. Run the local/hosted review cycle only
after a trusted operator independently vets the actual imported source and
music. It queues at most one current official lead and never fetches or publishes
YouTube footage. A scheduled runner can invoke the authenticated
`POST /api/shorts/remix/workflow` or `python -m app.services.vetted_remix_workflow`.
The existing queue worker can also run an independent background cycle when
`VETTED_REMIX_WORKFLOW_ENABLED=true` is explicitly configured (default off).
`VETTED_REMIX_WORKFLOW_INTERVAL_SECONDS` defaults to 21600 and is bounded to
6–24 hours. A persistent shared marker prevents rapid retries across restarts.
No schedule is enabled or deployed by this branch.

1. Discover recent leads with the authenticated `POST /api/shorts/remix/reuse-leads` official API (creativeCommon search filter is
   **not** evidence of copyright ownership, complete audio rights or lawful
   download). Inspect an authorized exact copy; retain any original attribution
   and do not remove logos or watermarks.
2. Register a verified Source and imported Asset using the existing operator
   intake. Authoritative written reuse and download permission must cover the
   exact visual footage and original soundtrack. Use the original creator's
   authoritative source page; never infer equivalence from a different upload.
3. An independent trusted operator writes
   `approved-remix-sources.json` in the configured **data directory**, not the
   media upload area. Restrict filesystem write access to that operator.
   The workflow never writes or auto-approves this manifest. Review the actual
   selected trim (15–<60 seconds, portrait), hook in the first 3 seconds, final
   payoff, no conflicting captions or logos, and any ambient/speech audio.
   Approvals expire after 30 days. Grant no permission to an unknown asset.
4. Match an exact cleared BGM track in the established library catalog,
   including its permission record and SHA-256. A missing, changed or
   unapproved track blocks the cycle; no synthesized or arbitrary substitute.
5. Invoke cycle. The existing render queue and worker re-check source rights,
   approved digest, trim, actual media, and BGM. Results are always
   **preview-only**; publication worker refuses these records. Approving any
   future public publication requires a separate authorized workflow.

Manifest format: JSON list. Replace every illustrative value only with real
independently reviewed data, never copy placeholders to grant rights.

```json
[
  {
    "video_id":"REPLACE_IDS",
    "asset_id":1,
    "source_id":1,
    "source_sha256":"REPLACE_WITH_EXACT_64_HEX_DIGEST",
    "review_reference":"independent reviewer and review record identifier",
    "reviewed_at":"2026-01-01T10:00:00+00:00",
    "exact_origin_url":"https://www.youtube.com/watch?v=REPLACE_IDS",
    "authorized_download_reference":"https://example.invalid/authorized-download",
    "source_permission_reference":"https://example.invalid/visual-reuse-grant",
    "audio_permission_reference":"https://example.invalid/source-audio-grant",
    "audiovisual_reuse_approved":false,
    "exact_download_approved":false,
    "source_audio":"cleared",
    "branding_absent":false,
    "conflicting_captions_absent":false,
    "hook_description":"record the specific observed opening action",
    "payoff_description":"record the specific observed ending payoff",
    "hook_at_seconds":0,
    "payoff_at_seconds":22,
    "trim_start_seconds":0,
    "trim_end_seconds":25,
    "subtitle_segments":[],
    "bgm_mood":"ambient_explainer",
    "music_file":"REPLACE_WITH_CLEARED_TRACK.wav",
    "music_sha256":"REPLACE_WITH_EXACT_64_HEX_DIGEST",
    "music_evidence_url":"https://example.invalid/cleared-track"
  }
]
```

Empty subtitle cues request actual speech transcription, not invented dialogue;
silent or unclear speech needs reviewed editorial cues. A rejection reports a
specific blocker. The fixture integration test uses a **synthetic owned test
pattern and generated audio** against fake official metadata; it exercises the
real queue, staging, renderer, captions, soundtrack, and publication refusal,
but is not proof of live discovery, source licensing or unattended deployment.
