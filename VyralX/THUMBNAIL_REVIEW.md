# FU-X38 · Historical thumbnail review

Run from VyralX with a read-only connection to the approved publish history. Supply private, normalized cumulative observations from publication through the window end. The two videos must have the same elapsed age, one uploaded and approved database record each, and consistent definitions for clicks attributed to thumbnail impressions. Use null for absent metrics. Never substitute views for clicks or estimate clicks by reversing rounded CTR.

Example fixture with synthetic IDs and values

```json
[
  {"youtube_video_id":"a","published_at":"2025-01-01T00:00:00Z","window_end":"2025-01-02T00:00:00Z","impressions":1000,"clicks":10,"average_watch_seconds":12},
  {"youtube_video_id":"b","published_at":"2025-01-02T00:00:00Z","window_end":"2025-01-03T00:00:00Z","impressions":1000,"clicks":20,"average_watch_seconds":24}
]
```

```sh
python scripts/sync_youtube_metrics.py --thumbnail-review /private/observations.json --report /private/review.json
```

This mode bypasses channel discovery and API sync. It replaces the specified local report and records the input SHA-256. CTR is a fraction. Missing data, a tie or a higher CTR with lower average watch time produces no recommendation. Cross-video comparisons suggest experiments only. The source must be verified separately, including actual publication times, traffic mix and whether the thumbnail changed during measurement.

## Evidence for review

23 local tests passed in test_thumbnail_review.py and test_sync_youtube_metrics.py including replay of 10,000 rows, timezone alignment, conflicting rows, unapproved uploads and missing denominators. The server data directory check found no matching analytics export filenames. Actual historical comparison remains open. No channel change or publication occurred.

FU-X60 requires the retained render in the configured render directory and the original signing configuration. Missing files, legacy timestamps without owner signatures, changed upload metadata and rotated keys prevent verification. Exclude those pairs. Never restore an old key for analysis.
