#!/usr/bin/env bash
set -euo pipefail

UNIT_SOURCE="$(dirname -- "${BASH_SOURCE[0]}")/friday-inference-tunnel.service"
UNIT_TARGET=/etc/systemd/system/friday-inference-tunnel.service
CADDYFILE=/etc/caddy/Caddyfile
CADDY_BACKUP="/var/backups/friday-caddy-inference-$(date -u +%Y%m%dT%H%M%SZ).Caddyfile"

sudo install -m 0644 "$UNIT_SOURCE" "$UNIT_TARGET"
sudo systemctl daemon-reload
sudo systemctl enable --now friday-inference-tunnel.service

TUNNEL_READY=""
for _ in $(seq 1 12); do
    if curl --noproxy '*' -fsS -m 4 http://127.0.0.1:18001/health >/dev/null 2>&1; then
        TUNNEL_READY=yes
        break
    fi
    sleep 2
done
if [ "$TUNNEL_READY" != yes ]; then
    echo "::error::FRIDAY-Server Inference SSH tunnel did not become healthy on Oracle Server 2 loopback port 18001."
    exit 1
fi

sudo install -d -m 0700 /var/backups
sudo cp -a "$CADDYFILE" "$CADDY_BACKUP"
if ! sudo python3 - "$CADDYFILE" <<'PY'
from pathlib import Path
import os
import stat
import sys
import tempfile

path = Path(sys.argv[1])
old = "reverse_proxy 10.0.0.121:8001 {"
new = "reverse_proxy 127.0.0.1:18001 {"
content = path.read_text(encoding="utf-8")
if content.count(new) == 1 and old not in content:
    raise SystemExit(0)
if content.count(old) != 1 or new in content:
    raise SystemExit("unexpected Oracle Server 2 Caddy Inference route; refusing edit")

fd, temporary = tempfile.mkstemp(prefix=".Caddyfile.", dir=path.parent)
try:
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        output.write(content.replace(old, new, 1))
        output.flush()
        os.fsync(output.fileno())
    os.chmod(temporary, stat.S_IMODE(path.stat().st_mode))
    os.chown(temporary, path.stat().st_uid, path.stat().st_gid)
    os.replace(temporary, path)
finally:
    if os.path.exists(temporary):
        os.unlink(temporary)
PY
then
    sudo cp -a "$CADDY_BACKUP" "$CADDYFILE"
    echo "::error::Unable to apply the reviewed Inference route; restored the Caddy backup."
    exit 1
fi

if ! sudo caddy validate --config "$CADDYFILE" || ! sudo systemctl reload caddy; then
    sudo cp -a "$CADDY_BACKUP" "$CADDYFILE"
    sudo caddy validate --config "$CADDYFILE"
    sudo systemctl reload caddy
    echo "::error::Caddy rejected the Inference route; restored the previous gateway config."
    exit 1
fi

route_code=$(curl --noproxy '*' \
    --resolve friday-universe.duckdns.org:443:127.0.0.1 \
    -sS -m 8 -o /dev/null -w '%{http_code}' \
    https://friday-universe.duckdns.org/inference/health/provider-readiness || true)
if [ "$route_code" != 401 ]; then
    sudo cp -a "$CADDY_BACKUP" "$CADDYFILE"
    sudo systemctl reload caddy
    echo "::error::Inference gateway route returned HTTP ${route_code}, expected protected 401; restored previous config."
    exit 1
fi
echo "Inference gateway route verified through FRIDAY-Server tunnel (unauthenticated probe correctly returned 401)."
