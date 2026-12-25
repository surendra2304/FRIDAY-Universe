"""Systemd FD-only publisher reader proof, synthetic temporary files only."""
from datetime import datetime,timezone,timedelta
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest
import stored_aggregate as reader


def hb(**changes):
    at=datetime.now(timezone.utc).isoformat()
    data={"status":"RUNNING","pid":42,"timestamp":at,"updated_at":at,
          "total_balance":123.25,"total_equity":124.5,"positions":["PRIVATE_FIXTURE"]}
    data.update(changes)
    return data


def write(path,data):
    path.write_text(json.dumps(data),encoding="utf-8")
    path.chmod(0o644)


def read(path,fd=None,uid=None,gid=None):
    if fd is None:
        fd=os.open(path,os.O_RDONLY)
        try: return read(path,fd,uid,gid)
        finally: os.close(fd)
    return reader._read_fd(fd,str(path),os.getuid() if uid is None else uid,os.getgid() if gid is None else gid)


def test_real_descriptor_reopens_atomic_replacement_and_filters_projection(tmp_path,monkeypatch):
    path=tmp_path/"heartbeat.json"
    write(path,hb(total_balance=123.25))
    old=os.open(path,os.O_RDONLY)
    try:
        assert read(path,old)[0]["total_balance"]==123.25
        replacement=tmp_path/"next.json"
        write(replacement,hb(total_balance=456.5))
        os.replace(replacement,path)
        with pytest.raises(reader.StoredAggregateUnavailable):
            read(path,old)  # Old unlinked inode cannot masquerade as a fresh publication.
        data,mtime=read(path)
        assert data["total_balance"]==456.5
        monkeypatch.setattr(reader,"_read_heartbeat",lambda:(data,mtime))
        monkeypatch.setattr(reader,"_unit_member_pid",lambda:42)
        out=reader.read_stored_aggregate()
        assert out["total_balance"]==456.5 and out["total_equity"]==124.5
        assert out["observed_at"] is None and out["currency_basis"] is None
        assert out["daemon_pid_match"] is True and out["reconciliation_status"]=="UNVERIFIED"
        assert "positions" not in out and "PRIVATE_FIXTURE" not in json.dumps(out)
    finally:
        os.close(old)


@pytest.mark.parametrize("case",["symlink","foreign","hardlink","write_fd","uid","gid","bad_mode",
    "oversize","malformed","duplicate","nan","wrong_status"])
def test_reject_fd_identity_and_malformed_file(tmp_path,case):
    path=tmp_path/"heartbeat.json"; foreign=tmp_path/"other.json"
    write(path,hb())
    uid,gid=os.getuid(),os.getgid()
    flags=os.O_RDONLY; open_path=path
    if case=="symlink":
        write(foreign,hb());path.unlink();path.symlink_to(foreign)
    elif case=="foreign":
        write(foreign,hb());open_path=foreign
    elif case=="hardlink": os.link(path,foreign)
    elif case=="write_fd": flags=os.O_RDWR
    elif case=="uid": uid+=1
    elif case=="gid": gid+=1
    elif case=="bad_mode": path.chmod(0o666)
    elif case=="oversize": path.write_bytes(b" "* (reader._MAX_BYTES+1))
    elif case=="malformed": path.write_text("PRIVATE_FIXTURE_MALFORMED")
    elif case=="duplicate": path.write_text(json.dumps(hb())[:-1]+',"total_balance":1}')
    elif case=="nan": write(path,hb(total_equity=float("nan")))
    elif case=="wrong_status": write(path,hb(status="STOPPED"))
    fd=os.open(open_path,flags)
    try:
        with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_HEARTBEAT_UNAVAILABLE"):
            read(path,fd,uid,gid)
    finally: os.close(fd)


def test_exact_systemd_fd_environment_contract(monkeypatch):
    calls=[]
    def fake(*args):
        calls.append(args)
        return {},0.0
    monkeypatch.setattr(reader,"_read_fd",fake)
    for pid,fds,name in (("1","1","heartbeat"),(str(os.getpid()),"2","heartbeat:other"),
                         (str(os.getpid()),"1","other"),(str(os.getpid()),"0","heartbeat")):
        monkeypatch.setenv("LISTEN_PID",pid);monkeypatch.setenv("LISTEN_FDS",fds);monkeypatch.setenv("LISTEN_FDNAMES",name)
        with pytest.raises(reader.StoredAggregateUnavailable):
            reader._read_heartbeat()
    assert calls==[]
    monkeypatch.setenv("LISTEN_PID",str(os.getpid()));monkeypatch.setenv("LISTEN_FDS","1");monkeypatch.setenv("LISTEN_FDNAMES","heartbeat")
    reader._read_heartbeat()
    assert calls==[(3,reader._EXPECTED_PATH,1000,1000)]


@pytest.mark.parametrize("procs,events",[
    (b"",b"populated 1\nfrozen 0\n"),
    (b"42\n43\n",b"populated 1\nfrozen 0\n"),
    (b"0\n",b"populated 1\nfrozen 0\n"),
    (b"042\n",b"populated 1\nfrozen 0\n"),
    (b"bad\n",b"populated 1\nfrozen 0\n"),
    (b"42\n",b"populated 0\nfrozen 0\n"),
    (b"42\n",b"populated 1\nfrozen 1\n"),
    (b"42\n",b"populated 1\n"),
    (b"42\n",b"populated 1\nfrozen 0\nfrozen 0\n"),
])
def test_malformed_or_nonsole_cgroup_rejected(procs,events):
    with pytest.raises(ValueError):
        reader._parse_cgroup_member(procs,events)


def setup_cgroup(tmp_path,monkeypatch):
    d=tmp_path/"unit";d.mkdir(mode=0o755);d.chmod(0o755)
    p=d/"cgroup.procs";p.write_text("42\n");p.chmod(0o644)
    e=d/"cgroup.events";e.write_text("populated 1\nfrozen 0\n");e.chmod(0o444)
    # Native temp-file source tests simulate ro mount metadata; actual
    # S4 DynamicUser cgroup read-only mount is independently verified.
    monkeypatch.setattr(reader.os,"fstatvfs",lambda _:SimpleNamespace(f_flag=os.ST_RDONLY))
    return d,p,e


def test_exact_cgroup_metadata_native_and_race(tmp_path,monkeypatch):
    d,p,e=setup_cgroup(tmp_path,monkeypatch)
    assert reader._read_unit_member_at(str(d),os.getuid(),os.getgid())==42
    with pytest.raises(ValueError):
        reader._read_unit_member_at(str(d),os.getuid()+1,os.getgid())
    p.chmod(0o666)
    with pytest.raises(ValueError):
        reader._read_unit_member_at(str(d),os.getuid(),os.getgid())
    p.chmod(0o644)
    seen=[]
    def changing(*args):
        seen.append(True)
        return ((b"42\n" if len(seen)==1 else b"43\n"),b"populated 1\nfrozen 0\n")
    monkeypatch.setattr(reader,"_read_cgroup_pair",changing)
    with pytest.raises(ValueError):
        reader._read_unit_member_at(str(d),os.getuid(),os.getgid())
    assert len(seen)==2


def test_cgroup_pid_match_is_independent_no_signals(tmp_path,monkeypatch):
    path=tmp_path/"heartbeat.json";write(path,hb(pid=42))
    monkeypatch.setattr(reader,"_read_heartbeat",lambda:read(path))
    def forbidden(*a,**k): raise AssertionError("no signal check")
    monkeypatch.setattr(os,"kill",forbidden)
    called=[]
    def member(path,uid,gid):
        called.append((path,uid,gid));return 43
    monkeypatch.setattr(reader,"_read_unit_member_at",member)
    with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_PID_UNVERIFIED"):
        reader.read_stored_aggregate()
    assert called==[(reader._DAEMON_CGROUP,0,0)]
    monkeypatch.setattr(reader,"_read_unit_member_at",lambda *a:42)
    assert reader.read_stored_aggregate()["total_balance"]==123.25
    def unavailable(*args):raise PermissionError("PRIVATE_FIXTURE")
    monkeypatch.setattr(reader,"_read_unit_member_at",unavailable)
    with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_PID_UNVERIFIED"):
        reader._unit_member_pid()


@pytest.mark.parametrize("case",["epoch_ok","legacy_iso","missing","bool","badstr","stale","future","mismatch"])
def test_actual_writer_epoch_and_iso_mtime_coherence(tmp_path,monkeypatch,case):
    path=tmp_path/"heartbeat.json";row=hb()
    epoch=datetime.fromisoformat(row["timestamp"]).timestamp()
    row["updated_at"]=epoch
    if case=="legacy_iso":row["updated_at"]=row["timestamp"]
    elif case=="missing":row.pop("updated_at")
    elif case=="bool":row["updated_at"]=True
    elif case=="badstr":row["updated_at"]="malformed"
    elif case=="stale":row["updated_at"]=epoch-120
    elif case=="future":row["updated_at"]=epoch+120
    elif case=="mismatch":row["updated_at"]=epoch-20
    write(path,row)
    monkeypatch.setattr(reader,"_read_heartbeat",lambda:read(path))
    monkeypatch.setattr(reader,"_unit_member_pid",lambda:42)
    if case in {"epoch_ok","legacy_iso"}:
        out=reader.read_stored_aggregate()
        assert out["published_at"]==row["timestamp"] and out["observed_at"] is None
    else:
        with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_PUBLICATION_UNVERIFIED"):
            reader.read_stored_aggregate()


@pytest.mark.parametrize("case",["old_file","old_timestamp","future","wrong_amount"])
def test_stale_and_malformed_projection(tmp_path,monkeypatch,case):
    path=tmp_path/"heartbeat.json"
    now=datetime.now(timezone.utc);data=hb()
    if case=="old_timestamp":
        at=(now-timedelta(seconds=120)).isoformat();data["timestamp"]=data["updated_at"]=at
    elif case=="future":
        at=(now+timedelta(seconds=120)).isoformat();data["timestamp"]=data["updated_at"]=at
    elif case=="wrong_amount": data["total_balance"]=True
    write(path,data)
    if case=="old_file": os.utime(path,(now.timestamp()-120,now.timestamp()-120))
    monkeypatch.setattr(reader,"_read_heartbeat",lambda:read(path))
    monkeypatch.setattr(reader,"_unit_member_pid",lambda:42)
    with pytest.raises(reader.StoredAggregateUnavailable):
        reader.read_stored_aggregate()

def test_unit_member_changes_across_heartbeat_capture(tmp_path,monkeypatch):
    path=tmp_path/"heartbeat.json";write(path,hb(pid=42))
    monkeypatch.setattr(reader,"_read_heartbeat",lambda:read(path))
    members=iter([42,43])
    monkeypatch.setattr(reader,"_unit_member_pid",lambda:next(members))
    with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_PID_UNVERIFIED"):
        reader.read_stored_aggregate()
