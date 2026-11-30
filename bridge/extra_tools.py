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
import httpx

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


def register_extra_tools(mcp, github_token: str) -> None:
    """Register the extra tools on the FastMCP instance created in server.py."""

    def gh_headers():
        return {
            "Authorization": "Bearer " + github_token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "friday-bridge",
        }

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
        """Call the GitHub REST API on any repo the bridge token can reach. `path` starts with
        '/', for example '/repos/surendra2304/FRIDAY/actions/runs'. `body_json` is an optional
        JSON string for POST/PUT/PATCH. Returns the HTTP status and body."""
        method = method.upper().strip()
        if method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
            return "method must be GET, POST, PUT, PATCH or DELETE"
        if not path.startswith("/"):
            path = "/" + path
        payload = None
        if body_json.strip():
            try:
                payload = json.loads(body_json)
            except Exception as exc:
                return "body_json is not valid JSON: " + str(exc)
        try:
            with httpx.Client(timeout=45, follow_redirects=True) as client:
                resp = client.request(
                    method,
                    "https://api.github.com" + path,
                    headers=gh_headers(),
                    json=payload,
                )
        except Exception as exc:
            return "Request failed: " + str(exc)
        return _clip(_mask("HTTP " + str(resp.status_code) + "\n" + resp.text))

    @mcp.tool()
    async def github_api(method: str, path: str, body_json: str = "") -> str:
        """Call the GitHub REST API on any repo the bridge token can reach. `path` starts with
        '/', for example '/repos/surendra2304/FRIDAY/actions/runs'. `body_json` is an optional
        JSON string for POST/PUT/PATCH. Returns the HTTP status and body. Runs in a
        worker thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_api_impl, method, path, body_json)

    def _github_list_runs_impl(repo: str, workflow: str = "", status: str = "", limit: int = 10) -> Any:
        """List recent GitHub Actions runs (compact) for any repo, e.g. repo='surendra2304/FRIDAY'.
        `workflow` optionally limits to one workflow file name such as 'oracle-capacity-sniper.yml'.
        `status` optionally filters (for example completed, in_progress, failure, cancelled)."""
        if not _valid_repo(repo):
            return {"error": "repo must look like owner/name"}
        if workflow and not _valid_workflow(workflow):
            return {"error": "invalid workflow name"}
        base = "https://api.github.com/repos/" + repo + "/actions"
        url = base + "/workflows/" + workflow + "/runs" if workflow else base + "/runs"
        params = {"per_page": max(1, min(int(limit), 50))}
        if status:
            params["status"] = status
        try:
            with httpx.Client(timeout=30) as client:
                resp = client.get(url, headers=gh_headers(), params=params)
        except Exception as exc:
            return {"error": str(exc)}
        if resp.status_code != 200:
            return {"error": "HTTP " + str(resp.status_code), "body": _mask(resp.text[:500])}
        data = resp.json()
        runs = []
        for item in data.get("workflow_runs", []):
            runs.append({
                "id": item.get("id"),
                "name": item.get("name"),
                "run_number": item.get("run_number"),
                "event": item.get("event"),
                "status": item.get("status"),
                "conclusion": item.get("conclusion"),
                "branch": item.get("head_branch"),
                "sha": (item.get("head_sha") or "")[:7],
                "title": item.get("display_title"),
                "created_at": item.get("created_at"),
                "url": item.get("html_url"),
            })
        return {"total_count": data.get("total_count"), "runs": runs}

    @mcp.tool()
    async def github_list_runs(repo: str, workflow: str = "", status: str = "", limit: int = 10) -> Any:
        """List recent GitHub Actions runs (compact) for any repo. Runs in a worker
        thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_list_runs_impl, repo, workflow, status, limit)

    def _github_run_logs_impl(repo: str, run_id: int, tail_lines: int = 150, job_filter: str = "") -> str:
        """Fetch the last `tail_lines` lines of each job log for a GitHub Actions run in any repo.
        `job_filter` optionally keeps only jobs whose name contains that text."""
        if not _valid_repo(repo):
            return "repo must look like owner/name"
        tail = max(10, min(int(tail_lines), 1000))
        chunks = []
        try:
            with httpx.Client(timeout=60, follow_redirects=True) as client:
                jobs_resp = client.get(
                    "https://api.github.com/repos/" + repo + "/actions/runs/" + str(int(run_id)) + "/jobs",
                    headers=gh_headers(),
                    params={"per_page": 50},
                )
                if jobs_resp.status_code != 200:
                    return "HTTP " + str(jobs_resp.status_code) + ": " + _mask(jobs_resp.text[:500])
                for job in jobs_resp.json().get("jobs", []):
                    name = job.get("name", "")
                    if job_filter and job_filter.lower() not in name.lower():
                        continue
                    log_resp = client.get(
                        "https://api.github.com/repos/" + repo + "/actions/jobs/" + str(job.get("id")) + "/logs",
                        headers=gh_headers(),
                    )
                    if log_resp.status_code != 200:
                        body = "(no log available: HTTP " + str(log_resp.status_code) + ")"
                    else:
                        body = "\n".join(log_resp.text.splitlines()[-tail:])
                    header = "=== job: " + name + " | status: " + str(job.get("status")) + " | conclusion: " + str(job.get("conclusion")) + " ==="
                    chunks.append(header + "\n" + body)
        except Exception as exc:
            return "Request failed: " + str(exc)
        if not chunks:
            return "No matching jobs."
        return _clip(_mask("\n\n".join(chunks)))

    @mcp.tool()
    async def github_run_logs(repo: str, run_id: int, tail_lines: int = 150, job_filter: str = "") -> str:
        """Fetch the last `tail_lines` lines of each job log for a GitHub Actions run in any repo.
        `job_filter` optionally keeps only jobs whose name contains that text. Runs in a
        worker thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_run_logs_impl, repo, run_id, tail_lines, job_filter)

    def _github_read_file_impl(repo: str, path: str, ref: str = "") -> str:
        """Read a file (or list a directory) in any GitHub repo the token can reach."""
        if not _valid_repo(repo):
            return "repo must look like owner/name"
        url = "https://api.github.com/repos/" + repo + "/contents/" + path.lstrip("/")
        params = {"ref": ref} if ref else None
        try:
            with httpx.Client(timeout=30) as client:
                resp = client.get(url, headers=gh_headers(), params=params)
        except Exception as exc:
            return "Request failed: " + str(exc)
        if resp.status_code != 200:
            return "HTTP " + str(resp.status_code) + ": " + _mask(resp.text[:500])
        data = resp.json()
        if isinstance(data, list):
            return "Directory:\n" + "\n".join(str(i.get("type")) + ": " + str(i.get("path")) for i in data)
        if data.get("encoding") != "base64":
            return "File has no inline content (too large or unsupported encoding)."
        text = base64.b64decode(data.get("content", "")).decode("utf-8", errors="replace")
        return _clip(_mask(text))

    @mcp.tool()
    async def github_read_file(repo: str, path: str, ref: str = "") -> str:
        """Read a file (or list a directory) in any GitHub repo the token can reach.
        Runs in a worker thread so it never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_read_file_impl, repo, path, ref)

    def _github_write_file_impl(repo: str, path: str, content: str, message: str, branch: str = "") -> str:
        """Create or update one file in any GitHub repo the token can write to. Commits directly to
        `branch` (the default branch when empty). Prefer editing the monorepo, whose mirror workflow
        copies agent folders into the standalone repos."""
        if not _valid_repo(repo):
            return "repo must look like owner/name"
        url = "https://api.github.com/repos/" + repo + "/contents/" + path.lstrip("/")
        body = {
            "message": message,
            "content": base64.b64encode(content.encode("utf-8")).decode("ascii"),
        }
        if branch:
            body["branch"] = branch
        try:
            with httpx.Client(timeout=45) as client:
                current = client.get(url, headers=gh_headers(), params={"ref": branch} if branch else None)
                if current.status_code == 200:
                    existing = current.json()
                    if isinstance(existing, dict) and existing.get("sha"):
                        body["sha"] = existing["sha"]
                resp = client.put(url, headers=gh_headers(), json=body)
        except Exception as exc:
            return "Request failed: " + str(exc)
        return "HTTP " + str(resp.status_code) + "\n" + _mask(resp.text[:800])

    @mcp.tool()
    async def github_write_file(repo: str, path: str, content: str, message: str, branch: str = "") -> str:
        """Create or update one file in any GitHub repo the token can write to. Commits directly to
        `branch` (the default branch when empty). Prefer editing the monorepo, whose mirror workflow
        copies agent folders into the standalone repos. Runs in a worker thread so it
        never blocks other bridge calls."""
        return await anyio.to_thread.run_sync(_github_write_file_impl, repo, path, content, message, branch)
