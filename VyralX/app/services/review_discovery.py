"""Fresh public popularity leads, joined only to review-approved local media.

This is a review-only selection boundary. Observations are supplied by a public
metadata collector, and grants by an independent trusted rights reviewer. A
metadata observation is never a media grant. In particular an indexed Shorts
listing, uploader licence label or high views cannot establish remix rights.
No network, media download, rendering, database, music or publication occurs.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
import re
import stat
import subprocess
from urllib.parse import urlsplit

from app.services.trends import rank_candidates

_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
_HASH = re.compile(r"[a-f0-9]{64}\Z")
_SCOPES = {"youtube_api_statistics", "indexed_channel_statistics"}
_FORMATS = {"verified_short", "other_video", "unverified"}
_MAX_BYTES = 500_000_000
_MAX_INDEX_BYTES = 2_000_000
_INDEX_PATH = re.compile(r"/en/channel/en/(UC[A-Za-z0-9_-]{22})/popular-videos/\Z")



def _https(value: object) -> bool:
    if not isinstance(value, str) or len(value) > 2048:
        return False
    try:
        parsed = urlsplit(value)
        return bool(parsed.scheme == "https" and parsed.hostname
                    and not parsed.username and not parsed.password
                    and parsed.port in (None, 443))
    except ValueError:
        return False



class _PublicIndexParser(HTMLParser):
    """Parse only the public popular-video table, never external detail links."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.table = False
        self.row = None
        self.cell = None
        self.rows = []
        self.title = []
        self.in_title = False
        self.observed = set()

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "h1" and "creatorh1" in attrs.get("class", "").split():
            self.in_title = True
        if tag == "table" and "video-list-table" in attrs.get("class", "").split():
            self.table = True
        if self.table and tag == "tr":
            self.row = []
        if self.row is not None and tag == "td":
            self.cell = {"text": [], "value": attrs.get("data-value"), "href": None}
        if self.cell is not None and tag == "a":
            self.cell["href"] = attrs.get("href")

    def handle_endtag(self, tag):
        if tag == "h1":
            self.in_title = False
        if tag == "td" and self.cell is not None and self.row is not None:
            self.row.append(self.cell)
            self.cell = None
        if tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None
        if tag == "table":
            self.table = False

    def handle_data(self, text):
        if self.in_title:
            self.title.append(text)
        if self.cell is not None:
            self.cell["text"].append(text)
        match = re.fullmatch(r"\s*Last Updated:\s*(\d{4}/\d{2}/\d{2})\s*", text)
        if match:
            self.observed.add(match.group(1).replace("/", "-"))


def observations_from_public_index(html: str, evidence_url: str, *,
                                   trusted_format_proofs: dict[str, dict]) -> list[dict]:
    """Extract bounded public indexed counters from a previously collected page.

    The source is this specific channel-level public table, never its restricted
    video-detail pages. The caller retrieves it lawfully. Do not infer Shorts
    status from duration; a separately reviewed format proof is required.
    """
    if not isinstance(html, str) or len(html.encode("utf-8")) > _MAX_INDEX_BYTES:
        raise ValueError("public index is too large")
    if type(trusted_format_proofs) is not dict or len(trusted_format_proofs) > 500:
        raise ValueError("invalid trusted format proofs")
    u = urlsplit(evidence_url)
    match = _INDEX_PATH.fullmatch(u.path)
    if not _https(evidence_url) or u.hostname != "digitalcreators.jp" or not match or u.query or u.fragment:
        raise ValueError("not an approved public channel index")
    channel = match.group(1)
    p = _PublicIndexParser()
    p.feed(html)
    title = " ".join("".join(p.title).split())
    if not title.endswith(" – Popular Videos") or len(p.observed) != 1 or len(p.rows) > 100:
        raise ValueError("public index structure or observation date changed")
    channel_title = title.removesuffix(" – Popular Videos")
    observed = next(iter(p.observed))
    _date(observed)
    rows = []
    for cells in p.rows:
        if len(cells) != 8:
            continue
        href = cells[1]["href"] or ""
        link = re.fullmatch(r"/en/channel/en/" + re.escape(channel) + r"/videos/([A-Za-z0-9_-]{11})/", href)
        if not link:
            continue
        video_id = link.group(1)
        values = [" ".join("".join(c["text"]).split()) for c in cells]
        uploaded = re.fullmatch(r"(\d{4}/\d{2}/\d{2}) \d{2}:\d{2}", values[2])
        if not uploaded:
            continue
        counters = []
        for c, value in zip(cells[4:7], values[4:7]):
            raw = c["value"]
            if (not isinstance(raw, str) or not re.fullmatch(r"[0-9]{1,13}", raw)
                    or raw != value.replace(",", "")):
                break
            counters.append(int(raw))
        if len(counters) != 3:
            continue
        proof = trusted_format_proofs.get(video_id, {})
        if type(proof) is not dict:
            proof = {}
        rows.append({
            "video_id": video_id, "title": values[1], "channel_title": channel_title,
            "published_on": uploaded.group(1).replace("/", "-"), "observed_on": observed,
            "view_count": counters[0], "like_count": counters[1], "comment_count": counters[2],
            "metric_scope": "indexed_channel_statistics", "evidence_url": evidence_url,
            "video_format": proof.get("video_format", "unverified"),
            "format_evidence_url": proof.get("format_evidence_url"),
        })
    if not rows:
        raise ValueError("no complete public observation rows")
    return rows

def _date(value: object) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("invalid observation date")
    return date.fromisoformat(value)


def _observation(raw: dict, today: date) -> dict:
    video_id = raw.get("video_id")
    if not isinstance(video_id, str) or not _ID.fullmatch(video_id):
        raise ValueError("invalid video ID")
    if raw.get("metric_scope") not in _SCOPES or not _https(raw.get("evidence_url")):
        raise ValueError("missing statistics evidence")
    published, observed = _date(raw.get("published_on")), _date(raw.get("observed_on"))
    if not published <= observed <= today or (today - observed).days > 2:
        raise ValueError("stale, future or inconsistent observation")
    if raw.get("video_format") not in _FORMATS:
        raise ValueError("unverified format label")
    if raw["video_format"] == "verified_short" and not _https(raw.get("format_evidence_url")):
        raise ValueError("missing Short format evidence")
    for key in ("view_count", "like_count", "comment_count"):
        count = raw.get(key)
        if type(count) is not int or not 0 <= count <= 10**12:
            raise ValueError("missing or invalid engagement counter")
    for key in ("title", "channel_title"):
        value = raw.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > 500:
            raise ValueError("missing title/channel")
    return {
        **{k: raw.get(k) for k in (
            "video_id", "title", "channel_title", "published_on", "observed_on",
            "view_count", "like_count", "comment_count", "metric_scope",
            "evidence_url", "video_format", "format_evidence_url")},
        "url": "https://www.youtube.com/watch?v=" + video_id,
        "published_at": raw["published_on"] + "T00:00:00Z",
    }


def review_leads(observations: list[dict], *, today: date) -> dict:
    """Rank fresh, complete public observations, excluding conflicting duplicates.

    Return observation dates and scopes, not a claim of live provider metrics.
    Identical duplicate rows are collapsed; any disagreement for the same ID
    blocks that ID rather than silently selecting more flattering counters.
    """
    if len(observations) > 500:
        raise ValueError("observation batch exceeds 500")
    valid, rejected, blocked = {}, {}, set()
    for position, raw in enumerate(observations):
        video_id = raw.get("video_id") if isinstance(raw, dict) else None
        label = video_id if isinstance(video_id, str) and _ID.fullmatch(video_id) else f"row:{position}"
        try:
            item = _observation(raw, today)
        except (TypeError, ValueError, AttributeError):
            rejected[label] = "invalid_observation"
            blocked.add(label)
            continue
        if label in valid and valid[label] != item:
            rejected[label] = "conflicting_observations"
            blocked.add(label)
        valid[label] = item
    ranked = rank_candidates(
        [valid[key] for key in sorted(valid) if key not in blocked],
        now=datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc),
    )
    return {"leads": ranked, "rejected": rejected, "publication_allowed": False}


def inspect_silent_asset(path: Path, expected_sha256: str) -> bool:
    """Verify exact existing local media and one silent video stream.

    The caller supplies a private review staging file, not an arbitrary URL.
    No audio is stripped or fetched; any audio stream rejects the asset.
    This check is a review observation, not an immutable publish-time snapshot.
    """
    try:
        if not isinstance(expected_sha256, str) or not _HASH.fullmatch(expected_sha256):
            return False
        # Open without following symlinks; probe that same descriptor, not a
        # path that could have been replaced between hash and probe.
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as data:
            identity = os.fstat(fd)
            if not stat.S_ISREG(identity.st_mode) or not 0 < identity.st_size <= _MAX_BYTES:
                return False
            header = data.read(128)
            data.seek(0)
            # Never let generic probe autodetection select a playlist or
            # reference demuxer. Permit only actual MP4/MOV and WebM headers,
            # and explicitly disable MOV external data references.
            if len(header) >= 12 and header[4:8] == b"ftyp":
                demuxer = ["-f", "mov", "-enable_drefs", "0", "-use_absolute_path", "0"]
            elif header[:4] == b"\x1a\x45\xdf\xa3" and b"\x42\x82\x84webm" in header:
                demuxer = ["-f", "matroska"]
            else:
                return False
            digest = hashlib.sha256()
            for chunk in iter(lambda: data.read(1024 * 1024), b""):
                digest.update(chunk)
            if digest.hexdigest() != expected_sha256:
                return False
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                 "-max_alloc", "67108864", *demuxer, "-read_intervals", "%+1",
                 "-count_frames", "-show_streams", "-of", "json", f"/proc/self/fd/{fd}"],
                capture_output=True, text=True, timeout=20, check=True, pass_fds=(fd,),
            )
            streams = json.loads(result.stdout)["streams"]
            after = os.fstat(fd)
            return (len(streams) == 1 and streams[0].get("codec_type") == "video"
                    and int(streams[0].get("nb_read_frames", 0)) > 0
                    and (identity.st_dev, identity.st_ino, identity.st_size, identity.st_mtime_ns, identity.st_ctime_ns)
                    == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return False


def select_silent_preview(ranked: dict, trusted_grants: list[dict]) -> dict:
    """Select an exact existing local visual only from independently reviewed grants.

    Grants are internal trusted-review input, never derived from search results.
    Modern Shorts are preferred by rank; a non-Short is explicitly a fallback,
    not falsely classified as a Short. No rights to publish are inferred.
    """
    if type(ranked) is not dict or type(trusted_grants) is not list \
            or len(trusted_grants) > 500:
        return {"selection": None, "rejected": {},
                "publication_allowed": False, "music_authorized": False}
    leads = ranked.get("leads", [])
    if type(leads) is not list or len(leads) > 500:
        return {"selection": None, "rejected": {},
                "publication_allowed": False, "music_authorized": False}
    rejected = {}
    eligible = []
    for lead in leads:
        if type(lead) is not dict:
            continue
        video_id = lead.get("video_id")
        if not isinstance(video_id, str) or not _ID.fullmatch(video_id):
            continue
        if lead.get("video_format") == "unverified":
            rejected[video_id] = "source_format_unverified"
            continue
        grants = [g for g in trusted_grants
                  if type(g) is dict and g.get("video_id") == video_id]
        if len(grants) != 1:
            rejected[video_id] = "no_unique_independent_grant"
            continue
        grant = grants[0]
        if (grant.get("rights_decision") not in {"public_domain_visuals", "owner_authorized_visuals"}
                or grant.get("scope") != "silent_internal_remix_preview"
                or not _https(grant.get("rights_evidence_url"))
                or not _https(grant.get("asset_provenance_url"))
                or not isinstance(grant.get("credit"), str) or not grant["credit"].strip()
                or not isinstance(grant.get("local_path"), str)
                or not inspect_silent_asset(Path(grant["local_path"]), grant.get("sha256"))):
            rejected[video_id] = "rights_or_exact_silent_asset_unverified"
            continue
        # A lead's platform format does not make a related local asset
        # that exact Short. When a Short is the lead, a trusted independent
        # review must bind the visual source relationship and a match receipt.
        is_short = lead["video_format"] == "verified_short"
        relationship = grant.get("visual_relationship")
        match_receipt = grant.get("visual_match_receipt_sha256")
        if is_short and (
            relationship not in {"shared_visual_excerpt", "reviewed_exact_source"}
            or not isinstance(match_receipt, str) or not _HASH.fullmatch(match_receipt)
        ):
            rejected[video_id] = "short_visual_relationship_unverified"
            continue
        eligible.append({
            "lead": lead,
            "source_sha256": grant["sha256"],
            "asset_provenance_url": grant["asset_provenance_url"],
            "rights_evidence_url": grant["rights_evidence_url"],
            "credit": grant["credit"],
            "mode": "silent_internal_remix_preview",
            "lead_is_verified_short": is_short,
            "asset_is_exact_short_edit": False,
            "visual_relationship": relationship if is_short else "reviewed_other_visual_source",
            "visual_match_receipt_sha256": match_receipt if is_short else None,
        })
    eligible.sort(key=lambda item: not item["lead_is_verified_short"])
    return {"selection": eligible[0] if eligible else None, "rejected": rejected,
            "publication_allowed": False, "music_authorized": False}


def _read_bounded(path: Path) -> str:
    with path.open("rb") as data:
        value = data.read(_MAX_INDEX_BYTES + 1)
    if len(value) > _MAX_INDEX_BYTES:
        raise ValueError("review input too large")
    return value.decode("utf-8")


def main() -> int:
    """Run private review intake from local collector snapshots and trusted grants.

    This CLI is intentionally not an automated public fetch or publication path.
    It never reads API keys or opens remote video; output is evidence JSON only.
    """
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True, type=Path,
                   help="local JSON: index_pages [{path,evidence_url}], format_proofs {id: proof}")
    p.add_argument("--trusted-grants", required=True, type=Path,
                   help="independently reviewed private local grants, not public inputs")
    args = p.parse_args()
    manifest = json.loads(_read_bounded(args.manifest))
    grants = json.loads(_read_bounded(args.trusted_grants))
    if type(manifest) is not dict:
        raise ValueError("invalid bounded review inputs")
    pages = manifest.get("index_pages")
    proofs = manifest.get("format_proofs")
    if not isinstance(pages, list) or not 1 <= len(pages) <= 5 \
            or not isinstance(grants, list) or len(grants) > 500 \
            or type(proofs) is not dict or len(proofs) > 500:
        raise ValueError("invalid bounded review inputs")
    rows = []
    for page in pages:
        if type(page) is not dict \
                or not isinstance(page.get("path"), str) \
                or not isinstance(page.get("evidence_url"), str):
            raise ValueError("invalid bounded review inputs")
        rows.extend(observations_from_public_index(
            _read_bounded(Path(page["path"])), page["evidence_url"],
            trusted_format_proofs=proofs,
        ))
    ranked = review_leads(rows, today=datetime.now(timezone.utc).date())
    print(json.dumps({"ranked": ranked, "review": select_silent_preview(ranked, grants)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
