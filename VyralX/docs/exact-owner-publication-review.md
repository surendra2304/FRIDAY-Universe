# Exact owner publication review

VyralX's **publish request is not permission to upload**. A queued render or
a historical `approved_at` timestamp alone cannot authorize publication.

1. Create a publish request with `POST /api/publish` for an already completed
   render with verified source grants.
2. Read `GET /api/publish/{job_id}/review`, which describes the exact media
   SHA-256/byte count, effective title, description, tags, privacy, schedule,
   category, language, thumbnail digest, source permissions and render-option
   digest. Download the video (and thumbnail when present), verify the SHA-256,
   then review the content and metadata. The control room does this before it
   enables the approval control.
3. Only after an explicit operator review, call
   `POST /api/publish/{job_id}/execute` with
   `{"confirm_review": true, "review_sha256": "<the exact review fingerprint>"}`.
   Missing or stale fingerprints are rejected. Changes require review again.
4. The API writes an attempt-specific service-private review receipt under
   the shared data directory before making the queue entry visible. The
   worker checks it against current bytes, metadata and source grants before
   inspecting quality and again before transport. FFmpeg inspects a private
   copy; YouTube transport independently snapshots the same reviewed bytes
   and never reopens the original render for subsequent chunks.
5. Jobs with absent or mismatching review receipts cannot send network
   uploads. If a resumable provider session might already exist, they become
   uncertain and require manual reconciliation rather than a fresh attempt.

This intentionally rejects old boolean-only approval clients, direct upload
callers without a persisted owner-review receipt and exact descriptor, and
old queue entries without a receipt. They must return to the explicit review
path. This is a fail-closed interface change; a digest computed by a caller
alone is not sufficient to authorize provider transport. Existing provider success/session receipts
still govern reconciliation. There is no database-schema migration; review
receipts require a shared service-private data directory, and should be
included in normal protected backup/restore policy.

The controls protect the current VyralX app/worker/adapter path, not direct
provider APIs or other independent deployment processes. Rollout requires
verified admission and active-work drain, exact component preimages, rollback
and an independently observed review-only acceptance. Do not infer successful
public publication, popularity discovery, or channel performance from
synthetic transport tests.
