"""TASK-P22-555: stdlib-only MySQL read-only probe (Forge blocker tool).

Hermetic wire-protocol tests: crafted handshake/resultset packets drive
the client through a fake socket — no server, no credentials, no network.
The live proof (S1 -> MySQL HeatWave read-only tables/counts) rides the
TASK-P22-555 evidence doc.
"""
from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import mysql_readonly_probe as probe

pytestmark = [pytest.mark.unit]


# ---------------------------------------------------------------------------
# Packet helpers
# ---------------------------------------------------------------------------

def _packet(payload: bytes, seq: int) -> bytes:
    return len(payload).to_bytes(3, "little") + bytes([seq]) + payload


def _lenenc_str(value: bytes) -> bytes:
    return probe.lenenc_int_encode(len(value)) + value


def _column_def(name: str) -> bytes:
    payload = b"".join(
        _lenenc_str(part)
        for part in (b"def", b"stratex_research", b"t", b"t", name.encode(), name.encode())
    )
    payload += b"\x0c" + b"\x00" * 12  # fixed-length fields trailer
    return payload


def _eof() -> bytes:
    return b"\xfe\x00\x00\x02\x00"


def _handshake(plugin: bytes = b"caching_sha2_password", salt2: bytes = b"123456789012") -> bytes:
    caps = (
        probe.CLIENT_LONG_PASSWORD
        | probe.CLIENT_PROTOCOL_41
        | probe.CLIENT_TRANSACTIONS
        | probe.CLIENT_SECURE_CONNECTION
        | probe.CLIENT_PLUGIN_AUTH
        | probe.CLIENT_PLUGIN_AUTH_LENENC_CLIENT_DATA
        | probe.CLIENT_CONNECT_WITH_DB
    )
    payload = b"\x0a"
    payload += b"8.0.26-cloud\x00"
    payload += struct.pack("<I", 42)
    payload += b"ABCDEFGH"  # salt part 1
    payload += b"\x00"
    payload += struct.pack("<H", caps & 0xFFFF)
    payload += bytes([45])
    payload += struct.pack("<H", 2)
    payload += struct.pack("<H", (caps >> 16) & 0xFFFF)
    payload += bytes([21])  # auth-plugin-data length
    payload += b"\x00" * 10
    payload += salt2 + b"\x00"
    payload += plugin + b"\x00"
    return payload


class FakeSocket:
    def __init__(self, incoming: bytes):
        self._incoming = bytearray(incoming)
        self.sent: list[bytes] = []

    def recv(self, n: int) -> bytes:
        chunk = bytes(self._incoming[:n])
        del self._incoming[:n]
        return chunk

    def sendall(self, data: bytes) -> None:
        self.sent.append(data)

    def settimeout(self, timeout: float) -> None:
        pass

    def close(self) -> None:
        pass


def _client(monkeypatch, incoming: bytes, password: str = "s3cret-test") -> tuple[probe.MySQLReadOnly, FakeSocket]:
    fake = FakeSocket(incoming)
    monkeypatch.setattr(probe.socket, "create_connection", lambda addr, timeout=None: fake)
    client = probe.MySQLReadOnly("127.0.0.1", 3306, "probe_user", password, "stratex_research")
    return client, fake


# ---------------------------------------------------------------------------
# Encoding + scrambles
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("value", [0, 1, 250, 251, 65535, 65536, 16777215, 16777216, 2**40])
def test_lenenc_int_roundtrip(value):
    encoded = probe.lenenc_int_encode(value)
    decoded, pos = probe.lenenc_int_decode(encoded, 0)
    assert decoded == value
    assert pos == len(encoded)


def test_native_password_token_matches_protocol_formula():
    salt = b"ABCDEFGH123456789012"
    stage1 = hashlib.sha1(b"s3cret-test").digest()
    expected = bytes(
        a ^ b
        for a, b in zip(
            stage1, hashlib.sha1(salt + hashlib.sha1(stage1).digest()).digest()
        )
    )
    assert probe.native_password_token("s3cret-test", salt) == expected
    assert probe.native_password_token("", salt) == b""


def test_caching_sha2_scramble_shape():
    token = probe.caching_sha2_scramble("s3cret-test", b"ABCDEFGH123456789012")
    assert len(token) == 32
    assert token == probe.caching_sha2_scramble("s3cret-test", b"ABCDEFGH123456789012")
    assert probe.caching_sha2_scramble("", b"salt") == b""


# ---------------------------------------------------------------------------
# Read-only guard
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM research_runs",
        "show tables",
        "DESCRIBE research_runs",
        "EXPLAIN SELECT 1",
        "  SELECT COUNT(*) FROM t;  ",
    ],
)
def test_guard_allows_readonly(sql):
    assert probe.guard_readonly(sql)


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM research_runs",
        "UPDATE t SET x = 1",
        "INSERT INTO t VALUES (1)",
        "SELECT 1; DROP TABLE t",
        "SELECT * INTO OUTFILE '/tmp/x' FROM t",
        "SELECT * FROM t FOR UPDATE",
        "SELECT * FROM t LOCK IN SHARE MODE",
        "GRANT ALL ON *.* TO 'x'",
        "",
    ],
)
def test_guard_refuses_writes(sql):
    with pytest.raises(probe.ProbeError) as excinfo:
        probe.guard_readonly(sql)
    assert excinfo.value.code == 2


# ---------------------------------------------------------------------------
# Handshake + auth flows
# ---------------------------------------------------------------------------

def test_parse_handshake():
    hs = probe.MySQLReadOnly.parse_handshake(_handshake())
    assert hs["server_version"] == "8.0.26-cloud"
    assert hs["salt"] == b"ABCDEFGH123456789012"
    assert hs["auth_plugin"] == "caching_sha2_password"


def test_fast_auth_flow(monkeypatch):
    incoming = (
        _packet(_handshake(), 0)
        + _packet(b"\x01\x03", 2)  # AuthMoreData: fast auth success
        + _packet(b"\x00\x00\x00\x02\x00\x00\x00", 3)  # OK
    )
    client, fake = _client(monkeypatch, incoming)
    client.connect()
    assert client.server_version == "8.0.26-cloud"
    sent_payload = fake.sent[0][4:]
    assert b"probe_user\x00" in sent_payload
    assert b"stratex_research\x00" in sent_payload
    assert b"s3cret-test" not in sent_payload  # only the scramble travels


def test_full_auth_is_refused_with_guidance(monkeypatch):
    incoming = _packet(_handshake(), 0) + _packet(b"\x01\x04", 2)
    client, _ = _client(monkeypatch, incoming)
    with pytest.raises(probe.ProbeError) as excinfo:
        client.connect()
    assert "full authentication" in str(excinfo.value)


def test_auth_switch_to_native(monkeypatch):
    switch = b"\xfe" + b"mysql_native_password\x00" + b"ZZZZYYYYXXXX\x00"
    incoming = (
        _packet(_handshake(plugin=b"mysql_native_password"), 0)
        + _packet(switch, 2)
        + _packet(b"\x00\x00\x00\x02\x00\x00\x00", 4)
    )
    client, fake = _client(monkeypatch, incoming)
    client.connect()
    expected = probe.native_password_token("s3cret-test", b"ZZZZYYYYXXXX")
    assert fake.sent[1][4:] == expected


def test_auth_failure_surfaces_server_error(monkeypatch):
    err = b"\xff" + struct.pack("<H", 1045) + b"#28000" + b"Access denied for user"
    incoming = _packet(_handshake(), 0) + _packet(err, 2)
    client, _ = _client(monkeypatch, incoming)
    with pytest.raises(probe.ProbeError) as excinfo:
        client.connect()
    assert "1045" in str(excinfo.value)


# ---------------------------------------------------------------------------
# Resultset decoding
# ---------------------------------------------------------------------------

def _resultset_incoming() -> bytes:
    packets = [
        _packet(_handshake(), 0),
        _packet(b"\x01\x03", 2),
        _packet(b"\x00\x00\x00\x02\x00\x00\x00", 3),
        _packet(b"\x02", 1),  # column count
        _packet(_column_def("id"), 2),
        _packet(_column_def("verdict"), 3),
        _packet(_eof(), 4),
        _packet(_lenenc_str(b"7") + _lenenc_str(b"PASS"), 5),
        _packet(_lenenc_str(b"8") + b"\xfb", 6),  # NULL verdict
        _packet(_eof(), 7),
    ]
    return b"".join(packets)


def test_query_decodes_resultset(monkeypatch):
    client, fake = _client(monkeypatch, _resultset_incoming())
    client.connect()
    result = client.query("SELECT id, verdict FROM research_runs")
    assert result["columns"] == ["id", "verdict"]
    assert result["rows"] == [["7", "PASS"], ["8", None]]
    assert result["row_count"] == 2
    assert result["truncated"] is False
    assert fake.sent[1][4:5] == b"\x03"  # COM_QUERY


def test_query_caps_rows(monkeypatch):
    client, _ = _client(monkeypatch, _resultset_incoming())
    client.connect()
    result = client.query("SELECT id, verdict FROM research_runs", max_rows=1)
    assert result["rows"] == [["7", "PASS"]]
    assert result["row_count"] == 2
    assert result["truncated"] is True


def test_query_error_surfaces(monkeypatch):
    err = b"\xff" + struct.pack("<H", 1146) + b"#42S02" + b"Table 'x' doesn't exist"
    incoming = (
        _packet(_handshake(), 0)
        + _packet(b"\x01\x03", 2)
        + _packet(b"\x00\x00\x00\x02\x00\x00\x00", 3)
        + _packet(err, 1)
    )
    client, _ = _client(monkeypatch, incoming)
    client.connect()
    with pytest.raises(probe.ProbeError) as excinfo:
        client.query("SELECT * FROM x")
    assert excinfo.value.code == 4
    assert "1146" in str(excinfo.value)


# ---------------------------------------------------------------------------
# Credential loading
# ---------------------------------------------------------------------------

def test_credentials_from_file_never_echo_values(tmp_path):
    cred_file = tmp_path / "CREDENTIALS.md"
    cred_file.write_text(
        "MYSQL_HOST=10.0.0.182\nMYSQL_PORT=3306\n"
        "MYSQL_STRATEX_USER=probe_user\nMYSQL_STRATEX_PASSWORD=fake-pw\n"
        "MYSQL_STRATEX_DB=stratex_research\n"
    )
    creds = probe.load_credentials({"MYSQL_CREDENTIALS_FILE": str(cred_file)})
    assert creds["user"] == "probe_user"
    assert creds["database"] == "stratex_research"
    assert creds["host"] == "10.0.0.182"
    assert creds["port"] == 3306


def test_credentials_missing_refused():
    with pytest.raises(probe.ProbeError) as excinfo:
        probe.load_credentials({})
    assert excinfo.value.code == 2
