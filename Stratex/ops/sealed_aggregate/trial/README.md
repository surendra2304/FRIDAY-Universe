# Bounded pulse-aligned trial overlay (review only)

This overlay changes **no publisher, heartbeat reader, codec, Stratex API,
daemon, trading state, receipt wire schema or existing timer cadence**. It adds
a manually started path trigger with the independent existing 15-second
OnUnitInactiveSec timer as fallback; both bind the exact same Type=oneshot
service. The path is not boot-enableable, the timer must remain disabled at
boot, and all three units have a root-owned /run trial marker condition.
No marker survives reboot. The existing config enable0 gate remains
independent.

Active daemon source defaults to 15-second pulses; metadata confirmed no
STRATEX_HEARTBEAT_PULSE_SECONDS override for live PID833796. The source also
flushes on a new snapshot, atomically replacing the file. Eight path triggers
per 60 seconds bound overhead and allow normal four pulses plus bursts.
The systemd255 path fails independently at its trigger limit; the timer
keeps using the same serialized service. Do not reset a failed path
automatically. The publisher's strict deleted-inode, freshness, independent
cgroup PID and encrypted transport checks stay unchanged.

## Controlled stage and rollback
1. Verify exact current cf70ee29 six-file tree and installed service/timer
   hashes, sender inactive, timer paused under current approved maintenance,
   no source/config/daemon change. Preserve original current 23:00:51 IST
   stop guard. Never extend that deadline.
2. Stage these overlay files separately root-owned/read-only; do not change
   old publisher files. Verify exact unit paths/absence and validate units.
3. Before marker creation, schedule and verify a second independent root
   transient expiry timer running this exact expire_trial.py, with enough
   reserve to finish before the existing deadline (at least 45 seconds).
   Preserve original guard until after bounded trial ends. Confirm actual
   next expiry and inactive absence of marker. No boot enable.
4. Create root-owned mode0700 /run/stratex-sealed-aggregate-trial and root
   mode0400 enabled marker, only if approved and S3 fresh receiver healthy.
   Use current exact config/recipient pin; do not generate or transfer keys.
   Start existing timer then path manually. Verify both active, exact same
   sender Unit; confirm ACK and independent S3 204. If any preflight fails,
   stop new path/timer, remove marker, disable exact config, stop sender.
5. Rollback or expiry: guard stops both trigger units, removes marker,
   atomically disables exact root-only config and stops only sender. Verify
   all inactive/failed, config0, no new receipt, both trading PIDs unchanged.
   Remove only exact overlay files/drop-ins after verified inactivity; old
   publisher and timer files remain byte-identical. A fallback-only resume
   must be separately approved and occur strictly before original deadline.

## Actual host synthetic proof (2026-12-25)
- Six dummy atomic replacements through systemd255 PathChanged, exact
  DynamicUser/OpenFile read-only source FD and inaccessible sibling, no
  network: six independent accepted generations, age 0.159–0.948 s.
- 30-write rapid burst coalesced to two starts; strict deleted-inode guard
  rejected rather than using stale data.
- Actual synthetic same-service timer and path, marker/source conditions:
  both negative conditions prevented activation, concurrent trigger
  produced one start, max active one. Intentional path limit (2/60s)
  hit; timer survived and independently read dummy generation99.
- Independent synthetic stop guard stopped both triggers, removed marker,
  set config0, stopped sender; further atomic write produced no activation.
  All dummy units/scripts removed. No live path unit or data transfer.
