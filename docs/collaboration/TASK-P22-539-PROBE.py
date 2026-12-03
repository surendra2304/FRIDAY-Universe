#!/usr/bin/env python3
"""TASK-P22-539 — S2 disk-growth investigation probes (read-only).

Run via the FRIDAY Cloud Engineering Bridge `run_shell` tool, server 2
(Oracle Server 2, hostname friday-universe-vnic-2). Both blocks are
read-only: df/du/find/journalctl/lsof/systemctl reads only, no writes,
no deletes. Probe 1 hit the bridge 300s cap at `docker system df`;
probe 2 re-runs the missing sections without docker.
"""

PROBE_1 = r"""
date -u; hostname; uptime
echo "=== df ==="
df -h / /opt /var /home /tmp 2>/dev/null
df -i / 2>/dev/null
echo "=== top-level du (one filesystem) ==="
du -x -d1 / 2>/dev/null | sort -h | tail -n 15
echo "=== /opt/friday_universe du d2 ==="
du -x -d2 /opt/friday_universe 2>/dev/null | sort -h | tail -n 25
echo "=== /var du d2 ==="
du -x -d2 /var 2>/dev/null | sort -h | tail -n 20
echo "=== /home du d2 ==="
du -x -d2 /home 2>/dev/null | sort -h | tail -n 15
echo "=== journal disk usage ==="
journalctl --disk-usage 2>&1 | head -n 3
echo "=== docker (read-only) ==="
command -v docker >/dev/null && docker system df 2>&1 | head -n 10 || echo "docker absent or not permitted"
echo "=== largest files >200M (bounded) ==="
timeout 90 find /opt /var /home /srv -xdev -type f -size +200M -printf '%s %p\n' 2>/dev/null | sort -nr | head -n 30 | awk '{printf "%.2fG %s\n", $1/1073741824, substr($0, index($0,$2))}'
echo "=== large files modified in last 48h >50M ==="
timeout 90 find /opt /var /home /srv -xdev -type f -size +50M -mtime -2 -printf '%s %TY-%Tm-%Td %p\n' 2>/dev/null | sort -nr | head -n 30 | awk '{printf "%.2fG %s %s\n", $1/1073741824, $2, substr($0, index($0,$3))}'
echo "=== deleted-but-open files ==="
(lsof +L1 2>/dev/null | head -n 15) || echo "lsof unavailable/unpermitted"
echo "=== log sizes ==="
du -sh /var/log/* 2>/dev/null | sort -h | tail -n 15
"""

PROBE_2 = r"""
date -u; hostname
echo "=== swap / root files ==="
ls -lh /swapfile /swap.img 2>/dev/null; free -h | head -n 3
ls -lh / | grep -E '^-' | head -n 20
echo "=== df again ==="
df -h /
echo "=== sudo check ==="
sudo -n true 2>/dev/null && echo "sudo-nopass OK" || echo "sudo-nopass unavailable"
echo "=== top-level du with sudo if available ==="
sudo -n du -x -d1 / 2>/dev/null | sort -h | tail -n 15 || echo "sudo du unavailable"
echo "=== /tmp top consumers ==="
du -s /tmp/* /tmp/.[!.]* 2>/dev/null | sort -n | tail -n 20 | awk '{printf "%.2fG %s\n", $1/1048576, substr($0, index($0,$2))}'
echo "=== largest files >300M in /opt /var /home /tmp (bounded 60s) ==="
timeout 60 find /opt /var /home /tmp -xdev -type f -size +300M -printf '%s %p\n' 2>/dev/null | sort -nr | head -n 25 | awk '{printf "%.2fG %s\n", $1/1073741824, substr($0, index($0,$2))}'
echo "=== files >100M modified last 48h (bounded 60s) ==="
timeout 60 find /opt /var /home /tmp -xdev -type f -size +100M -mtime -2 -printf '%s %TY-%Tm-%TdT%TH:%TM %p\n' 2>/dev/null | sort -nr | head -n 25 | awk '{printf "%.2fG %s %s\n", $1/1073741824, $2, substr($0, index($0,$3))}'
echo "=== deleted-but-open ==="
(sudo -n lsof +L1 2>/dev/null || lsof +L1 2>/dev/null) | head -n 20 || echo "lsof unavailable/unpermitted"
echo "=== disk guard state ==="
cat /var/lib/friday-universe/disk-guard-state.json 2>/dev/null || echo "no guard state file"
systemctl is-active disk-guard.timer 2>&1; systemctl is-enabled disk-guard.timer 2>&1
echo "=== /var/log newest ==="
ls -lt /var/log | head -n 12
"""

if __name__ == "__main__":
    print(PROBE_1)
    print(PROBE_2)
