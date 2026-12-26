"""Network-isolated synthetic covered admission plus real Linux peer credentials."""
import asyncio
import json
import os
import socket
import subprocess
import sys

import pytest
from sentinel.apps.api.maintenance_admission import MaintenanceAdmission
from sentinel.apps.api.local_root_admission import CoveredAdmissionControl, LocalRootAdmissionSocket, verified_local_root_command
from sentinel.modules.operations.scheduler import AssessmentScheduler, ProbeAdmissionClosed


def test_combined_generation_and_untracked_background():
    async def go():
        gate = MaintenanceAdmission()
        start, release = asyncio.Event(), asyncio.Event()
        async def fixture_provider(job):
            start.set()
            await release.wait()
            return None
        scheduler = AssessmentScheduler(snapshot_provider=fixture_provider)
        job = scheduler.add_monitoring_job("fixture", "fixture", "fixture", 300)
        active = asyncio.create_task(scheduler.run_job_now(job.job_id))
        await asyncio.wait_for(start.wait(), 1)
        http = gate.admit("http")
        ws = gate.admit("websocket")
        control = CoveredAdmissionControl(gate, scheduler)
        before = control.command({"action":"status"})
        assert not before["covered_admission_closed"]
        closed = control.command({"action":"close","instance":before["instance"],"generation":before["generation"]})
        assert closed["covered_admission_closed"]
        assert (closed["active_http"], closed["active_websocket"], closed["active_assessment_probes"]) == (1,1,1)
        assert not closed["covered_work_quiescent"]
        assert gate.admit("http") is None
        with pytest.raises(ProbeAdmissionClosed):
            await scheduler.run_job_now(job.job_id)
        stale = control.command({"action":"reopen","instance":before["instance"],"generation":before["generation"]})
        assert stale["error"]=="stale_instance_or_generation"
        assert control.command({"action":"reopen","instance":"other","generation":closed["generation"]})["error"]=="stale_instance_or_generation"
        gate.release(http)
        gate.release(ws)
        active.cancel()
        with pytest.raises(asyncio.CancelledError):
            await active
        receipt = control.command({"action":"status"})
        assert receipt["covered_work_quiescent"]
        assert "memora_advisory_consumer" in receipt["unverified_background"]
        assert "durable_task_lifecycle_and_detached_jobs" in receipt["unverified_background"]
        assert "deploy_watchdog" in receipt["unverified_background"]
        assert "tls_dns_daemon" in receipt["unverified_background"]
        assert not receipt["complete_process_quiescence_verified"]
        assert not receipt["fleet_quiescent"] and not receipt["maintenance_authorized"]
        reopened = control.command({"action":"reopen","instance":closed["instance"],"generation":closed["generation"]})
        assert not reopened["covered_admission_closed"]
        assert reopened["generation"] != closed["generation"]
        new = gate.admit("http")
        assert new is not None
        gate.release(new)
        release.set()
        assert await scheduler.run_job_now(job.job_id)==[]
    asyncio.run(go())


def test_actual_root_peer_and_nonroot_denial():
    assert os.geteuid() == 0, "isolated CI must run this peer test as root"
    async def go():
        control = CoveredAdmissionControl(MaintenanceAdmission(), AssessmentScheduler())
        ingress = LocalRootAdmissionSocket(control)
        await ingress.start()
        async def call(obj):
            reader, writer = await asyncio.open_unix_connection(ingress.address)
            writer.write(json.dumps(obj).encode()+b"\n")
            await writer.drain()
            answer = json.loads(await asyncio.wait_for(reader.readline(),1))
            writer.close()
            await writer.wait_closed()
            return answer
        try:
            # Actual uid drop in an independent process; no mock credentials.
            script = '''
import os, socket, sys
assert os.geteuid()==65534
s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
s.settimeout(1)
s.connect(chr(0)+sys.argv[1])
try:
    s.sendall(b'{"action":"status"}\\n')
    data=s.recv(4096)
except (BrokenPipeError, ConnectionResetError):
    data=b''
assert data==b'',data
'''
            child=await asyncio.create_subprocess_exec("/usr/bin/python3","-c",script,ingress.address[1:],user=65534,group=65534)
            assert await asyncio.wait_for(child.wait(),3)==0
            status=await call({"action":"status"})
            assert status["pid"]==os.getpid()
            assert not status["covered_admission_closed"]
            closed=await call({"action":"close","instance":status["instance"],"generation":status["generation"]})
            assert closed["covered_work_quiescent"] and not closed["maintenance_authorized"]
            assert not closed["complete_process_quiescence_verified"]
            assert (await call({"action":"reopen","instance":status["instance"],"generation":status["generation"]}))["error"]=="stale_instance_or_generation"
            opened=await call({"action":"reopen","instance":closed["instance"],"generation":closed["generation"]})
            assert not opened["covered_admission_closed"]
            reader, writer=await asyncio.open_unix_connection(ingress.address)
            writer.write(b"x"*1025+b"\n")
            await writer.drain()
            assert json.loads(await asyncio.wait_for(reader.readline(),1))=={"error":"invalid_request"}
            writer.close()
            await writer.wait_closed()
            assert (await call({"action":"status"}))["generation"]==opened["generation"]
        finally:
            await ingress.stop()
        with pytest.raises(OSError):
            await asyncio.open_unix_connection(ingress.address)
    asyncio.run(go())


def test_operator_client_verifies_kernel_service_peer_before_command():
    assert os.geteuid() == 0
    async def go():
        control=CoveredAdmissionControl(MaintenanceAdmission(),AssessmentScheduler())
        ingress=LocalRootAdmissionSocket(control)
        await ingress.start()
        try:
            status=await asyncio.to_thread(verified_local_root_command, expected_pid=os.getpid(), expected_uid=os.getuid(), request={"action":"status"})
            assert status["pid"]==os.getpid() and not status["maintenance_authorized"]
            with pytest.raises(PermissionError):
                await asyncio.to_thread(verified_local_root_command, expected_pid=os.getpid(), expected_uid=65534, request={"action":"status"})
        finally:
            await ingress.stop()
        # Actual socket named as a different service process. Kernel credentials,
        # not the name or the receipt's body, must decide. No command bytes sent.
        fake_pid=os.getpid()+2000000
        seen=asyncio.Event()
        consumed=[]
        async def fake(reader,writer):
            consumed.append(await reader.read(1024))
            writer.close()
            seen.set()
        server=await asyncio.start_unix_server(fake,path=chr(0)+"sentinel-maintenance-"+str(fake_pid))
        try:
            with pytest.raises(PermissionError):
                await asyncio.to_thread(verified_local_root_command, expected_pid=fake_pid, expected_uid=os.getuid(), request={"action":"status"})
            await asyncio.wait_for(seen.wait(),1)
            assert consumed==[b""]
        finally:
            server.close()
            await server.wait_closed()
    asyncio.run(go())
