# V2 pinned immutable FRIDAY release (offline; no activation)

- Review source: d0c2bb4b952b00907188c180ed421877dfebe595.
- CI head: f30a93d792c2a95616150e896add021e130a546e.
- GitHub compare proves CI head differs from reviewed source only in
  .github/workflows/voice-startup-regressions.yml (one commit).
- Successful Voice startup regressions run 51116465965.
- Export artifact ID 17571826945, SHA256
  9000e7c05284a623796a84bfb77f8a1c3ab66628e07a004e05f55a5768d6c32f.
- Provenance artifact ID 17572675530, SHA256
  c66e53112c157983fc7bbbdcef33519d500abfc3bf983acf3040d9e602710011.
- Provenance inner manifest SHA256
  9c2e4e074f255b5f2ec1189bb2fb1cad36bf8eb3d052c32ccc8d1d1f96d14fea;
  all 80 UI files independently verified. Source revision receipt says d0c2.
- Python 3.10.22 candidate fixtures: run 51118281924, 72 tests + 11 subtests
  passed, per orchestration independently checked evidence. This is not a
  production startup, owner interaction or deployment receipt.

Use the already-authorized GitHub CLI in a separate review workspace only.
Never fetch/checkout/reset Server 2 or 3 canonical trees.

    gh api repos/surendra2304/FRIDAY-Universe/actions/artifacts/17571826945 > export-meta.json
    gh api repos/surendra2304/FRIDAY-Universe/actions/artifacts/17571826945/zip > export.zip
    gh api repos/surendra2304/FRIDAY-Universe/actions/artifacts/17572675530 > provenance-meta.json
    gh api repos/surendra2304/FRIDAY-Universe/actions/artifacts/17572675530/zip > provenance.zip
    gh api repos/surendra2304/FRIDAY-Universe/actions/runs/51116465965 > run-meta.json
    git -C "$REVIEW_REPO" cat-file -e d0c2bb4b952b00907188c180ed421877dfebe595^{commit}
    git -C "$REVIEW_REPO" cat-file -e f30a93d792c2a95616150e896add021e130a546e^{commit}
    mkdir -p "$ISOLATED_STAGE"
    git -C "$REVIEW_REPO" archive --format=tar d0c2bb4b952b00907188c180ed421877dfebe595 FRIDAY/src/friday | tar -xf - -C "$ISOLATED_STAGE"

Capture allowlisted Server3 canonical metadata via existing reviewed
canonical_snapshot.py --capture from stdin (no production file or install);
save stdout to snapshot.json in independent workspace. expected_preimages.v2.json
is exact independently reviewed baseline, not generated from fresh snapshot.

    python3 scripts/verification/ui_release/v2_release.py \
      --export-zip export.zip --export-meta export-meta.json --run-meta run-meta.json \
      --provenance-zip provenance.zip --provenance-meta provenance-meta.json \
      --snapshot snapshot.json --expected scripts/verification/ui_release/expected_preimages.v2.json \
      --git-repo "$REVIEW_REPO" --source-package "$ISOLATED_STAGE/FRIDAY/src/friday" > v2-plan.json

This dry-run requires both exact artifact hashes/metadata, green exact workflow,
source provenance, 80 matching file hashes, current canonical preimages, and
the complete reviewed source package against the pinned Git tree and all ten
changed source SHA256s. It also requires the pinned snapshot expected values,
not a caller-rewritten baseline. No production staging or service action.
Both artifacts expire Dec29 around 16:59 UTC; expired artifacts are refused.

Five new package files absent before release:
agent/read_only_snapshots.py, agent/specialist_result_reads.py,
api/browser_vision.py, api/chat_budget.py, autonomous/owner_capabilities.py.

Modified source files: agent/mixins/cognitive.py, api/server.py,
autonomous/repair_loop.py, cognition/source_cards.py, memory/memora_client.py.
Existing daily_update.py is also validated; its dirty collaborator content
matches reviewed base cb3c987c, as does server.py preimage. All ten V2 paths
and daily_update.py have independent expected preimages.

## Scoped activation, later and separately authorized

Stage the validated whole FRIDAY/src/friday package (no runtime state, secrets,
ignored files, symlinks or ignored backups) in a brand-new immutable root-owned
directory under /opt/friday-releases/d0c2bb4b952b00907188c180ed421877dfebe595.
Stage the independently verified UI archive at sibling ui-out. Check actual
stage files against manifest again before approval. Install no canonical files.
Use synthetic scratch state and external call stubs for isolated startup on a
distinct loopback port, no real provider credentials/broker, no shared
environment or state, no real orders/voice session. Staging on a production
host or starting a candidate there remains gated. Actual running service
activation needs approval for brief API interruption and rollback.

The operator-readable exact scope for API + UI, only after all gates:

    [Service]
    Environment=PYTHONDONTWRITEBYTECODE=1
    BindReadOnlyPaths=/opt/friday-releases/d0c2bb4b952b00907188c180ed421877dfebe595/friday-src:/opt/friday_universe/FRIDAY/src/friday
    BindReadOnlyPaths=/opt/friday-releases/d0c2bb4b952b00907188c180ed421877dfebe595/ui-out:/opt/friday_universe/FRIDAY/ui/out

Both mount targets already exist; new source files live only inside service
namespace, no destination file creation. Generate and compare exact third
party/provenance manifest, re-run canonical hash gate, create only new
FRIDAY.service.d/99-reviewed-ui-export.conf (must be absent); systemd verify,
daemon-reload, restart only FRIDAY.service, then verify new PID and both
mounts in its namespace, hashes of the ten runtime files and selected hashed
public assets, public dashboard HTML, health, authenticated owner behavior,
and no voice regression. FRIDAY-Voice and every specialist remain running;
API interruption may indirectly affect active voice. Fleet and all specialist
deployments remain separate. No force push, branch reset, or dirty edits.

Rollback only removes the exact new drop-in after verifying its expected
contents, daemon-reload, restart only FRIDAY.service. Verify old canonical
public UI SHA256
8c62445128a981d633fa302770d715adf24d7a892c5a79973f076ca3e191444d,
unchanged canonical hash manifest, and health. Keep both release directories
and diagnostic evidence; no delete/rewrite canonical. No package mutation is
permitted from normal API operations; self-repair must use isolated review
worktree and approved rollout. Running package remains immutable.

For complete base procedure and audit conditions, see
docs/operations/friday_ui_immutable_release.md.
