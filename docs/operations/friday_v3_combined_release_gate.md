# V3 exact combined offline release receipt (no activation)

Source 38113668196394b709db22538ebb128fa0f29c6c. Final combined CI
51125104975 green at workflow-only head 8034e7fbfec27e12920d105b27c6808b37f56d32:
93 tests + 11 subtests focused Python 3.10, 594 health/tier, 822 voice,
runtime packaging/provenance. These are CI tests, not owner live calls.

Source artifact 17575358845 outer 3,198,106 bytes SHA256
caf7339a43fe67c9d95788894ca2793c90441063c185bd9b5f3caa2f263f473a.
Inner ZIP SHA256 27c49da971446cd973a888089bd5870de84f73a45a3a1538707bb69881b12994.
Actual source manifest SHA256 753a71e402f7f5a71694003dfcb4714c6688773240620e941d121283297cda1d.
All 578 regular package files matched each exact byte length, SHA256, Git
blob, mode. Independent reconstructed Git root
f4191ac4afd82a72115ee32208d7994ed6f6827f exactly matches package root
from GitHub commit tree. Compared full source membership against earlier
verified 390611 package; only three files differ:
agent/specialist_result_reads.py, api/chat_history_lookup.py, api/server.py.
server.py independent target SHA256
e739baa78c78fff88c64981c5c13225892bda779404210d9cc7e38c43903cb10.
No new unrelated runtime files or environment changes.

Manifest binds UI source 8d826a3c4323009c8c0c11769ae19ce13b8e43b1 and exact
UI Git tree 85c1d3987af10bb33ec185027b04c9302e06212c. Independently traversed
the V3 and 8d GitHub commit trees; both exact UI root hashes match.
UI static artifact 17575230101 SHA256
aaaf8c741d8ce88fe3c1ba0e44de215211bd36f81b767948876651e79fec0023;
provenance 17574505913 SHA256
bef9600c892b376ef2c54ddc36938d8778ca9c328bba8396296f22eee3cbe372.
Revalidated all 80 files of the actual existing UI ZIP against its exact
source/CI receipts and file manifest. New index HTML SHA256
e8c3c68dc9b72be498b31f521698b74dc4ab05eb19ac413d95ca5853f1cf99a3.

Actual active API preimage observed read-only: FRIDAY PID 1021363, 390611
readonly package mount, active api/server.py SHA256 65e412498604ece571c5826e5b9108847c56c4b869a0237ced3b9a3b859f2542,
agent/specialist_result_reads.py SHA256 f684476fb5b2bfda1e152639317b3d5fe7f268dcc8df742c80177d8f8dc5ec61,
chat_history_lookup.py absent. Old 577-file manifest SHA256
d31a8c5e49baa93b4c50e0efb3ae883491e190314a76b5235d25c73928d63468.
Canonical HEAD 6f2a652671ec43dab4876d1a0b17e0c0e702bb60, 7 dirty records;
old public UI SHA256 8c62445128a981d633fa302770d715adf24d7a892c5a79973f076ca3e191444d,
HTTP 200, voice PID 1008837 and Inference PID 990271 active; no UI mount.
Actual old API drop-in exact. Full offline V3 gate passed; 18 local tests
green; actual complete JSON plan SHA256
1c6b9772e47950caf059b34b0d10a844aa38664a9a6659889ff93353522698c9.

## Reproduction (independent workspace only)

Use exact V3 source artifact and already downloaded 8d UI artifacts, the
actual source/CI metadata, prior validated successor-plan.json, verified
read-only baseline and compare responses (V3→CI, 8d→V3, 390611→V3). Do
not generate an expected baseline from a changed current deployment.

    python3 scripts/verification/ui_release/v3_combined_release.py \
      --bundle runtime-v3-package.zip --bundle-meta source-meta.json \
      --run ci-run.json --comparisons compares.json \
      --old-plan ../actual-v2-offline/successor-plan.json \
      --ui-export ../actual-ui-successor-offline/export.zip \
      --ui-provenance ../actual-ui-successor-offline/provenance.zip \
      --ui-export-meta ../actual-ui-successor-offline/export-meta.json \
      --ui-provenance-meta ../actual-ui-successor-offline/provenance-meta.json \
      --ui-run ../actual-ui-successor-offline/run-meta.json \
      --ui-compares ../actual-ui-successor-offline/compares.json \
      --baseline baseline.json > v3-combined-plan.json

## Single approved FRIDAY API+UI transaction (not executed by this gate)

Only after explicit approval and fresh exact preimages: verify both archive
hashes and all source/asset members again, stage new dedicated immutable
root-owned release directories, verify stage digest and package tree. No
copy to canonical. Replace only exact owned previous 390611 API drop-in with:

    [Service]
    Environment=PYTHONDONTWRITEBYTECODE=1
    BindReadOnlyPaths=/opt/friday-releases/38113668196394b709db22538ebb128fa0f29c6c/friday-src:/opt/friday_universe/FRIDAY/src/friday

Add only new UI drop-in (must be absent):

    [Service]
    BindReadOnlyPaths=/opt/friday-releases/8d826a3c4323009c8c0c11769ae19ce13b8e43b1/ui-out:/opt/friday_universe/FRIDAY/ui/out

Daemon-reload, verify unit configuration and restart solely FRIDAY.service
once. Require new PID, both exact readonly mount sources inside that PID
namespace, target source SHA and new local/public HTML SHA/hashed assets,
health 200 and unchanged canonical Git files and voice/inference PIDs.
Then test actual authenticated FRIDAY chat (nine read-only specialist calls,
no trade/order/upload/external action) and visual behavior. No peers restart.
If any failure, restore exact previously recorded 390611 API drop-in and
remove only new exact UI drop-in; reload/restart only FRIDAY.service, then
verify prior source mount/server digest, old HTML hash, health and unchanged
peers/canonical. Retain both immutable release artifacts. No canonical
source/disk reset, no credential/environment change, no live orders.
