"""
Extra full-access tools for the FRIDAY Universe Engineering Bridge.

Loaded by bridge/server.py through register_extra_tools(). It lives in its own module so a
mistake here can never stop the original bridge from starting (server.py wraps the import
in try/except).

Adds:
  run_shell          - any shell command on any fleet server (1 = Oracle Server 1,
                       2 = Oracle Server 2, 3 = FRIDAY-Server, 4 = Stratex-Server,
                       5 = VyralX-Server, 6 = IntelX-Server)
  read_text          - read any file on any fleet server, with line offsets
  github_api         - call the GitHub REST API for ANY repo the bridge token can reach
  github_list_runs   - compact list of GitHub Actions runs for any repo/workflow
  github_run_logs    - tail of the job logs for any Actions run in any repo
  github_read_file   - read a file (or list a directory) in any GitHub repo
  github_write_file  - create/update one file in any GitHub repo
"""

import base64
import json
import os
import re
import shlex
import signal
import subprocess
from pathlib import Path
from typing import Any, List, Optional

import anyio
from github_adapter import complete_response, result_metadata

WORKSPACE_DIR = Path("/opt/friday_universe")
SERVER_1_IP = "10.0.0.121"
SSH_KEY = "/home/ubuntu/.ssh/id_rsa"
# Universal fleet key (owner design, 2026-11-24): its padlock sits on every fleet
# server, so this one key reaches them all from Oracle Server 2.
UNIVERSAL_KEY = "/home/ubuntu/.ssh/Oracle-Cloud-x-AWS-Key"
AWS_SERVERS = {
    3: ("15.134.130.145", "FRIDAY-Server"),
    4: ("13.211.78.20", "Stratex-Server"),
    5: ("13.211.162.71", "VyralX-Server"),
    6: ("32.236.185.237", "IntelX-Server"),
}
MAX_OUTPUT_CHARS = 30000

# Only token / private-key shapes are masked, so source code stays readable.
_SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
]


def _mask(text: str) -> str:
    for pattern in _SECRET_PATTERNS:
        text = pattern.sub("***REDACTED***", text)
    return text


def _clip(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return "[... " + str(len(text) - limit) + " earlier characters omitted ...]\n" + text[-limit:]


def _exec(argv: List[str], cwd: Optional[str], timeout: int) -> str:
    timeout = max(1, min(int(timeout), 900))
    try:
        proc = subprocess.Popen(
            argv,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            start_new_session=True,
        )
    except Exception as exc:
        return "Error starting command: " + str(exc)
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            proc.kill()
        out, _ = proc.communicate()
        return _clip(_mask(out or "")) + "\n[timed out after " + str(timeout) + "s and was killed]"
    return _clip(_mask(out or "")) + "\n[exit code " + str(proc.returncode) + "]"


def _server_argv(server: int, command: str, cwd: str):
    """Return (argv, local_cwd) for running `command` on the target server.
    Server 2 runs locally; server 1 (Oracle Server 1) is reached by SSH with the
    Oracle Cloud Key; servers 3/4/5/6 (FRIDAY-Server / Stratex-Server / VyralX-Server / IntelX-Server)
    are reached by SSH with the universal key."""
    work_dir = cwd or str(WORKSPACE_DIR)
    if server == 1:
        remote = "cd " + shlex.quote(work_dir) + " && " + command
        argv = [
            "ssh",
            "-i", SSH_KEY,
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=no",
            "-o", "ConnectTimeout=5",
            "ubuntu@" + SERVER_1_IP,
            remote,
        ]
        return argv, None
    if server in AWS_SERVERS:
        ip, _name = AWS_SERVERS[server]
        remote = "cd " + shlex.quote(work_dir) + " && " + command
        argv = [
            "ssh",
            "-i", UNIVERSAL_KEY,
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=no",
            "-o", "ConnectTimeout=10",
            "ubuntu@" + ip,
            remote,
        ]
        return argv, None
    return ["bash", "-lc", command], work_dir


def _valid_repo(repo: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+", repo or "") is not None


def _valid_workflow(name: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9_.\-]+", name or "") is not None


def register_extra_tools(mcp, github_adapter) -> None:
    """Register tools using the exact same persistent GitHub adapter as server.py."""

    def _outcome_text(outcome):
        response = complete_response(outcome)
        if response is None:
            return "HTTP " + str(409 if outcome.source == "journal" else outcome.status) + "\n" + json.dumps(result_metadata(outcome))
        try:
            rendered=json.dumps(github_adapter.sanitize_value(response.raw_json()),ensure_ascii=False)
        except (ValueError,TypeError):
            clean=github_adapter.sanitize_text(response.text)
            rendered=("[redacted; not exact response]\n"+clean) if clean!=response.text else clean
        return _clip("HTTP " + str(outcome.status) + "\n" + rendered)

    # ------------------------------------------------------------------
    # Shell and file access on the Oracle servers
    # ------------------------------------------------------------------

    def _run_shell_impl(command: str, server: int, cwd: str, timeout: int) -> str:
        if server not in (1, 2, 3, 4, 5, 6):
            return "server must be 1 (Oracle Server 1), 2 (Oracle Server 2), 3 (FRIDAY-Server), 4 (Stratex-Server) , 5 (VyralX-Server) or 6 (IntelX-Server)"
        argv, run_cwd = _server_argv(server, command, cwd)
        return _exec(argv, run_cwd, timeout)

    @mcp.tool()
    async def run_shell(command: str, server: int = 2, cwd: str = "", timeout: int = 120) -> str:
        """Run any shell command on a fleet server as the ubuntu user (passwordless sudo).
        server: 1 = Oracle Server 1, 2 = Oracle Server 2 (local), 3 = FRIDAY-Server,
        4 = Stratex-Server, 5 = VyralX-Server, 6 = IntelX-Server. Default working directory is
        /opt/friday_universe. Output is token-masked and clipped; timeout is capped
        at 900 seconds. Runs in a worker thread so a long command never blocks
        other bridge calls."""
        return await anyio.to_thread.run_sync(_run_shell_impl, command, server, cwd, timeout)

    def _read_text_impl(path: str, server: int, start_line: int, max_lines: int) -> str:
        if server not in (1, 2, 3, 4, 5, 6):
            return "server must be 1 (Oracle Server 1), 2 (Oracle Server 2), 3 (FRIDAY-Server), 4 (Stratex-Server) , 5 (VyralX-Server) or 6 (IntelX-Server)"
        start = max(1, int(start_line))
        end = start + max(1, min(int(max_lines), 2000)) - 1
        full = path if path.startswith("/") else str(WORKSPACE_DIR) + "/" + path
        command = "sed -n '" + str(start) + "," + str(end) + "p' " + shlex.quote(full)
        argv, run_cwd = _server_argv(server, command, "")
        return _exec(argv, run_cwd, 30)

    @mcp.tool()
    async def read_text(path: str, server: int = 2, start_line: int = 1, max_lines: int = 400) -> str:
        """Read any file on a fleet server (absolute path, or relative to /opt/friday_universe)
        with a line offset. server: 1 = Oracle Server 1, 2 = Oracle Server 2,
        3 = FRIDAY-Server, 4 = Stratex-Server, 5 = VyralX-Server, 6 = IntelX-Server. Only token and
        private-key patterns are masked, so code stays intact."""
        return await anyio.to_thread.run_sync(_read_text_impl, path, server, start_line, max_lines)

    # ------------------------------------------------------------------
    # GitHub access for any repo the bridge token can reach
    # ------------------------------------------------------------------

    def _github_api_impl(method: str, path: str, body_json: str = "") -> str:
        """Use the shared gate; no redirect or arbitrary mutation fallback."""
        payload = None
        if body_json.strip():
            try:
                payload = json.loads(body_json)
            except (ValueError, TypeError):
                return 'HTTP 400\n{"source":"bridge","reason":"invalid_json_payload"}'
        return _outcome_text(github_adapter.request(method, path, payload))

    @mcp.tool()
    async def github_api(method: str, path: str, body_json: str = "") -> str:
        """Call the GitHub REST API on any repo the bridge token can reach. `path` starts with
        '/', for example '/repos/surendra2304/FRIDAY/actions/runs'. `body_json` is an optional
        JSON string for POST/PUT/PATCH. Returns the HTTP status and body. Runs in a
        worker thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_api_impl, method, path, body_json)

    def _github_list_runs_impl(repo: str, workflow: str = "", status: str = "", limit: int = 10) -> Any:
        if not _valid_repo(repo):
            return {"error": "repo must look like owner/name"}
        if workflow and not _valid_workflow(workflow):
            return {"error": "invalid workflow name"}
        base = "/repos/" + repo + "/actions"
        path = base + "/workflows/" + workflow + "/runs" if workflow else base + "/runs"
        params = {"per_page": max(1, min(int(limit), 50))}
        if status:
            params["status"] = status
        outcome = github_adapter.request("GET", path, params=params)
        response = complete_response(outcome)
        if response is None:
            return {"error": outcome.reason, **result_metadata(outcome)}
        try:
            data = response.raw_json()
            runs = []
            for item in data.get("workflow_runs", []):
                runs.append({
                    "id": item.get("id"), "name": item.get("name"),
                    "run_number": item.get("run_number"), "event": item.get("event"),
                    "status": item.get("status"), "conclusion": item.get("conclusion"),
                    "branch": item.get("head_branch"), "sha": (item.get("head_sha") or "")[:7],
                    "title": item.get("display_title"), "created_at": item.get("created_at"),
                    "url": item.get("html_url"),
                })
            return github_adapter.sanitize_value({"total_count": data.get("total_count"), "runs": runs})
        except (ValueError, TypeError, AttributeError):
            return {"error": "invalid_github_response"}

    @mcp.tool()
    async def github_list_runs(repo: str, workflow: str = "", status: str = "", limit: int = 10) -> Any:
        """List recent GitHub Actions runs (compact) for any repo. Runs in a worker
        thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_list_runs_impl, repo, workflow, status, limit)

    def _github_run_logs_impl(repo: str, run_id: int, tail_lines: int = 150, job_filter: str = "") -> str:
        if not _valid_repo(repo):
            return "repo must look like owner/name"
        tail = max(10, min(int(tail_lines), 1000))
        outcome = github_adapter.request("GET", "/repos/" + repo + "/actions/runs/" + str(int(run_id)) + "/jobs", params={"per_page": 50})
        response = complete_response(outcome)
        if response is None:
            return _outcome_text(outcome)
        try:
            jobs = response.raw_json().get("jobs", [])
            if not isinstance(jobs, list):
                return "Invalid GitHub jobs response."
        except (ValueError, TypeError, AttributeError):
            return "Invalid GitHub jobs response."
        chunks = []
        for job in jobs[:50]:
            if not isinstance(job, dict):
                continue
            name = str(job.get("name", ""))
            if job_filter and job_filter.lower() not in name.lower():
                continue
            if type(job.get("id")) is not int or job["id"] < 1:
                continue
            log_outcome = github_adapter.job_log(repo, job["id"])
            log_response = complete_response(log_outcome)
            if log_response is None:
                chunks.append(_outcome_text(log_outcome))
                if log_outcome.source != "github" or log_outcome.status in (401, 403, 429) or log_outcome.status >= 500:
                    break
                continue
            body = "\n".join(log_response.text.splitlines()[-tail:])
            header = "=== job: " + name + " | status: " + str(job.get("status")) + " | conclusion: " + str(job.get("conclusion")) + " ==="
            chunks.append(header + "\n" + body)
        if not chunks:
            return "No matching jobs."
        return _clip(github_adapter.sanitize_text("\n\n".join(chunks)))

    @mcp.tool()
    async def github_run_logs(repo: str, run_id: int, tail_lines: int = 150, job_filter: str = "") -> str:
        """Fetch the last `tail_lines` lines of each job log for a GitHub Actions run in any repo.
        `job_filter` optionally keeps only jobs whose name contains that text. Runs in a
        worker thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_run_logs_impl, repo, run_id, tail_lines, job_filter)

    def _github_read_file_impl(repo: str, path: str, ref: str = "") -> str:
        if not _valid_repo(repo):
            return "repo must look like owner/name"
        from urllib.parse import quote
        api_path = "/repos/" + repo + "/contents"
        if path.lstrip("/"):
            api_path += "/" + quote(path.lstrip("/"), safe="/-._~")
        outcome = github_adapter.request("GET", api_path, params={"ref": ref} if ref else None)
        response = complete_response(outcome)
        if response is None:
            return _outcome_text(outcome)
        try:
            data = response.raw_json()
            if isinstance(data, list):
                return github_adapter.sanitize_text("Directory:\n" + "\n".join(str(i.get("type")) + ": " + str(i.get("path")) for i in data))
            text,status,sha=github_adapter.source_content(data)
            if status!="exact_verified":
                return json.dumps({"source":"bridge","reason":status,"original_git_blob_sha":sha,"content_exact":False})
            return _clip(text)
        except (ValueError, TypeError, AttributeError):
            return "Invalid GitHub file response."

    @mcp.tool()
    async def github_read_file(repo: str, path: str, ref: str = "") -> str:
        """Read a file (or list a directory) in any GitHub repo the token can reach.
        Runs in a worker thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_read_file_impl, repo, path, ref)

    def _github_write_file_impl(repo: str, path: str, content: str, message: str, branch: str = "", expected_sha: str = "") -> str:
        """Guarded existing-file update only: explicit isolated branch and exact preimage."""
        return _outcome_text(github_adapter.write_file(repo, path, content, message, branch, expected_sha))

    @mcp.tool()
    async def github_write_file(repo: str, path: str, content: str, message: str, branch: str = "", expected_sha: str = "") -> str:
        """Update an existing file on an explicit isolated branch. The exact SHA from
        the approved reviewed preimage is required; default branch and creation are
        not accepted here. Use the approved Git Data API workflow for new content."""
        return await anyio.to_thread.run_sync(_github_write_file_impl, repo, path, content, message, branch, expected_sha)
