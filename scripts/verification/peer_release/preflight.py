"""Read-only peer endpoint release planner. No SSH, restart, or write API."""
import argparse
import hashlib
import json
import os
import stat
import subprocess
import time
from pathlib import Path

ALLOWLIST = json.loads(Path(__file__).with_name("manifest.json").read_text())
MANIFEST = None
MAX_AGE_SECONDS = 300

class Blocked(ValueError):
    pass

def demand(condition, reason):
    if not condition:
        raise Blocked(reason)

def configure_policy(private):
    """Overlay independently safeguarded metadata; revision/file allowlist remains fixed."""
    global MANIFEST
    demand(set(private) == {"host", "agents"}, "private policy fields missing or extra")
    demand(isinstance(private["host"], str) and bool(private["host"]), "private host missing")
    demand(isinstance(private["agents"], dict) and set(private["agents"]) == set(ALLOWLIST["agents"]),
           "private agent scope mismatch")
    required = {"root", "unit", "venv", "python", "dropins", "route", "upstream", "preserve", "packages"}
    for name, cfg in private["agents"].items():
        demand(set(cfg) == required, "private peer metadata missing or extra: " + name)
        demand(isinstance(cfg["preserve"], dict) and bool(cfg["preserve"]), "private preserve map required")
        demand(isinstance(cfg["packages"], dict) and bool(cfg["packages"]), "private package map required")
    MANIFEST = {"integrated_revision": ALLOWLIST["integrated_revision"], "host": private["host"],
                "agents": {name: {**cfg, **ALLOWLIST["agents"][name]}
                           for name, cfg in private["agents"].items()}}

def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()

def match_map(actual, expected, label):
    demand(isinstance(actual, dict) and actual == expected, label + " missing, extra or drifted")

def git_read(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=15, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}).stdout

def candidate_snapshot(agent, root):
    cfg = MANIFEST["agents"][agent]
    head = git_read(root, "rev-parse", "HEAD").decode().strip()
    demand(head in (MANIFEST["integrated_revision"], cfg["revision"]), "unreviewed candidate revision")
    demand(not git_read(root, "status", "--porcelain", "--untracked-files=all"), "dirty candidate checkout")
    files = {}
    for target in cfg["files"]:
        path = agent + "/" + target
        tree = git_read(root, "ls-tree", head, "--", path).decode().split()
        demand(len(tree) == 4 and tree[0:2] == ["100644", "blob"] and tree[3] == path,
               "candidate source not regular file: " + target)
        data = git_read(root, "show", head + ":" + path)
        files[target] = git_blob(data)
    return {"head": head, "files": files, "clean": True}

def validate_live(agent, live, *, now=None, ready_required=True):
    cfg = MANIFEST["agents"][agent]
    now = time.time() if now is None else now
    captured = live.get("captured_at")
    demand(type(captured) in (int, float) and 0 <= now - captured <= MAX_AGE_SECONDS,
           "snapshot stale or timestamp invalid")
    expected = {
        "host": MANIFEST["host"], "root": cfg["root"], "unit": cfg["unit"],
        "venv": cfg["venv"], "python": cfg["python"], "dropins": cfg["dropins"],
        "root_directory": "", "root_image": "", "bind_paths": [],
        "bind_read_only_paths": [], "route": cfg["route"], "upstream": cfg["upstream"],
        "tree_kind": "plain_source"}
    for key, value in expected.items():
        demand(live.get(key) == value, "live metadata drift: " + key)
    allowed_states = {"active"} if ready_required else {"active", "failed", "inactive"}
    demand(live.get("active_state") in allowed_states, "unexpected unit state")
    demand(type(live.get("pid")) is int and (live["pid"] > 0 if live["active_state"] == "active" else live["pid"] == 0), "invalid live PID")
    if ready_required:
        demand(live.get("liveness_status") == 200, "liveness not confirmed")
        demand(live.get("readiness_status") == 200, "readiness not confirmed")
    demand(live.get("path_types_checked") is True, "regular file/no symlink checks not attested")
    demand(live.get("writers_quiesced") is True, "concurrent writers not excluded")
    match_map(live.get("preserve"), cfg["preserve"], "preserved manifest/dependency hashes")
    match_map(live.get("packages"), cfg["packages"], "observed runtime package versions")
    return cfg

def build_plan(agent, candidate, live, *, now=None):
    cfg = validate_live(agent, live, now=now)
    old = {p: row["before"] for p, row in cfg["files"].items()}
    new = {p: row["after"] for p, row in cfg["files"].items()}
    demand(candidate.get("head") in (cfg["revision"], MANIFEST["integrated_revision"])
           and candidate.get("clean") is True, "candidate unreviewed or dirty")
    match_map(candidate.get("files"), new, "candidate source blobs")
    match_map(live.get("files"), old, "live preimages")
    return {"mode": "dry-run-only", "unit": cfg["unit"], "pid": live["pid"],
            "source_revision": candidate["head"],
            "backup": old, "expected_postimages": new,
            "actions": [{"path": p, "operation": "create" if old[p] is None else "replace", 
                         "before": old[p], "after": new[p]} for p in sorted(old)],
            "restart_performed": False, "whole_tree_clean_verified": False}

def backup_snapshot(agent, root):
    """Read fixed backup paths only, reject symlink/special file traversal."""
    demand(root.is_absolute() and root.resolve() == root and root.is_dir(),
           "backup root must be an absolute, non-symlink directory")
    cfg = MANIFEST["agents"][agent]
    result = {}
    for target, row in cfg["files"].items():
        path = root
        parts = Path(target).parts
        for part in parts[:-1]:
            path /= part
            demand(not path.is_symlink(), "backup parent symlink")
            if not path.exists():
                break
            demand(path.is_dir(), "backup parent not directory")
        path = root / target
        if row["before"] is None:
            demand(not path.exists() and not path.is_symlink(), "unexpected backup for created file")
            result[target] = None
        else:
            demand(not path.is_symlink() and path.is_file(), "missing or unsafe backup file")
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                demand(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "backup not regular")
                data = stream.read(16 * 1024 * 1024 + 1)
            demand(len(data) <= 16 * 1024 * 1024, "backup too large")
            result[target] = git_blob(data)
    return result

def rollback_plan(agent, live, backups, *, now=None):
    cfg = validate_live(agent, live, now=now, ready_required=False)
    old = {p: row["before"] for p, row in cfg["files"].items()}
    new = {p: row["after"] for p, row in cfg["files"].items()}
    match_map(live.get("files"), new, "live postimages; rollback refuses drift")
    match_map(backups, old, "verified backup blobs/absence")
    return {"mode": "rollback-dry-run-only", "unit": cfg["unit"], "pid": live["pid"],
            "actions": [{"path": p, "operation": "remove" if old[p] is None else "restore",
                         "before": new[p], "after": old[p]} for p in sorted(old)],
            "restart_performed": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=ALLOWLIST["agents"])
    parser.add_argument("--snapshot", required=True, type=Path)
    parser.add_argument("--private-policy", required=True, type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--candidate-root", type=Path)
    group.add_argument("--rollback-backups", type=Path, help="absolute offline backup directory")
    args = parser.parse_args()
    try:
        configure_policy(json.loads(args.private_policy.read_text()))
        live = json.loads(args.snapshot.read_text())
        if args.candidate_root:
            plan = build_plan(args.agent, candidate_snapshot(args.agent, args.candidate_root), live)
        else:
            plan = rollback_plan(args.agent, live, backup_snapshot(args.agent, args.rollback_backups))
    except (Blocked, KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"mode": "blocked", "reason": str(exc) if isinstance(exc, Blocked) else type(exc).__name__}))
        return 2
    print(json.dumps(plan, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
