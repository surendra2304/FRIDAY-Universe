# Health successor immutable FRIDAY release receipt + dry-run

**Source revision:** 390611a2615a3c9829941a9efdcbcb37592a2d3b.
No production staging or restart was performed. This supersedes d0c2 for
the FRIDAY runtime package, but pairs exactly the same verified UI export.

## Independent offline evidence

- Source packaging run 51119943656 SUCCESS at workflow-only CI revision
  e9ac5f65e56cc999871002d1f5f64f2a02611264.
- Source artifact ID 17573088328 outer ZIP SHA256
  2306a86dc96c663aff2d64547db7726537b2a97938f6322152eee58572038c80
  (3,191,160 bytes); inner ZIP SHA256
  969ff002a4e829a96332ae8110ebda66389ba4db19337e6f215b2ee11923bdb9.
- Source manifest SHA256 d31a8c5e49baa93b4c50e0efb3ae883491e190314a76b5235d25c73928d63468.
  Validated all 577 regular files against exact per-file SHA256, byte length,
  Git blob and executable mode. Independently reconstructed every Git subtree
  and the full package Merkle root
  be4453c1edc9e22dc9cd3618ddb654a2ae7df16b; it equals the package tree
  reached via the GitHub API from the exact source commit. This checks full
  source membership without a Git network clone or trusting the packaging
  manifest alone. api/server.py is 338784 bytes; Git blob
  82309340ad6fa69f3afcfa20d69e4fdf70b7c4c6 and SHA256
  65e412498604ece571c5826e5b9108847c56c4b869a0237ced3b9a3b859f2542.
- Exact UI source d0c2bb4b952b00907188c180ed421877dfebe595 is unchanged in
  successor (only FRIDAY/.env.example, FRIDAY/src/friday/api/server.py and
  FRIDAY/tests/test_obs003_health_honesty.py changed). Neither env example
  nor test enters runtime package. Source and combined health CI heads
  are workflow-only compare deltas.
- Actual UI export artifact 17571826945 and provenance 17572675530 independently
  revalidated from existing ZIPs; 80 matching asset paths/digests; exact
  hashes and CI provenance in docs/operations/friday_v2_immutable_release.md.
- Combined health CI run 51119271334 SUCCESS at workflow-only CI head
  9257578463dca1fe8922ebe655f6937702579dd7: Python 3.10.22 82 tests + 11
  subtests, 594 health/tier, 822 voice tests (CI report, not production).
- Actual fresh Server3 read-only canonical metadata matched pinned source
  preimages, old public HTML hash, HEAD and 7 dirty entries. No write.
- Offline actual successor gate completed with 577 source files, 80 UI files,
  canonical_preimages=verified. Plan JSON (150793 bytes) SHA256
  313908e40e19884bc1551b9a86882d206c4d046bfcf84a7ba7ddcaafed090609.
  14 local unit tests passed (positive actual Git Merkle synthetic fixture,
  malformed paths, duplicate entries, digest/CI/preimage drift).

## Reproduce only in independent workspace

Reuse pinned UI ZIPs and artifact metadata already verified, don't redownload
unnecessarily. Obtain source artifact metadata & ZIP using the approved
GitHub connector or documented API endpoints; source and health run metadata
from their exact run IDs. Supply three independently obtained GitHub compare
responses with base/head/status/behind_by/files too_large fields, in order:
d0c2 → 390611, 390611 → e9ac5f, 390611 → 9257578. The checked response
format comes from the GitHub connector compare tool.

Use reviewed no-write canonical_snapshot.py --capture via stdin with current
Server3, then pass the resulting JSON ONLY in the isolated workspace. Do not
replace expected_preimages.v2.json with a newly captured baseline.

    python3 scripts/verification/ui_release/successor_release.py \
      --export-zip export.zip --export-meta export-meta.json --ui-run run-meta.json \
      --provenance-zip provenance.zip --provenance-meta provenance-meta.json \
      --snapshot snapshot.json --expected scripts/verification/ui_release/expected_preimages.v2.json \
      --bundle runtime-package.zip --bundle-meta bundle-meta.json \
      --package-run package-run.json --health-run health-run.json \
      --comparisons successor-compares.json > successor-plan.json

The program never extracts to production, calls systemctl, changes checkout,
or contacts a live external service. The validated plan contains exact full
source and UI file manifests and this service-only drop-in:

    [Service]
    Environment=PYTHONDONTWRITEBYTECODE=1
    BindReadOnlyPaths=/opt/friday-releases/390611a2615a3c9829941a9efdcbcb37592a2d3b/friday-src:/opt/friday_universe/FRIDAY/src/friday
    BindReadOnlyPaths=/opt/friday-releases/390611a2615a3c9829941a9efdcbcb37592a2d3b/ui-out:/opt/friday_universe/FRIDAY/ui/out

## Approved next steps only

In isolated staging, install the exact inner ZIP package files and verified
UI ZIP separately; recalculate hashes against successor-plan.json, use no
existing path overwrite, no secrets or production runtime state. Projection
must contain exact 577 source + 80 assets. A synthetic isolated startup with
loopback-only port and scratch state, no broker/provider credentials or real
voice/trade actions, is required before live activation. Staging on the actual
FRIDAY-Server and restarting its running service are not authorized by this
receipt. Upon approval, immutable root-owned directories, fresh canonical
checks immediately prior to activation, only the named FRIDAY.service drop-in,
systemd verify, daemon-reload/restart that service, and new PID/mount namespace,
source+UI hash and owner-visible/health verification. FRIDAY-Voice and all
specialists are not restarted; API interruption can indirectly affect users.

Rollback removes only the exact new drop-in, daemon-reload/restart only
FRIDAY.service, verifies old public HTML digest
8c62445128a981d633fa302770d715adf24d7a892c5a79973f076ca3e191444d,
old canonical source hashes/dirty status and health, retaining artifacts.
No changes to canonical checkout, no branch reset, no fleet guard workaround.
No production acceptance or specialist deployment inferred from this receipt.
