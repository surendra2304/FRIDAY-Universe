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
inaccessible to the sandboxed DynamicUser. The live DynamicUser D-Bus query failed closed; sender now reads only the
fixed root-owned, read-only nondelegated daemon-unit cgroup. Actual host
preflight independently matched that unit's sole PID to systemd MainPID,
active/running; each sender read requires a coherent sole populated,
unfrozen member both before and after heartbeat capture. This is unit
membership evidence, not a fresh systemd MainPID claim. No bus, signal or
privileged helper. The active atomic writer publishes ISO timestamp and
finite numeric updated_at epoch; both and FD mtime must cohere and be fresh.
Pulse publication is never treated as the underlying wallet observation.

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
   only signer.pem to that isolated DynamicUser. On actual S4 systemd255,
   the credential directory is root:root 0550 and file root:root 0440
   on a read-only mount, with exact ACL granting the named current DynamicUser
   r-x/read and denying group object/other. The dedicated sender loader checks
   those exact ACLs, path, metadata, no symlink and read-only mount; the generic
   S3 private loader is unchanged. S3 receiver loads its
   host-local owner-only key path and the identified producer public pin.
3. S4 uses system Python, stdlib verified TLS hostname and fixed HTTPS
   destination/path, no HTTP redirects or ambient proxies, no response
   body/amount logging and no retry. End-to-end encryption preserves
   confidentiality through the existing public-IP plaintext proxy hop.
   Default IPAddressDeny=any; exact verified current FRIDAY edge
   140.245.243.168/32 and localhost only. DNS resolver verified local
   127.0.0.53. Recheck DNS/TLS destination before enabling, and fail closed
   if it changes (no wildcard/new listener). Do not inherit trading
   service environment or venv.
4. Actual S4 dummy DynamicUser/OpenFile/LoadCredential mount-namespace
   fixture passed two fresh atomic generations, exact FD reader and ACL loader,
   denied sibling paths and unrelated unprivileged UID read. No real key or
   sender used. Reverify the exact staged unit and unchanged host ACL semantics
   before any live start.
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
