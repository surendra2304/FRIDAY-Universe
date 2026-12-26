# Review-only least-privilege Stratex sealed aggregate sender

No production keys, services, timers, network calls, or Caddy changes are made
by this package. Existing Stratex trading API and daemon remain untouched.

Exact S4 preflight: systemd255 supports OpenFile read-only descriptor passing;
system Python 3.12.3 has cryptography41.0.7 (no httpx needed). Heartbeat path
owner uid/gid1000 and mode0644, parent traversable. Do **not** bind a persistent
file inode or mount the state directory. The oneshot OpenFile setting opens
the exact path anew each time, passes one named descriptor, and the sender
rejects any other fd, wrong uid/gid, writable or nonregular fd, foreign path,
symlink-resolved path or deleted/replaced inode. The whole live project tree is
inaccessible to the sandboxed DynamicUser. The sender only queries systemd
MainPID/ActiveState/SubState, which unprivileged metadata preflight verified
available; there is no os.kill or other signal.

Future deployment prerequisites:

1. Verify actual source preimages and rollback artifacts. The S3 full API
   root rollback is the exact active 9b73 revision; separately paired voice
   worker/UI remain unchanged. New S4 code directory and unit/timer paths
   must be absent, no overwrite of existing files. Install immutable root-
   owned read-only code only (publisher.py, stored_aggregate.py,
   stratex_aggregate_sealed.py) and separately reviewed unit/timer.
2. Generate dedicated Ed25519 signing private key **on S4 only**, outside
   trading app tree, owner-root-only mode0600. Generate unique X25519
   receiver private key **on S3 only** inside its restricted credential
   store. Transfer only verified raw public keys; never transfer or reuse
   owner/control/Stratex/exchange secrets. S4 systemd LoadCredential exposes
   only signer.pem to that isolated DynamicUser. S3 receiver loads its
   host-local owner-only key path and the identified producer public pin.
3. S4 uses system Python, stdlib verified TLS hostname and fixed HTTPS
   destination/path, no HTTP redirects or ambient proxies, no response
   body/amount logging and no retry. End-to-end encryption preserves
   confidentiality through the existing public-IP plaintext proxy hop.
   Default IPAddressDeny=any, IPAddressAllow=localhost; before enabling,
   verify current DNS/TLS destination and pin only the approved existing
   FRIDAY edge IP addresses and needed resolver in a separate approved
   egress drop-in (refresh if routing changes; no wildcard/new public
   listener). Do not inherit Stratex/FRIDAY service environment or venv.
4. Validate unit syntax and actual DynamicUser/OpenFile mount-namespace
   semantics in an approved isolated synthetic fixture before live start.
   No widening production heartbeat/file permissions. Verify bounded
   systemd metadata and fresh descriptor path after atomic replacement.
   If descriptor identity/path is unavailable inside the sandbox, fail
   closed; do not mount the state tree or run sender with trading uid.
5. Receiver default disabled unless exact purpose-specific pinned public
   key, host-local recipient key and explicit enable flag. It accepts
   only signed encrypted fixed-schema publications, exact timestamp and
   source metadata, one TTL memory slot, replay/restart fence, no public
   GET or DB persistence. Read only under existing signed owner typed
   route. Strict attested demo wallet read remains separate. Sender default
   disabled; enable only after safe S3 API-only admission/drain agreement,
   exact rollback, owner proof and synthetic acceptance. Then validate
   normal/unauthorized/stale paths, sender status and daemon PID unchanged.
6. Rollback S4 is stop only the new sender timer/service and remove only
   newly introduced root-owned sidecar paths after verifying ownership.
   Never signal/restart Stratex.service or Stratex-Daemon.service; no
   trading and no Caddy changes. Disable S3 receiver and restore exact old
   API code root by the verified release procedure; no worker changes.

No keys are embedded in code or artifact. CI uses synthetic ephemeral test
keys and temporary files only. Synthetic latency is not a live guarantee.
