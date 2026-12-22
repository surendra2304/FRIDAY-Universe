#!/usr/bin/env python3
"""Offline, no-write release validation and planning for the FRIDAY dashboard."""
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

CANONICAL = "/opt/friday_universe/FRIDAY/ui/out"
RELEASE_ROOT = "/opt/friday-releases"
UNIT = "FRIDAY.service"
MAX_BYTES = 200 * 1024 * 1024
MAX_FILES = 4000

class PreflightError(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise PreflightError(message)

class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.assets = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in {"src", "href"} or not value:
                continue
            url = urlsplit(value)
            if not url.scheme and not url.netloc and url.path.startswith("/friday/_next/"):
                path = unquote(url.path.removeprefix("/friday/"))
                self.assets.add(path)

def safe_path(name):
    path = PurePosixPath(name)
    require(not name.startswith("/") and not re.search(r"[:\\\x00-\x1f]", name), "unsafe archive path")
    require(all(p not in {"", ".", ".."} for p in name.rstrip("/").split("/")), "unsafe archive path")
    require(not any(p.startswith(".") for p in path.parts), "hidden path in UI export")
    require(path.suffix.lower() not in {".pem", ".key", ".env", ".db", ".sqlite", ".zip"}, "unexpected sensitive/archive extension")
    return path.as_posix()

def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def validate(revision, artifact_id, run_id, expected_digest, archive, meta, run):
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "revision must be a full commit SHA")
    require(re.fullmatch(r"[0-9a-f]{64}", expected_digest), "expected digest must be SHA256")
    require(artifact_id > 0 and run_id > 0, "invalid artifact/run ID")
    require(meta.get("id") == artifact_id and meta.get("name") == "friday-ui-export-" + revision, "wrong artifact identity")
    require(meta.get("expired") is False, "artifact expired or expiry status absent")
    require(meta.get("digest") == "sha256:" + expected_digest, "metadata digest mismatch")
    run_link = meta.get("workflow_run") or {}
    require(run_link.get("id") == run_id and run_link.get("head_sha") == revision, "artifact revision or run mismatch")
    require(run.get("id") == run_id and run.get("head_sha") == revision and run.get("event") == "workflow_dispatch", "run identity mismatch")
    require(run.get("status") == "completed" and run.get("conclusion") == "success", "workflow did not complete successfully")
    require((run.get("repository") or {}).get("full_name") == "surendra2304/FRIDAY-Universe", "wrong repository")
    require(run.get("path") == ".github/workflows/voice-startup-regressions.yml", "wrong workflow")
    require(archive.is_file() and not archive.is_symlink(), "archive must be a regular file")
    require(archive.stat().st_size <= MAX_BYTES, "archive exceeds budget")
    require(sha256(archive) == expected_digest, "archive digest mismatch")
    manifest = {}
    seen = set()
    total = 0
    with ZipFile(archive) as z:
        require(len(z.infolist()) <= MAX_FILES, "too many entries")
        for item in z.infolist():
            name = safe_path(item.filename)
            require(name.casefold() not in seen, "duplicate archive path")
            seen.add(name.casefold())
            mode = (item.external_attr >> 16) & 0xffff
            mode_type = stat.S_IFMT(mode)
            require(mode_type in {0, stat.S_IFREG, stat.S_IFDIR}, "non-regular archive entry")
            require(not item.flag_bits & 1, "encrypted entry")
            if item.is_dir():
                continue
            total += item.file_size
            require(total <= MAX_BYTES, "uncompressed budget exceeded")
            data = z.read(item)
            require(len(data) == item.file_size, "archive size mismatch")
            manifest[name] = hashlib.sha256(data).hexdigest()
        require("index.html" in manifest and "404.html" in manifest, "missing export entry pages")
        require(any(x.startswith("_next/static/") and x.endswith(".js") for x in manifest), "missing hashed JS chunks")
        referenced = set()
        for name in manifest:
            if name.endswith(".html"):
                parser = AssetParser()
                parser.feed(z.read(name).decode("utf-8", errors="strict"))
                referenced.update(parser.assets)
        require(referenced, "no /friday/_next asset references")
        require(not (referenced - set(manifest)), "HTML references missing export assets")
    release = f"{RELEASE_ROOT}/{revision}/ui-out"
    return {"mode":"dry-run-only","revision":revision,"artifact_id":artifact_id,"run_id":run_id,
            "archive_sha256":expected_digest,"files":manifest,"asset_count":len(referenced),
            "release_path":release,"canonical_path":CANONICAL,"unit":UNIT,
            "drop_in_path":"/etc/systemd/system/FRIDAY.service.d/99-reviewed-ui-export.conf",
            "drop_in":f"[Service]\nBindReadOnlyPaths={release}:{CANONICAL}\n",
            "requires_approval":["root-owned immutable release installation","FRIDAY.service restart","rollback FRIDAY.service restart if needed"]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--revision", required=True)
    p.add_argument("--artifact-id", required=True, type=int)
    p.add_argument("--run-id", required=True, type=int)
    p.add_argument("--expected-sha256", required=True)
    p.add_argument("--archive", required=True, type=Path)
    p.add_argument("--artifact-metadata", required=True, type=Path)
    p.add_argument("--run-metadata", required=True, type=Path)
    args = p.parse_args()
    try:
        plan = validate(args.revision,args.artifact_id,args.run_id,args.expected_sha256,args.archive,
                        json.loads(args.artifact_metadata.read_text()),json.loads(args.run_metadata.read_text()))
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        print(f"RELEASE REFUSED: {exc}",file=sys.stderr)
        return 2
    print(json.dumps(plan,indent=2,sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
