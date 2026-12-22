# Owner-visible UI successor exact static gate (no deployment)

Source: 8d826a3c4323009c8c0c11769ae19ce13b8e43b1.
Successful desktop/mobile + Stop single POST browser acceptance run:
51122034064, actual CI head 72835f0193087af1f052b0d927ed2317c724d3d0.
GitHub compare shows source→CI workflow-only; active API revision
390611a2615a3c9829941a9efdcbcb37592a2d3b→UI source exactly:
FRIDAY/ui/app/ultron.css, FRIDAY/ui/components/stage/Conversation.tsx,
FRIDAY/ui/lib/owner_dashboard_visual_check.py. No API source changes.

- Export artifact 17575230101, 767209 bytes, SHA256
  aaaf8c741d8ce88fe3c1ba0e44de215211bd36f81b767948876651e79fec0023.
- Provenance artifact 17574505913, 4394 bytes, SHA256
  bef9600c892b376ef2c54ddc36938d8778ca9c328bba8396296f22eee3cbe372.
- Sole provenance entry ui-export-provenance.json SHA256
  34eb0cb7bb84a4efd8b433617b4a4d8184357d7b62132b6a790e5a0ae449d0d3.
- Actual offline gate validated 80 safe regular files against independent
  provenance exact byte counts and SHA256, no duplicate or unexpected paths,
  all HTML /friday/_next references present. New index.html SHA256
  e8c3c68dc9b72be498b31f521698b74dc4ab05eb19ac413d95ca5853f1cf99a3.
- Actual dry-run plan SHA256
  5a394637774be78d97d12016d3b508e9ae73ab4020ffdc330099a429ac9c1591.
- 16 offline unit test cases pass. No production stage or apply.

Fresh read-only server3 baseline: FRIDAY PID 1021363 active, HTTP health 200,
read-only bind /opt/friday-releases/390611a2615a3c9829941a9efdcbcb37592a2d3b/friday-src
to /opt/friday_universe/FRIDAY/src/friday, active server.py SHA256
65e412498604ece571c5826e5b9108847c56c4b869a0237ced3b9a3b859f2542.
Old public UI SHA256 8c62445128a981d633fa302770d715adf24d7a892c5a79973f076ca3e191444d,
no UI bind. Voice PID 1008837 and Inference PID 990271 unchanged and active;
canonical HEAD 6f2a652671ec43dab4876d1a0b17e0c0e702bb60 and 7 dirty entries.
Preserve them during the next transaction.

## Repeat offline

Use exact returned metadata from the hosted GitHub connector, both ZIPs
(avoid duplicate downloads) and two compare results: 8d→72835 then
390611→8d. Obtain fresh read-only live baseline without writing canonical.

    python3 scripts/verification/ui_release/ui_successor_release.py \
      --export export.zip --provenance provenance.zip \
      --export-meta export-meta.json --provenance-meta provenance-meta.json \
      --run run-meta.json --comparisons compares.json --baseline baseline.json \
      > ui-successor-plan.json

This verifier is offline-only; it will not extract/deploy or restart.
The exact UI-only mount would be a new dedicated drop-in
/etc/systemd/system/FRIDAY.service.d/99-reviewed-ui-export.conf:

    [Service]
    BindReadOnlyPaths=/opt/friday-releases/8d826a3c4323009c8c0c11769ae19ce13b8e43b1/ui-out:/opt/friday_universe/FRIDAY/ui/out

## Combined single FRIDAY API restart only, separately approved

Do not stage or activate current UI until owner approves the combined
successor or directly authorizes UI-only. The next candidate API source
must pass exact same full-source Git root/manifest proof and compatible CI,
including all-nine/history tests; compare its exact FRIDAY/ui tree to this
UI source, refusing any runtime/UI drift. Confirm new canonical snapshot,
current deployed source mount + package manifest + PID/hash/health and
old public UI SHA remain as recorded, no live change otherwise. Stage
both independently verified packages into new root-owned immutable directories
without modifying canonical source or assets; verify each exact file manifest.

Current owned API-only drop-in is exactly:

    [Service]
    Environment=PYTHONDONTWRITEBYTECODE=1
    BindReadOnlyPaths=/opt/friday-releases/390611a2615a3c9829941a9efdcbcb37592a2d3b/friday-src:/opt/friday_universe/FRIDAY/src/friday

At approved combined activation, retain exact old drop-in content in
transaction receipt; atomically replace **only this** owned API drop-in
(verify preimage) with approved new package bind, and create new UI drop-in
only if absent. Verify systemd config, reload and restart solely FRIDAY.service
once. Prove new PID/source and both read-only namespace mount points,
exact ten+ changed source hashes, health 200, the public/local new index.html
digest and representative hashed assets, voice/inference PIDs unchanged,
canonical preserved. Browser desktop/mobile clipping and Stop single POST
must be checked live separately; do not infer from API health or CI.

Rollback on startup, mount/hash, UI asset or health regression: restore
only exact prior API drop-in and erase only exact new UI drop-in; daemon-reload
and one FRIDAY.service restart. Verify prior 390611 read-only source bind
with prior server.py digest, old public/local HTML hash, HTTP health,
voice/inference unchanged and canonical preimages intact. No reset/branch
switch, no production runtime data or credentials changed, no other units
restarted. Keep immutable releases and verification receipts.
