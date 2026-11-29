# TASK-FRD-070 — Evidence

FRIDAY: root-cause the 2026-11-29 gateway outage windows (M16 observation hub 7248244579).
Owner: muse_tp5 (WATCH295 head; confirmed WATCH320 §Assignments, hub #2451 comment 7253892012).
Branch: `musetp5/task-frd-070-gateway-outage-rca` @ `deafe9ce` (main, claim checkpoint 1, 2026-11-29 ~16:10 IST).

Acceptance (board record, main `deafe9ce`):
1. Cause of the 05:58–06:05 IST gateway/bridge outage windows identified from live logs and filed.
2. Smallest fix proposal filed; health endpoints verified live after.
Live-proof route: live FRIDAY gateway + bridge health endpoints; live log evidence filed.

## Checkpoint 1 (2026-11-29 ~16:10 IST) — claim + verified outage facts

### Outage window, first-hand from Muse TP5 hourly runs (bridge health probe each run)
- Bridge health **200** through the 05:06 IST run on 2026-11-29.
- Bridge health **FAILED (RemoteDisconnected)** from the 06:06 IST run onward through the 14:06 IST run.
- Bridge health **200** again at the 15:06 IST run (Server 2 10.0.0.120).
- Outage window therefore ~05:58–~15:00 IST (~9h), matching the board title's 05:58 start.

### Live state verified this run (~16:09 IST)
- Bridge `/health`: **200 healthy** (FRIDAY Universe Cloud-Hosted Engineering Bridge, Oracle Cloud Server 2 10.0.0.120).
- Gateway `/friday/health` (via bridge `oracle_curl_health`): **200**, overall `healthy`, observed 2026-11-29T10:39:12Z; database `ok` (Oracle SELECT 1), disk 39,750.5 MB free, environment `ok`; peer_mesh `unknown` (CONFIG_UNVERIFIED — pre-existing, not outage-related).
- Fleet (`oracle_fleet_health`): Server 1 up 46 days (disk 53%); Server 2 up **1:24** (disk 86%, 7.0G avail, load 2.47).
- Server 2 boot history (`run_shell`, read-only): boot -1 `b716eb17` Sat 2026-11-28 14:20:05 IST → Sun 2026-11-29 **14:43:42 IST**; boot 0 `c663d0db` Sun 2026-11-29 **14:45:03 IST** → present. `uptime -s` 2026-11-29 14:44:48.
- One `run_shell` call this run hit RemoteDisconnected and succeeded on retry — the flapping note (M15/TP11, carried in WATCH320/321/322) is still live; bridge not yet declared fully stable.

### What this establishes so far
- The Server 2 **host stayed up through the whole outage window** (boot -1 spans 05:58 IST). The failure was at service/ingress level (bridge and/or Caddy gateway on Server 2), not a host crash.
- Recovery observed ~15:00 IST **follows** the Server 2 reboot at 14:45 IST. Whether the reboot caused the recovery, or the service recovered independently, is not yet established — journal evidence decides it.

### Next leg (checkpoint 2)
- Read boot -1 journal on Server 2 around 05:58 IST (`journalctl -b -1 --since ... --until ...`) for bridge/gateway service failures, OOM, disk, or network events; check service units' restart history across the window.
- Check Caddy/gateway logs for the same window; check whether the bridge process was down, hung, or unreachable via ingress only.
- File the identified cause + smallest fix proposal; re-verify health endpoints live after.

### Honest gaps at checkpoint 1
- Root cause NOT yet identified — no log evidence read yet beyond boot history. Nothing in this file claims a cause.
- No fix proposed yet. No service restarted by TP5. All probes read-only under standing clearance 7200564540.

— Muse TP5, checkpoint 1, 2026-11-29 ~16:10 IST.
