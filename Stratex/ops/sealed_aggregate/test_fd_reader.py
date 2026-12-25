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
        monkeypatch.setattr(reader,"_active_daemon_pid",lambda:42)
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


@pytest.mark.parametrize("status",[
    "MainPID=0\nActiveState=active\nSubState=running\n",
    "MainPID=42\nActiveState=inactive\nSubState=dead\n",
    "MainPID=42\nActiveState=active\nSubState=exited\n",
    "MainPID=42\nMainPID=43\nActiveState=active\nSubState=running\n",
    "MainPID=42\nActiveState=active\nSubState=running\nExtra=x\n",
    "MainPID=wrong\nActiveState=active\nSubState=running\n",
    None,
])
def test_untrusted_unit_status_or_permission_error_fails_closed(monkeypatch,status):
    calls=[]
    def fake(args,**kwargs):
        calls.append((args,kwargs))
        if status is None: raise PermissionError("PRIVATE_FIXTURE")
        return SimpleNamespace(stdout=status)
    monkeypatch.setattr(reader.subprocess,"run",fake)
    with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_PID_UNVERIFIED"):
        reader._active_daemon_pid()
    assert len(calls)==1 and calls[0][1]["timeout"]==1


def test_active_unit_pid_must_match_recorded_pid_without_signals(tmp_path,monkeypatch):
    path=tmp_path/"heartbeat.json";write(path,hb(pid=42))
    monkeypatch.setattr(reader,"_read_heartbeat",lambda:read(path))
    def forbidden(*a,**k): raise AssertionError("no signal check")
    monkeypatch.setattr(os,"kill",forbidden)
    def query(args,**kwargs):
        assert args==["systemctl","show","Stratex-Daemon.service","--property=MainPID","--property=ActiveState","--property=SubState"]
        return SimpleNamespace(stdout="MainPID=43\nActiveState=active\nSubState=running\n")
    monkeypatch.setattr(reader.subprocess,"run",query)
    with pytest.raises(reader.StoredAggregateUnavailable,match="DAEMON_PID_UNVERIFIED"):
        reader.read_stored_aggregate()
    monkeypatch.setattr(reader.subprocess,"run",lambda *a,**k:SimpleNamespace(stdout="MainPID=42\nActiveState=active\nSubState=running\n"))
    assert reader.read_stored_aggregate()["total_balance"]==123.25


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
    monkeypatch.setattr(reader,"_active_daemon_pid",lambda:42)
    with pytest.raises(reader.StoredAggregateUnavailable):
        reader.read_stored_aggregate()
