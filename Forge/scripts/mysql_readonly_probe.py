#!/usr/bin/env python3
"""TASK-P22-555: stdlib-only MySQL read-only probe (Forge blocker tool).

Blocker (TASK-DB-001, Muse 6, P1): the live Stratex MySQL HeatWave
verification leg cannot run because Oracle Server 1 and Server 2 have no
MySQL/MariaDB CLI and no Python MySQL driver, and the owner freeze forbids
installs. The HeatWave endpoint itself is reachable from both hosts
(TCP 10.0.0.182:3306, MySQL 8.0.26-cloud handshake, verified 2026-12-04).

This tool speaks just enough of the MySQL client/server text protocol with
the Python standard library only (socket/hashlib/struct) to authenticate
(mysql_native_password and caching_sha2_password fast path) and run
read-only queries. No install, no third-party driver, no writes:

- Statement guard: a single SELECT / SHOW / DESCRIBE / EXPLAIN statement
  only; multi-statements, INTO OUTFILE/DUMPFILE, and locking clauses
  (FOR UPDATE / FOR SHARE / LOCK IN SHARE MODE) are refused before any
  bytes are sent.
- Credentials come from the environment only (MYSQL_PROBE_PASSWORD, or a
  fleet credentials file parsed server-side via MYSQL_CREDENTIALS_FILE);
  passwords, salts, and auth tokens are never printed, logged, or placed
  in argv.
- Output is JSON on stdout: server version, per-table row counts
  (--tables) or capped result rows (--query).

Exit codes: 0 ok, 2 usage/guard refusal, 3 connect/auth failure,
4 query failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import socket
import struct
import sys

# Capability flags (MySQL client/server protocol).
CLIENT_LONG_PASSWORD = 0x00000001
CLIENT_FOUND_ROWS = 0x00000002
CLIENT_LONG_FLAG = 0x00000004
CLIENT_CONNECT_WITH_DB = 0x00000008
CLIENT_PROTOCOL_41 = 0x00000200
CLIENT_TRANSACTIONS = 0x00002000
CLIENT_SECURE_CONNECTION = 0x00008000
CLIENT_PLUGIN_AUTH = 0x00080000
CLIENT_PLUGIN_AUTH_LENENC_CLIENT_DATA = 0x00200000

CHARSET_UTF8MB4_GENERAL_CI = 45
MAX_PACKET = 16 * 1024 * 1024

_READONLY_START = re.compile(r"^\s*(SELECT|SHOW|DESCRIBE|DESC|EXPLAIN)\b", re.IGNORECASE)
_FORBIDDEN = (
    re.compile(r"\bINTO\s+(OUTFILE|DUMPFILE)\b", re.IGNORECASE),
    re.compile(r"\bFOR\s+UPDATE\b", re.IGNORECASE),
    re.compile(r"\bFOR\s+SHARE\b", re.IGNORECASE),
    re.compile(r"\bLOCK\s+IN\s+SHARE\s+MODE\b", re.IGNORECASE),
)


class ProbeError(Exception):
    def __init__(self, message: str, code: int = 3):
        super().__init__(message)
        self.code = code


# ---------------------------------------------------------------------------
# Length-encoded integers / strings
# ---------------------------------------------------------------------------

def lenenc_int_encode(value: int) -> bytes:
    if value < 0xFB:
        return bytes([value])
    if value < 0x10000:
        return b"\xfc" + struct.pack("<H", value)
    if value < 0x1000000:
        return b"\xfd" + value.to_bytes(3, "little")
    return b"\xfe" + struct.pack("<Q", value)


def lenenc_int_decode(data: bytes, pos: int) -> tuple[int | None, int]:
    first = data[pos]
    if first < 0xFB:
        return first, pos + 1
    if first == 0xFB:
        return None, pos + 1  # NULL
    if first == 0xFC:
        return struct.unpack_from("<H", data, pos + 1)[0], pos + 3
    if first == 0xFD:
        return int.from_bytes(data[pos + 1 : pos + 4], "little"), pos + 4
    return struct.unpack_from("<Q", data, pos + 1)[0], pos + 9


def lenenc_str_decode(data: bytes, pos: int) -> tuple[bytes | None, int]:
    length, pos = lenenc_int_decode(data, pos)
    if length is None:
        return None, pos
    return data[pos : pos + length], pos + length


# ---------------------------------------------------------------------------
# Auth scrambles
# ---------------------------------------------------------------------------

def native_password_token(password: str, salt: bytes) -> bytes:
    if not password:
        return b""
    stage1 = hashlib.sha1(password.encode()).digest()
    stage2 = hashlib.sha1(stage1).digest()
    stage3 = hashlib.sha1(salt + stage2).digest()
    return bytes(a ^ b for a, b in zip(stage1, stage3))


def caching_sha2_scramble(password: str, salt: bytes) -> bytes:
    if not password:
        return b""
    stage1 = hashlib.sha256(password.encode()).digest()
    stage2 = hashlib.sha256(stage1).digest()
    stage3 = hashlib.sha256(stage2 + salt).digest()
    return bytes(a ^ b for a, b in zip(stage1, stage3))


def auth_response(plugin: str, password: str, salt: bytes) -> bytes:
    if plugin == "mysql_native_password":
        return native_password_token(password, salt)
    if plugin == "caching_sha2_password":
        return caching_sha2_scramble(password, salt)
    raise ProbeError(
        f"unsupported auth plugin {plugin!r}: this probe supports "
        "mysql_native_password and caching_sha2_password (fast path)",
        code=3,
    )


# ---------------------------------------------------------------------------
# Read-only statement guard
# ---------------------------------------------------------------------------

def guard_readonly(sql: str) -> str:
    statement = sql.strip()
    if statement.endswith(";"):
        statement = statement[:-1].strip()
    if not statement:
        raise ProbeError("empty statement refused", code=2)
    if ";" in statement:
        raise ProbeError("multi-statement input refused (read-only probe)", code=2)
    if not _READONLY_START.match(statement):
        raise ProbeError(
            "statement refused: only SELECT/SHOW/DESCRIBE/EXPLAIN run "
            "through this read-only probe",
            code=2,
        )
    for pattern in _FORBIDDEN:
        if pattern.search(statement):
            raise ProbeError(
                f"statement refused: forbidden clause {pattern.pattern!r}",
                code=2,
            )
    return statement


# ---------------------------------------------------------------------------
# Wire protocol
# ---------------------------------------------------------------------------

class MySQLReadOnly:
    def __init__(self, host: str, port: int, user: str, password: str,
                 database: str | None, timeout: float = 20.0):
        self.host = host
        self.port = port
        self.user = user
        self._password = password
        self.database = database
        self.timeout = timeout
        self.sock: socket.socket | None = None
        self.seq = 0
        self.server_version = ""

    # -- packet IO -------------------------------------------------------
    def _read_exact(self, n: int) -> bytes:
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ProbeError("connection closed by server", code=3)
            buf += chunk
        return buf

    def _read_packet(self) -> bytes:
        header = self._read_exact(4)
        length = int.from_bytes(header[:3], "little")
        self.seq = header[3]
        if length == 0xFFFFFF:  # multi-packet continuation (rare here)
            parts = [self._read_exact(length)]
            while length == 0xFFFFFF:
                header = self._read_exact(4)
                length = int.from_bytes(header[:3], "little")
                self.seq = header[3]
                parts.append(self._read_exact(length))
            return b"".join(parts)
        return self._read_exact(length)

    def _send_packet(self, payload: bytes) -> None:
        self.seq = (self.seq + 1) % 256
        header = len(payload).to_bytes(3, "little") + bytes([self.seq])
        self.sock.sendall(header + payload)

    # -- handshake -------------------------------------------------------
    @staticmethod
    def parse_handshake(data: bytes) -> dict:
        if data and data[0] == 0xFF:
            raise ProbeError(f"server refused connection: {_err_text(data)}", code=3)
        pos = 0
        protocol = data[pos]; pos += 1
        end = data.index(b"\x00", pos)
        version = data[pos:end].decode("utf-8", "replace"); pos = end + 1
        pos += 4  # connection id
        salt1 = data[pos : pos + 8]; pos += 8
        pos += 1  # filler
        cap_low = struct.unpack_from("<H", data, pos)[0]; pos += 2
        salt = salt1
        plugin = "mysql_native_password"
        if pos < len(data):
            pos += 1  # charset
            pos += 2  # status
            cap_high = struct.unpack_from("<H", data, pos)[0]; pos += 2
            caps = cap_low | (cap_high << 16)
            auth_len = data[pos]; pos += 1
            pos += 10  # reserved
            part2_len = max(13, auth_len - 8) if caps & CLIENT_SECURE_CONNECTION else 0
            if part2_len:
                salt2 = data[pos : pos + part2_len].split(b"\x00")[0]
                salt = salt1 + salt2
                pos += part2_len
            if caps & CLIENT_PLUGIN_AUTH and pos < len(data):
                plugin = data[pos:].split(b"\x00")[0].decode("utf-8", "replace")
        else:
            caps = cap_low
        return {
            "protocol": protocol,
            "server_version": version,
            "salt": salt.rstrip(b"\x00"),
            "capabilities": caps,
            "auth_plugin": plugin,
        }

    def connect(self) -> None:
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self.sock.settimeout(self.timeout)
        self.seq = -1
        hs = self.parse_handshake(self._read_packet())
        self.server_version = hs["server_version"]
        self._authenticate(hs)

    def _authenticate(self, hs: dict) -> None:
        caps = (
            CLIENT_LONG_PASSWORD
            | CLIENT_PROTOCOL_41
            | CLIENT_TRANSACTIONS
            | CLIENT_SECURE_CONNECTION
            | CLIENT_PLUGIN_AUTH
            | CLIENT_PLUGIN_AUTH_LENENC_CLIENT_DATA
        )
        if self.database:
            caps |= CLIENT_CONNECT_WITH_DB
        caps &= hs["capabilities"] | CLIENT_PROTOCOL_41
        plugin = hs["auth_plugin"]
        token = auth_response(plugin, self._password, hs["salt"])
        payload = struct.pack("<I", caps)
        payload += struct.pack("<I", MAX_PACKET)
        payload += bytes([CHARSET_UTF8MB4_GENERAL_CI])
        payload += b"\x00" * 23
        payload += self.user.encode() + b"\x00"
        payload += lenenc_int_encode(len(token)) + token
        if self.database:
            payload += self.database.encode() + b"\x00"
        payload += plugin.encode() + b"\x00"
        self._send_packet(payload)
        self._auth_result(plugin)

    def _auth_result(self, plugin: str) -> None:
        packet = self._read_packet()
        if not packet:
            raise ProbeError("empty auth reply", code=3)
        marker = packet[0]
        if marker == 0x00:  # OK
            return
        if marker == 0xFF:
            raise ProbeError(f"authentication failed: {_err_text(packet)}", code=3)
        if marker == 0xFE:  # AuthSwitchRequest
            end = packet.index(b"\x00", 1)
            new_plugin = packet[1:end].decode("utf-8", "replace")
            salt = packet[end + 1 :].rstrip(b"\x00")
            token = auth_response(new_plugin, self._password, salt)
            self._send_packet(token)
            self._auth_result(new_plugin)
            return
        if marker == 0x01:  # AuthMoreData (caching_sha2_password)
            if len(packet) >= 2 and packet[1] == 0x03:
                # Fast auth succeeded; an OK packet follows.
                follow = self._read_packet()
                if follow and follow[0] == 0x00:
                    return
                if follow and follow[0] == 0xFF:
                    raise ProbeError(
                        f"authentication failed: {_err_text(follow)}", code=3
                    )
                raise ProbeError("unexpected packet after fast-auth success", code=3)
            if len(packet) >= 2 and packet[1] == 0x04:
                raise ProbeError(
                    "caching_sha2_password full authentication required "
                    "(server cache cold): warm the cache with one login "
                    "from a host with a MySQL client, then re-run; this "
                    "probe never sends a clear password",
                    code=3,
                )
            raise ProbeError("unexpected AuthMoreData reply", code=3)
        raise ProbeError(f"unexpected auth reply marker 0x{marker:02x}", code=3)

    # -- queries ---------------------------------------------------------
    def query(self, sql: str, max_rows: int = 200) -> dict:
        statement = guard_readonly(sql)
        self.seq = -1
        self._send_packet(b"\x03" + statement.encode())
        first = self._read_packet()
        if first and first[0] == 0xFF:
            raise ProbeError(f"query failed: {_err_text(first)}", code=4)
        if first and first[0] == 0x00:  # OK (no resultset)
            return {"columns": [], "rows": [], "row_count": 0, "truncated": False}
        col_count, _ = lenenc_int_decode(first, 0)
        columns = []
        for _ in range(col_count or 0):
            columns.append(_column_name(self._read_packet()))
        _expect_eof(self._read_packet())  # column-definition EOF
        rows: list[list] = []
        total = 0
        while True:
            packet = self._read_packet()
            if packet and packet[0] == 0xFE and len(packet) < 9:
                break  # terminating EOF
            if packet and packet[0] == 0xFF:
                raise ProbeError(f"query failed mid-result: {_err_text(packet)}", code=4)
            total += 1
            if len(rows) < max_rows:
                rows.append(_decode_row(packet, col_count or 0))
        return {
            "columns": columns,
            "rows": rows,
            "row_count": total,
            "truncated": total > len(rows),
        }

    def close(self) -> None:
        if self.sock is not None:
            try:
                self.seq = -1
                self._send_packet(b"\x01")  # COM_QUIT
            except Exception:
                pass
            self.sock.close()
            self.sock = None


def _err_text(packet: bytes) -> str:
    if len(packet) >= 9 and packet[0] == 0xFF:
        code = struct.unpack_from("<H", packet, 1)[0]
        state = packet[4:9].decode("ascii", "replace") if packet[3:4] == b"#" else ""
        message = packet[9:].decode("utf-8", "replace")
        return f"[{code} {state}] {message}".strip()
    return packet[:120].decode("utf-8", "replace")


def _column_name(packet: bytes) -> str:
    pos = 0
    fields = []
    for _ in range(6):  # catalog, schema, table, org_table, name, org_name
        value, pos = lenenc_str_decode(packet, pos)
        fields.append(value.decode("utf-8", "replace") if value else "")
    return fields[4]


def _expect_eof(packet: bytes) -> None:
    if packet and packet[0] == 0xFF:
        raise ProbeError(f"query failed: {_err_text(packet)}", code=4)
    if not (packet and packet[0] == 0xFE and len(packet) < 9):
        raise ProbeError("expected EOF packet after column definitions", code=4)


def _decode_row(packet: bytes, col_count: int) -> list:
    pos = 0
    row = []
    for _ in range(col_count):
        value, pos = lenenc_str_decode(packet, pos)
        row.append(None if value is None else value.decode("utf-8", "replace"))
    return row


# ---------------------------------------------------------------------------
# Credential loading (values never printed)
# ---------------------------------------------------------------------------

def load_credentials(env: dict | None = None) -> dict:
    env = os.environ if env is None else env
    creds = {
        "host": env.get("MYSQL_PROBE_HOST", "10.0.0.182"),
        "port": int(env.get("MYSQL_PROBE_PORT", "3306")),
        "user": env.get("MYSQL_PROBE_USER", ""),
        "password": env.get("MYSQL_PROBE_PASSWORD", ""),
        "database": env.get("MYSQL_PROBE_DB") or None,
    }
    cred_file = env.get("MYSQL_CREDENTIALS_FILE")
    if cred_file and not creds["password"]:
        prefix = env.get("MYSQL_CREDENTIALS_PREFIX", "MYSQL_STRATEX_")
        parsed = _parse_env_file(cred_file)
        creds["user"] = creds["user"] or parsed.get(prefix + "USER", "")
        creds["password"] = parsed.get(prefix + "PASSWORD", "")
        creds["database"] = creds["database"] or parsed.get(prefix + "DB") or None
        creds["host"] = env.get("MYSQL_PROBE_HOST") or parsed.get("MYSQL_HOST", creds["host"])
        if "MYSQL_PORT" in parsed and "MYSQL_PROBE_PORT" not in env:
            creds["port"] = int(parsed["MYSQL_PORT"])
    if not creds["user"] or not creds["password"]:
        raise ProbeError(
            "credentials missing: set MYSQL_PROBE_USER/MYSQL_PROBE_PASSWORD "
            "or MYSQL_CREDENTIALS_FILE (fleet credentials file)",
            code=2,
        )
    return creds


def _parse_env_file(path: str) -> dict:
    found = {}
    pattern = re.compile(r"^\s*(MYSQL_[A-Z_]+)\s*=\s*(.+?)\s*$")
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            match = pattern.match(line)
            if match:
                found[match.group(1)] = match.group(2).strip().strip('"').strip("'")
    return found


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MySQL read-only probe (stdlib only)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--tables", action="store_true",
                       help="list tables with row counts")
    group.add_argument("--query", metavar="SQL", help="one read-only statement")
    parser.add_argument("--max-rows", type=int, default=200)
    parser.add_argument("--timeout", type=float, default=20.0)
    args = parser.parse_args(argv)
    try:
        creds = load_credentials()
        client = MySQLReadOnly(
            creds["host"], creds["port"], creds["user"], creds["password"],
            creds["database"], timeout=args.timeout,
        )
        try:
            client.connect()
            out: dict = {
                "server_version": client.server_version,
                "database": creds["database"],
            }
            if args.tables:
                tables = client.query("SHOW TABLES", max_rows=1000)
                counts = {}
                for row in tables["rows"]:
                    name = row[0]
                    safe = name.replace("`", "``")
                    counted = client.query(
                        f"SELECT COUNT(*) FROM `{safe}`", max_rows=1
                    )
                    counts[name] = int(counted["rows"][0][0])
                out["tables"] = counts
            else:
                out["result"] = client.query(args.query, max_rows=args.max_rows)
        finally:
            client.close()
    except ProbeError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return exc.code
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
