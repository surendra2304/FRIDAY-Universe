"""
FRIDAY Universe Cloud-Hosted Engineering Bridge (Server 2)
==========================================================
Autonomous 24/7 Model Context Protocol (MCP) server for Muse.
- Hosted on Oracle Server 2 (10.0.0.120) behind Caddy HTTPS.
- Full workspace access to /opt/friday_universe.
- Unrestricted Git and GitHub engine (PRs, commits, branches, actions).
- Private fleet management for Server 1 (10.0.0.121) and Server 2 (local).
- Direct control over the owner's laptop (shell, screenshot, apps, files).
- Self-editing and runtime service management for continuous adaptation by Muse.
- Streamable HTTP (/mcp) and SSE (/sse).
"""

import os
import socket
import sys
import re
import subprocess
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
import anyio
import httpx
from github_adapter import BridgeGitHubAdapter, complete_response, result_metadata
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse, Response
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import Route, Mount

WORKSPACE_DIR = Path("/opt/friday_universe").resolve()
GITHUB_TOKEN = os.getenv("FRIDAY_GITHUB_TOKEN", "")  # Fail closed; inject via OCI Vault-backed service environment.
GITHUB_REPO = "surendra2304/FRIDAY-Universe"
# One credential-scope gate for both native and extra GitHub wrappers.
GITHUB_ADAPTER = BridgeGitHubAdapter.from_environment(GITHUB_TOKEN)
SERVER_1_IP = "10.0.0.121"
SSH_KEY = "/home/ubuntu/.ssh/id_rsa"
PUBLIC_INGRESS = "https://friday-universe.duckdns.org"
FRIDAY_CORE_URL = os.getenv("FRIDAY_CORE_URL", "http://15.134.130.145:10000")
FRIDAY_API_KEY = os.getenv("FRIDAY_API_KEY", "")

def _get_friday_api_key() -> str:
    global FRIDAY_API_KEY
    if FRIDAY_API_KEY:
        return FRIDAY_API_KEY
    candidates = [
        WORKSPACE_DIR / "FRIDAY" / ".env",
        WORKSPACE_DIR / ".env",
        WORKSPACE_DIR / "CREDENTIALS.md",
    ]
    for cand in candidates:
        if cand.exists():
            try:
                for line in cand.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if "FRIDAY_API_KEY=" in line:
                        part = line.split("FRIDAY_API_KEY=", 1)[1].strip()
                        clean_key = part.split()[0].strip("`\"';,")
                        if clean_key:
                            FRIDAY_API_KEY = clean_key
                            return FRIDAY_API_KEY
            except Exception:
                pass
    return ""

AGENT_MAP = {
    "friday": (1, "FRIDAY.service"),
    "friday-voice": (1, "FRIDAY-Voice.service"),
    "inference": (1, "Inference.service"),
    "memora": (1, "Memora.service"),
    "stratex": (1, "Stratex.service"),
    "stratex-daemon": (1, "Stratex-Daemon.service"),
    "futuris": (1, "Futuris.service"),
    "intelx": (1, "IntelX.service"),
    "forge": (1, "Forge.service"),
    "caddy": (1, "caddy.service"),
    "cortex": (2, "Cortex.service"),
    "sentinel": (2, "Sentinel.service"),
    "vyralx": (2, "VyralX.service"),
    "vyralx-daemon": (2, "VyralX-Daemon.service"),
    "vyralx-autopilot": (2, "vyralx-autopilot.service"),
    "bridge": (2, "friday-bridge.service"),
    "friday-bridge": (2, "friday-bridge.service")
}

# Sessions: the bridge is called mostly by one-shot CLI clients, each opening a
# new MCP session. The SDK default session_idle_timeout is 1800 s, so sessions
# piled up (495 created in 10 min on 2026-12-25 00:47 IST), pushed the process
# over MemoryHigh=350M and stalled the public gateway 00:23-00:37 IST. 300 s is
# safe for live calls: the idle timer only starts when no request is in flight.
mcp = FastMCP("FRIDAY-Cloud-Engineering-Bridge", host="0.0.0.0", port=8011,
              session_idle_timeout=300)

# Disable transport security DNS rebinding blocks for public reverse proxying
mcp.settings.transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=False,
    allowed_hosts=["*"],
    allowed_origins=["*"]
)

def _safe_path(rel_path: str) -> Path:
    clean = rel_path.strip().lstrip("/\\")
    target = (WORKSPACE_DIR / clean).resolve()
    try:
        target.relative_to(WORKSPACE_DIR)
    except ValueError:
        raise ValueError(f"Access denied: Path '{rel_path}' is outside {WORKSPACE_DIR}")
    return target

def _mask_secrets(text: str) -> str:
    text = re.sub(r'((?:AIzaSy|sk-[a-zA-Z0-9]{2}|gsk_[a-zA-Z0-9]{2}|gho_[a-zA-Z0-9]{2})[a-zA-Z0-9_-]{6})[a-zA-Z0-9_-]{16,}', r'\1****************', text)
    text = re.sub(r'(://[^:]+:)([^@]+)(@)', r'\1********\3', text)
    return text

def _run_cmd(cmd: List[str], cwd: Optional[Path] = None, timeout: int = 30) -> str:
    try:
        res = subprocess.run(cmd, cwd=str(cwd or WORKSPACE_DIR), capture_output=True, text=True, timeout=timeout)
        out = res.stdout.strip() or res.stderr.strip()
        return out if out else "(No output)"
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout}s: {' '.join(cmd)}"
    except Exception as e:
        return f"Error executing command: {str(e)}"

def _run_ssh(server_num: int, command: str, timeout: int = 20) -> str:
    """Execute command on Server 1 (via private network) or Server 2 (local)."""
    if server_num == 2:
        return _run_cmd(["bash", "-c", command], timeout=timeout)
    else:
        ssh_cmd = [
            "ssh", "-i", SSH_KEY,
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=no",
            "-o", "ConnectTimeout=5",
            f"ubuntu@{SERVER_1_IP}",
            command
        ]
        return _run_cmd(ssh_cmd, timeout=timeout)

def _github_api(method: str, endpoint: str, data: Optional[Dict[str, Any]] = None) -> Any:
    outcome = GITHUB_ADAPTER.request(method, endpoint, data)
    response = complete_response(outcome)
    if response is None:
        return {"error": outcome.reason, **result_metadata(outcome)}
    try:
        return GITHUB_ADAPTER.sanitize_value(response.raw_json())
    except (ValueError, TypeError):
        clean=GITHUB_ADAPTER.sanitize_text(response.text)
        return ("[redacted; not exact source]\n" + clean) if clean!=response.text else clean

# ==============================================================================
# 1. WORKSPACE OPERATIONS
# ==============================================================================

def _get_system_info_impl() -> Dict[str, Any]:
    """Instant status overview of FRIDAY Universe cloud fleet and git state (<0.5s)."""
    git_branch = _run_cmd(["git", "branch", "--show-current"])
    git_rev = _run_cmd(["git", "rev-parse", "--short", "HEAD"])
    
    s1_ping = _run_ssh(1, "uptime", timeout=3)
    s2_ping = _run_ssh(2, "uptime", timeout=3)

    return {
        "operator": "Muse",
        "host": "Oracle Server 2 (10.0.0.120 - Cloud-Hosted 24/7)",
        "workspace": str(WORKSPACE_DIR),
        "git": {"branch": git_branch, "commit": git_rev},
        "agents": list(AGENT_MAP.keys()),
        "oracle_server_1": "ONLINE" if "up" in s1_ping else f"DOWN: {s1_ping}",
        "oracle_server_2": "ONLINE" if "up" in s2_ping else f"DOWN: {s2_ping}",
        "laptop_bridge": "READY",
        "public_ingress": PUBLIC_INGRESS,
        "mode": "24/7 Laptop-Independent & Laptop-Controllable"
    }

def _list_directory_impl(subpath: str = "") -> List[Dict[str, Any]]:
    """List files and subdirectories inside /opt/friday_universe."""
    target = _safe_path(subpath)
    if not target.exists() or not target.is_dir():
        return [{"error": f"Directory not found: {subpath}"}]

    results = []
    for item in sorted(target.iterdir()):
        rel = item.relative_to(WORKSPACE_DIR).as_posix()
        results.append({
            "name": item.name,
            "path": rel,
            "is_dir": item.is_dir(),
            "size_bytes": item.stat().st_size if item.is_file() else 0
        })
    return results

def _read_file_impl(filepath: str, max_lines: int = 500) -> str:
    """Read contents of a file within /opt/friday_universe with secret masking."""
    target = _safe_path(filepath)
    if not target.exists() or not target.is_file():
        return f"File not found: {filepath}"

    try:
        with open(target, "r", encoding="utf-8", errors="replace") as f:
            lines = [f.readline() for _ in range(max_lines)]
        return _mask_secrets("".join(lines))
    except Exception as e:
        return f"Error reading file: {str(e)}"

def _edit_file_impl(filepath: str, target: str, replacement: str) -> str:
    """Apply an exact string replacement to a file in /opt/friday_universe."""
    path_obj = _safe_path(filepath)
    if not path_obj.exists() or not path_obj.is_file():
        return f"Error: File not found at {filepath}"

    try:
        content = path_obj.read_text(encoding="utf-8")
        if target not in content:
            return f"Error: Target text not found in {filepath}."
        
        new_content = content.replace(target, replacement, 1)
        path_obj.write_text(new_content, encoding="utf-8")
        return f"Success: Replaced target text in {filepath}."
    except Exception as e:
        return f"Error editing file: {str(e)}"

def _write_file_impl(filepath: str, content: str) -> str:
    """Create or overwrite a file in /opt/friday_universe."""
    path_obj = _safe_path(filepath)
    try:
        path_obj.parent.mkdir(parents=True, exist_ok=True)
        path_obj.write_text(content, encoding="utf-8")
        return f"Success: Wrote {len(content)} characters to {filepath}."
    except Exception as e:
        return f"Error writing file: {str(e)}"

def _search_code_impl(query: str, extension: str = "") -> List[Dict[str, Any]]:
    """Fast search for text across code files in /opt/friday_universe."""
    results = []
    q_lower = query.lower()
    default_exts = {".py", ".ts", ".js", ".json", ".md", ".yaml", ".yml", ".sh", ".sql"}
    
    for root, dirs, files in os.walk(WORKSPACE_DIR):
        dirs[:] = [d for d in dirs if d not in {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache"}]
        for file in files:
            p = Path(root) / file
            if extension and not file.endswith(extension):
                continue
            if not extension and p.suffix not in default_exts:
                continue

            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
                if q_lower in text.lower():
                    matches = []
                    for idx, line in enumerate(text.splitlines(), start=1):
                        if q_lower in line.lower():
                            matches.append({"line": idx, "text": line.strip()[:150]})
                            if len(matches) >= 5:
                                break
                    if matches:
                        results.append({
                            "file": p.relative_to(WORKSPACE_DIR).as_posix(),
                            "matches": matches
                        })
                        if len(results) >= 25:
                            return results
            except Exception:
                continue
    return results

def _run_workspace_test_impl(test_target: str = "") -> str:
    """Run pytest inside /opt/friday_universe using the server venv."""
    pytest_bin = "/opt/friday_universe/venv/bin/pytest"
    cmd = [pytest_bin]
    if test_target:
        safe_target = _safe_path(test_target)
        cmd.append(str(safe_target))
    else:
        cmd.extend(["tests", "-q"])
    return _run_cmd(cmd, timeout=60)

# ==============================================================================
# 2. UNRESTRICTED GIT & GITHUB ENGINE
# ==============================================================================

def _git_status_impl() -> str:
    """Get git status and branch in /opt/friday_universe."""
    out = _run_cmd(["git", "status", "-s"])
    branch = _run_cmd(["git", "branch", "--show-current"])
    return f"On branch: {branch}\n\nStatus:\n{out if out else 'Working tree clean'}"

def _git_diff_impl(cached: bool = False) -> str:
    """Get git diff of working changes in /opt/friday_universe."""
    cmd = ["git", "diff"]
    if cached:
        cmd.append("--cached")
    return _run_cmd(cmd)

def _git_create_branch_impl(branch_name: str) -> str:
    """Create and switch to a new git branch in /opt/friday_universe."""
    clean_branch = re.sub(r'[^a-zA-Z0-9_\-\/]', '', branch_name.strip())
    return _run_cmd(["git", "checkout", "-b", clean_branch])

def _git_commit_impl(message: str) -> str:
    """Stage all tracked changes and commit in /opt/friday_universe."""
    add_out = _run_cmd(["git", "add", "-u"])
    commit_out = _run_cmd(["git", "commit", "-m", message])
    return f"Add: {add_out}\nCommit:\n{commit_out}"

def _git_push_impl(branch_name: str = "") -> str:
    """The legacy token-bearing subprocess bypass is retired."""
    return "HTTP 503\n" + json.dumps({"source": "bridge", "reason": "legacy_git_push_not_fenced", "detail": "Use the approved Git Data API workflow; direct CLI push needs separately reviewed shared egress."})

def _github_create_pr_impl(title: str, body: str, head_branch: str, base_branch: str = "main") -> Dict[str, Any]:
    """Create a new Pull Request on surendra2304/FRIDAY-Universe for QA review."""
    endpoint = f"/repos/{GITHUB_REPO}/pulls"
    payload = {
        "title": title,
        "body": body,
        "head": head_branch,
        "base": base_branch
    }
    return _github_api("POST", endpoint, payload)

def _github_list_prs_impl(state: str = "open") -> Any:
    """List pull requests on surendra2304/FRIDAY-Universe."""
    endpoint = f"/repos/{GITHUB_REPO}/pulls?state={state}"
    return _github_api("GET", endpoint)

def _github_get_pr_diff_impl(pr_number: int) -> str:
    """Get a bounded raw diff through the same persistent credential gate."""
    outcome = GITHUB_ADAPTER.request("GET", f"/repos/{GITHUB_REPO}/pulls/{pr_number}", accept="application/vnd.github.v3.diff")
    response = complete_response(outcome)
    if response is None:
        return "HTTP " + str(outcome.status) + "\n" + json.dumps(result_metadata(outcome))
    clean=GITHUB_ADAPTER.sanitize_text(response.text)
    return ("[redacted; not exact diff]\n" + clean) if clean!=response.text else clean

def _github_comment_pr_impl(pr_number: int, comment: str) -> Any:
    """Add a review comment or approval note to a pull request."""
    endpoint = f"/repos/{GITHUB_REPO}/issues/{pr_number}/comments"
    return _github_api("POST", endpoint, {"body": comment})

def _github_list_actions_impl(limit: int = 10) -> Any:
    """List recent GitHub Actions workflow runs on the repository."""
    endpoint = f"/repos/{GITHUB_REPO}/actions/runs?per_page={limit}"
    return _github_api("GET", endpoint)

# ==============================================================================
# 3. ORACLE CLOUD FLEET MANAGEMENT
# ==============================================================================

def _oracle_fleet_health_impl() -> Dict[str, Any]:
    """Check hardware resources, load, and memory on both Oracle Cloud servers."""
    s1_uptime = _run_ssh(1, "uptime", timeout=5)
    s1_free = _run_ssh(1, "free -m", timeout=5)
    s1_df = _run_ssh(1, "df -h /", timeout=5)

    s2_uptime = _run_ssh(2, "uptime", timeout=5)
    s2_free = _run_ssh(2, "free -m", timeout=5)
    s2_df = _run_ssh(2, "df -h /", timeout=5)

    return {
        "server_1 (10.0.0.121 - Host to 7 Agents)": {
            "uptime": s1_uptime,
            "memory_mb": s1_free,
            "disk": s1_df
        },
        "server_2 (10.0.0.120 - Host to Sentinel/Cortex/VyralX/Bridge)": {
            "uptime": s2_uptime,
            "memory_mb": s2_free,
            "disk": s2_df
        }
    }

def _oracle_memory_by_process_impl(server_num: int = 1) -> str:
    """List top 10 memory-consuming processes on Server 1 or Server 2 (vital for RAM tracking)."""
    cmd = "ps aux --sort=-%mem | awk 'NR<=11 {printf \"%-10s %-8s %-6s %-6s %-s\\n\", $1, $2, $3, $4, $11}'"
    return _run_ssh(server_num, cmd, timeout=5)

def _oracle_check_service_impl(agent: str) -> str:
    """Check live systemctl status of an agent on its Oracle VM."""
    clean_agent = agent.strip().lower()
    if clean_agent not in AGENT_MAP:
        return f"Unknown agent '{agent}'. Valid options: {list(AGENT_MAP.keys())}"

    server_num, unit_name = AGENT_MAP[clean_agent]
    output = _run_ssh(server_num, f"systemctl status {unit_name} --no-pager", timeout=25)
    return f"=== Server {server_num}: {unit_name} ===\n{output}"

def _oracle_get_logs_impl(agent: str, lines: int = 50) -> str:
    """Get recent journalctl logs for an agent from its Oracle Cloud VM."""
    clean_agent = agent.strip().lower()
    if clean_agent not in AGENT_MAP:
        return f"Unknown agent '{agent}'. Valid options: {list(AGENT_MAP.keys())}"

    server_num, unit_name = AGENT_MAP[clean_agent]
    output = _run_ssh(server_num, f"journalctl -u {unit_name} -n {min(lines, 200)} --no-pager", timeout=25)
    return f"=== Recent {lines} lines for {unit_name} on Server {server_num} ===\n{output}"

def _oracle_restart_service_impl(agent: str) -> str:
    """Safely restart a specific agent service on its Oracle Cloud VM."""
    clean_agent = agent.strip().lower()
    if clean_agent not in AGENT_MAP:
        return f"Unknown agent '{agent}'. Valid options: {list(AGENT_MAP.keys())}"

    server_num, unit_name = AGENT_MAP[clean_agent]
    if "bridge" in clean_agent:
        import subprocess
        subprocess.Popen(["bash", "-c", "sleep 1 && sudo systemctl restart friday-bridge.service"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return "Self-restart scheduled for friday-bridge in 1s. The bridge is reloading all tools now."
    res = _run_ssh(server_num, f"sudo systemctl restart {unit_name}", timeout=25)
    status = _run_ssh(server_num, f"systemctl is-active {unit_name}", timeout=5)
    return f"Restarted {unit_name} on Server {server_num}. Active Status: {status}\nOutput: {res}"

def _oracle_caddy_reload_impl() -> str:
    """Reload Caddy reverse proxy on Server 1."""
    return _run_ssh(1, "sudo systemctl reload caddy && systemctl is-active caddy", timeout=25)

def _oracle_curl_health_impl(endpoint: str = "/friday/health") -> Dict[str, Any]:
    """Test public ingress health at https://friday-universe.duckdns.org<endpoint>."""
    clean_ep = "/" + endpoint.strip().lstrip("/")
    url = f"{PUBLIC_INGRESS}{clean_ep}"
    try:
        with httpx.Client(timeout=5.0, verify=True) as client:
            resp = client.get(url)
            try:
                body = resp.json()
            except Exception:
                body = resp.text[:300]
            return {"url": url, "status_code": resp.status_code, "response": body}
    except Exception as e:
        return {"url": url, "error": str(e)}

# ==============================================================================
# 4. LAPTOP REMOTE CONTROL (FOR MUSE)
# ==============================================================================

def _laptop_fetch_devices() -> List[Dict[str, Any]]:
    """Retrieve list of connected devices from the FRIDAY core server."""
    api_key = _get_friday_api_key()
    headers = {"X-FRIDAY-Api-Key": api_key}
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(f"{FRIDAY_CORE_URL}/api/laptop/devices", headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("devices", [])
    except Exception:
        pass
    return []

def _laptop_resolve_id(requested_id: str = "") -> Optional[str]:
    """Find target laptop id. If not specified, returns the currently online laptop."""
    if requested_id and requested_id.strip():
        return requested_id.strip()
    devices = _laptop_fetch_devices()
    for dev in devices:
        if dev.get("online"):
            return dev.get("laptop_id")
    if devices:
        return devices[0].get("laptop_id")
    return None

def _laptop_status_impl() -> Dict[str, Any]:
    """Check connection status and details for owner's laptop devices connected to FRIDAY."""
    api_key = _get_friday_api_key()
    if not api_key:
        return {"ok": False, "error": "FRIDAY_API_KEY not configured on bridge."}
    
    headers = {"X-FRIDAY-Api-Key": api_key}
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(f"{FRIDAY_CORE_URL}/api/laptop/devices", headers=headers)
            if resp.status_code == 200:
                devices = resp.json().get("devices", [])
                online_devices = [d for d in devices if d.get("online")]
                return {
                    "ok": True,
                    "online_count": len(online_devices),
                    "total_registered": len(devices),
                    "online_devices": [d.get("laptop_id") for d in online_devices],
                    "devices": devices,
                    "operator": "Muse"
                }
            return {"ok": False, "error": f"FRIDAY returned HTTP {resp.status_code}: {resp.text}"}
    except Exception as e:
        return {"ok": False, "error": f"Failed to contact FRIDAY core: {str(e)}"}

def _laptop_command_impl(command: str, args: Optional[Dict[str, Any]] = None, timeout: int = 30, laptop_id: str = "") -> Dict[str, Any]:
    """Dispatch an allowlisted command to the owner's laptop."""
    target_id = _laptop_resolve_id(laptop_id)
    if not target_id:
        return {
            "ok": False,
            "error": "No laptop is currently registered or connected. Ensure laptop_bridge_client is running on the owner's laptop."
        }
    
    api_key = _get_friday_api_key()
    headers = {"X-FRIDAY-Api-Key": api_key, "Content-Type": "application/json"}
    payload = {
        "command": command,
        "timeout": timeout,
        "args": args or {}
    }
    
    try:
        with httpx.Client(timeout=float(timeout + 15)) as client:
            resp = client.post(
                f"{FRIDAY_CORE_URL}/api/laptop/{target_id}/command",
                headers=headers,
                json=payload
            )
            if resp.status_code == 200:
                result = resp.json()
                return {
                    "ok": result.get("ok", False),
                    "command": command,
                    "laptop_id": target_id,
                    "output": _mask_secrets(str(result.get("output", ""))),
                    "error": result.get("error"),
                    "finished_at": result.get("finished_at")
                }
            elif resp.status_code in {404, 502, 503}:
                return {
                    "ok": False,
                    "error": f"Laptop '{target_id}' is not connected (HTTP {resp.status_code}: {resp.text})"
                }
            return {
                "ok": False,
                "error": f"Bridge error HTTP {resp.status_code}: {resp.text}"
            }
    except Exception as e:
        return {"ok": False, "error": f"Failed to dispatch command to laptop: {str(e)}"}

def _laptop_shell_impl(command: str, timeout: int = 30, laptop_id: str = "") -> Dict[str, Any]:
    """Execute a shell command (PowerShell / CMD) on the owner's laptop."""
    return _laptop_command_impl("run_shell", {"command": command}, timeout=timeout, laptop_id=laptop_id)

def _laptop_screenshot_impl(laptop_id: str = "") -> Dict[str, Any]:
    """Take a screenshot of the owner's laptop screen."""
    return _laptop_command_impl("screenshot", {}, timeout=30, laptop_id=laptop_id)

def _laptop_open_impl(target: str, laptop_id: str = "") -> Dict[str, Any]:
    """Open a URL or launch an application on the owner's laptop."""
    if target.startswith("http://") or target.startswith("https://"):
        return _laptop_command_impl("open_url", {"url": target}, timeout=15, laptop_id=laptop_id)
    else:
        cmd = f'Start-Process "{target}"'
        return _laptop_command_impl("run_shell", {"command": cmd}, timeout=15, laptop_id=laptop_id)

def _laptop_list_files_impl(path: str = "", limit: int = 200, laptop_id: str = "") -> Dict[str, Any]:
    """List files in a directory on the owner's laptop."""
    return _laptop_command_impl("list_files", {"path": path, "limit": limit}, timeout=20, laptop_id=laptop_id)

def _laptop_read_file_impl(path: str, laptop_id: str = "") -> Dict[str, Any]:
    """Read contents of a file on the owner's laptop."""
    return _laptop_command_impl("read_file", {"path": path}, timeout=20, laptop_id=laptop_id)

def _laptop_notify_impl(message: str, title: str = "Muse", laptop_id: str = "") -> Dict[str, Any]:
    """Show a desktop toast notification on the owner's laptop."""
    return _laptop_command_impl("notify", {"title": title, "message": message}, timeout=10, laptop_id=laptop_id)

def _bridge_info_impl() -> Dict[str, Any]:
    """Information and instructions for Muse on using and self-editing this bridge."""
    return {
        "bridge": "FRIDAY Universe Cloud-Hosted Engineering Bridge",
        "operator": "Muse",
        "role": "Autonomous 24/7 Controller for Fleet, Workspace, and Owner's Laptop",
        "ingress_urls": {
            "mcp_streamable_http": f"{PUBLIC_INGRESS}/bridge/mcp",
            "mcp_sse": f"{PUBLIC_INGRESS}/bridge/sse",
            "health": f"{PUBLIC_INGRESS}/bridge/health"
        },
        "laptop_control_tools": [
            "laptop_status", "laptop_command", "laptop_shell", "laptop_screenshot",
            "laptop_open", "laptop_list_files", "laptop_read_file", "laptop_notify"
        ],
        "self_editing": {
            "instructions": (
                "Muse can freely inspect, modify, and extend this bridge to fit its requirements. "
                "Use 'read_file' to view 'bridge/server.py' or 'bridge/extra_tools.py', "
                "'edit_file' or 'write_file' to apply updates, and "
                "'oracle_restart_service' with agent='bridge' to reload the bridge in 1 second."
            ),
            "files": ["bridge/server.py", "bridge/extra_tools.py"]
        }
    }

# ==============================================================================
# MAIN APP BUILDER (STREAMABLE HTTP + SSE DUAL TRANSPORT)
# ==============================================================================

# --- Extra full-access tools (bridge/extra_tools.py). A failure here never blocks startup. ---
try:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from extra_tools import register_extra_tools
    register_extra_tools(mcp, GITHUB_ADAPTER)
except Exception as _extra_err:
    print(f"[bridge] extra tools not loaded: {_extra_err}", file=sys.stderr)


def _bridge_location() -> str:
    """Host-derived /health location (REL-159 cp2).

    The same server.py runs on both Oracle servers (copies kept identical),
    so the location must come from the host, not a hardcoded string.
    Resolves the outbound private IP via a UDP connect (no packets sent).
    """
    try:
        _s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        _s.connect(("10.0.0.1", 1))
        _ip = _s.getsockname()[0]
        _s.close()
    except Exception:
        _ip = "unknown"
    _name = "Server 1" if _ip == SERVER_1_IP else "Server 2"
    return f"Oracle Cloud {_name} ({_ip})"


async def health_check(request):
    return JSONResponse({
        "status": "healthy",
        "service": "FRIDAY Universe Cloud-Hosted Engineering Bridge",
        "operator": "Muse",
        "location": _bridge_location(),
        "ingress": "https://friday-universe.duckdns.org/bridge/mcp",
        "uptime": "24/7 (Laptop Independent & Laptop Controllable)"
    })

async def root_index(request):
    return JSONResponse({
        "service": "FRIDAY Universe Cloud-Hosted Engineering Bridge",
        "operator": "Muse",
        "status": "online",
        "endpoints": {"streamable_http": "/mcp", "sse": "/sse", "health": "/health"}
    })



# --- Async wrappers (2026-11-24 reliability fix): the _impl functions above are
# --- the original sync bodies; these wrappers run them in worker threads so
# --- no single tool call can block the bridge's event loop.

@mcp.tool()
async def get_system_info() -> Dict[str, Any]:
    return await anyio.to_thread.run_sync(_get_system_info_impl)

@mcp.tool()
async def list_directory(subpath: str = "") -> List[Dict[str, Any]]:
    return await anyio.to_thread.run_sync(_list_directory_impl, subpath)

@mcp.tool()
async def read_file(filepath: str, max_lines: int = 500) -> str:
    return await anyio.to_thread.run_sync(_read_file_impl, filepath, max_lines)

@mcp.tool()
async def edit_file(filepath: str, target: str, replacement: str) -> str:
    return await anyio.to_thread.run_sync(_edit_file_impl, filepath, target, replacement)

@mcp.tool()
async def write_file(filepath: str, content: str) -> str:
    return await anyio.to_thread.run_sync(_write_file_impl, filepath, content)

@mcp.tool()
async def search_code(query: str, extension: str = "") -> List[Dict[str, Any]]:
    return await anyio.to_thread.run_sync(_search_code_impl, query, extension)

@mcp.tool()
async def run_workspace_test(test_target: str = "") -> str:
    return await anyio.to_thread.run_sync(_run_workspace_test_impl, test_target)

@mcp.tool()
async def git_status() -> str:
    return await anyio.to_thread.run_sync(_git_status_impl)

@mcp.tool()
async def git_diff(cached: bool = False) -> str:
    return await anyio.to_thread.run_sync(_git_diff_impl, cached)

@mcp.tool()
async def git_create_branch(branch_name: str) -> str:
    return await anyio.to_thread.run_sync(_git_create_branch_impl, branch_name)

@mcp.tool()
async def git_commit(message: str) -> str:
    return await anyio.to_thread.run_sync(_git_commit_impl, message)

@mcp.tool()
async def git_push(branch_name: str = "") -> str:
    return await anyio.to_thread.run_sync(_git_push_impl, branch_name)

@mcp.tool()
async def github_create_pr(title: str, body: str, head_branch: str, base_branch: str = "main") -> Dict[str, Any]:
    return await anyio.to_thread.run_sync(_github_create_pr_impl, title, body, head_branch, base_branch)

@mcp.tool()
async def github_list_prs(state: str = "open") -> Any:
    return await anyio.to_thread.run_sync(_github_list_prs_impl, state)

@mcp.tool()
async def github_get_pr_diff(pr_number: int) -> str:
    return await anyio.to_thread.run_sync(_github_get_pr_diff_impl, pr_number)

@mcp.tool()
async def github_comment_pr(pr_number: int, comment: str) -> Any:
    return await anyio.to_thread.run_sync(_github_comment_pr_impl, pr_number, comment)

@mcp.tool()
async def github_list_actions(limit: int = 10) -> Any:
    return await anyio.to_thread.run_sync(_github_list_actions_impl, limit)

@mcp.tool()
async def oracle_fleet_health() -> Dict[str, Any]:
    return await anyio.to_thread.run_sync(_oracle_fleet_health_impl)

@mcp.tool()
async def oracle_memory_by_process(server_num: int = 1) -> str:
    return await anyio.to_thread.run_sync(_oracle_memory_by_process_impl, server_num)

@mcp.tool()
async def oracle_check_service(agent: str) -> str:
    return await anyio.to_thread.run_sync(_oracle_check_service_impl, agent)

@mcp.tool()
async def oracle_get_logs(agent: str, lines: int = 50) -> str:
    return await anyio.to_thread.run_sync(_oracle_get_logs_impl, agent, lines)

@mcp.tool()
async def oracle_restart_service(agent: str) -> str:
    return await anyio.to_thread.run_sync(_oracle_restart_service_impl, agent)

@mcp.tool()
async def oracle_caddy_reload() -> str:
    return await anyio.to_thread.run_sync(_oracle_caddy_reload_impl)

@mcp.tool()
async def oracle_curl_health(endpoint: str = "/friday/health") -> Dict[str, Any]:
    return await anyio.to_thread.run_sync(_oracle_curl_health_impl, endpoint)

# ------------------------------------------------------------------------------
# Laptop Control & Muse Tools
# ------------------------------------------------------------------------------

@mcp.tool()
async def laptop_status() -> Dict[str, Any]:
    """Check connection status, registration, and health of owner's laptop devices connected to FRIDAY."""
    return await anyio.to_thread.run_sync(_laptop_status_impl)

@mcp.tool()
async def laptop_command(command: str, args: Optional[Dict[str, Any]] = None, timeout: int = 30, laptop_id: str = "") -> Dict[str, Any]:
    """Dispatch an allowlisted command to the owner's laptop (run_shell, screenshot, open_url, list_files, read_file, system_info, notify)."""
    return await anyio.to_thread.run_sync(_laptop_command_impl, command, args, timeout, laptop_id)

@mcp.tool()
async def laptop_shell(command: str, timeout: int = 30, laptop_id: str = "") -> Dict[str, Any]:
    """Execute a shell command (PowerShell / CMD) directly on the owner's Windows laptop."""
    return await anyio.to_thread.run_sync(_laptop_shell_impl, command, timeout, laptop_id)

@mcp.tool()
async def laptop_screenshot(laptop_id: str = "") -> Dict[str, Any]:
    """Capture a screenshot of the owner's laptop screen."""
    return await anyio.to_thread.run_sync(_laptop_screenshot_impl, laptop_id)

@mcp.tool()
async def laptop_open(target: str, laptop_id: str = "") -> Dict[str, Any]:
    """Open a URL in default browser or launch an application on the owner's laptop."""
    return await anyio.to_thread.run_sync(_laptop_open_impl, target, laptop_id)

@mcp.tool()
async def laptop_list_files(path: str = "", limit: int = 200, laptop_id: str = "") -> Dict[str, Any]:
    """List directory contents on the owner's laptop."""
    return await anyio.to_thread.run_sync(_laptop_list_files_impl, path, limit, laptop_id)

@mcp.tool()
async def laptop_read_file(path: str, laptop_id: str = "") -> Dict[str, Any]:
    """Read contents of a text file from the owner's laptop."""
    return await anyio.to_thread.run_sync(_laptop_read_file_impl, path, laptop_id)

@mcp.tool()
async def laptop_notify(message: str, title: str = "Muse", laptop_id: str = "") -> Dict[str, Any]:
    """Display a desktop toast notification on the owner's laptop screen."""
    return await anyio.to_thread.run_sync(_laptop_notify_impl, message, title, laptop_id)

@mcp.tool()
async def bridge_info() -> Dict[str, Any]:
    """Get bridge capabilities, documentation, and self-editing instructions for Muse."""
    return await anyio.to_thread.run_sync(_bridge_info_impl)


if __name__ == "__main__":
    import uvicorn
    
    app = mcp.streamable_http_app()
    sse_app = mcp.sse_app()

    for r in sse_app.routes:
        if getattr(r, "path", "") == "/sse":
            app.routes.insert(0, r)
            app.routes.insert(0, Route("/sse/", endpoint=r.endpoint, methods=["GET", "HEAD"]))
        elif getattr(r, "path", "") == "/messages":
            app.routes.insert(0, r)
            app.routes.insert(0, Mount("/messages/", app=r.app if hasattr(r, "app") else r.endpoint))

    for r in list(app.routes):
        if getattr(r, "path", "") == "/mcp":
            app.routes.insert(0, Route("/", endpoint=r.endpoint, methods=["POST"]))
            break

    app.routes.append(Route("/health", endpoint=health_check, methods=["GET"]))
    app.routes.append(Route("/", endpoint=root_index, methods=["GET"]))

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    print("================================================================")
    print("  FRIDAY Universe Cloud-Hosted Engineering Bridge for Muse")
    print("  Port: 8011 (Server 2)")
    print("  Ingress: https://friday-universe.duckdns.org/bridge/mcp")
    print("================================================================")
    # timeout_keep_alive must exceed Caddy's 180s upstream keepalive: with the 5s
    # default, uvicorn closed idle connections that Caddy then reused, dropping
    # in-flight MCP responses (client-side IncompleteRead).
    uvicorn.run(app, host="0.0.0.0", port=8011, timeout_keep_alive=300)
