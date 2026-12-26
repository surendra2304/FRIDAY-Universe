"""TASK-VYR-064: pins for the public-domain source whitelist lane.

Covers the pure/offline surface of ``app.services.pd_whitelist``:
NASA + Wikimedia parsing (licence recorded per item, NASA-centre
credit only), the logo guard, NOAA/USGS catalogue entries (no invented
media URL), the music guard, and the series-pack guard record. All
network is replaced by a fake httpx client serving canned API JSON
shaped like the real NASA images API and Wikimedia Commons API
responses, so no network and no API key are needed.

These pins fail if a non-whitelist source leaks in, a licence stops
being recorded per item, a logo item reaches a pack, a catalogue
entry invents a media URL, or a non-YouTube-Audio-Library music
source passes the guard.
"""
from __future__ import annotations

import httpx
import pytest

from app.services import pd_whitelist
from app.services.discovery import discover_space_science_media
from app.services.pd_whitelist import (
    build_credit,
    build_series_pack,
    discover_pd_media,
    logo_guard,
    nasa_search,
    validate_music_source,
    wikimedia_search,
)

NASA_PAYLOAD = {
    "collection": {
        "items": [
            {
                "href": "https://images-assets.nasa.gov/image/PIA01518/collection.json",
                "data": [
                    {
                        "center": "JPL",
                        "nasa_id": "PIA01518",
                        "title": "Jupiter Plume",
                        "description": "Voyager view of Jupiter.",
                        "keywords": ["Jupiter", "Voyager"],
                        "media_type": "image",
                        "secondary_creator": "NASA/JPL",
                    }
                ],
                "links": [
                    {"href": "https://images-assets.nasa.gov/image/PIA01518/~thumb.jpg", "rel": "preview"},
                    {"href": "https://images-assets.nasa.gov/image/PIA01518/~orig.jpg", "rel": "canonical"},
                ],
            },
            {
                "href": "https://images-assets.nasa.gov/image/LOGO1/collection.json",
                "data": [
                    {
                        "center": "HQ",
                        "nasa_id": "LOGO1",
                        "title": "NASA meatball logo",
                        "description": "The official NASA insignia.",
                        "keywords": ["logo"],
                        "media_type": "image",
                    }
                ],
                "links": [
                    {"href": "https://images-assets.nasa.gov/image/LOGO1/~orig.jpg", "rel": "canonical"},
                ],
            },
            {
                "href": "https://images-assets.nasa.gov/image/PIA09231/collection.json",
                "data": [
                    {
                        "center": "",
                        "nasa_id": "PIA09231",
                        "title": "Jupiter Ahoy!",
                        "description": "New Horizons view.",
                        "keywords": ["Jupiter"],
                        "media_type": "image",
                    }
                ],
                "links": [
                    {"href": "https://images-assets.nasa.gov/image/PIA09231/~orig.jpg", "rel": "canonical"},
                ],
            },
        ]
    }
}

WIKIMEDIA_PAYLOAD = {
    "query": {
        "pages": {
            "1": {
                "title": "File:Jupiter NIRCam.jpg",
                "imageinfo": [
                    {
                        "url": "https://upload.wikimedia.org/wikipedia/commons/2/23/Jupiter.jpg",
                        "descriptionurl": "https://commons.wikimedia.org/wiki/File:Jupiter_NIRCam.jpg",
                        "extmetadata": {
                            "LicenseShortName": {"value": "Public domain"},
                            "Artist": {"value": "NASA's James Webb Space Telescope."},
                        },
                    }
                ],
            },
            "2": {
                "title": "File:Jupiter Fan Art.jpg",
                "imageinfo": [
                    {
                        "url": "https://upload.wikimedia.org/wikipedia/commons/9/99/FanArt.jpg",
                        "descriptionurl": "https://commons.wikimedia.org/wiki/File:Jupiter_Fan_Art.jpg",
                        "extmetadata": {
                            "LicenseShortName": {"value": "CC BY-SA 4.0"},
                            "Artist": {"value": "A fan artist"},
                        },
                    }
                ],
            },
            "3": {
                "title": "File:Moon CC0.png",
                "imageinfo": [
                    {
                        "url": "https://upload.wikimedia.org/wikipedia/commons/3/33/Moon.png",
                        "descriptionurl": "https://commons.wikimedia.org/wiki/File:Moon_CC0.png",
                        "extmetadata": {
                            "LicenseShortName": {"value": "CC0"},
                            "Artist": {"value": "<a href=\"/wiki/User:Astro\">Astro</a>"},
                        },
                    }
                ],
            },
        }
    }
}


class _FakeResponse:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            request = httpx.Request("GET", "https://example.invalid/")
            raise httpx.HTTPStatusError(
                f"HTTP {self.status_code}",
                request=request,
                response=httpx.Response(self.status_code, request=request),
            )

    def json(self):
        return self._payload


class _FakeClient:
    """Fake httpx client: routes by URL, records calls."""

    def __init__(self, payload_by_host):
        self.payload_by_host = payload_by_host
        self.calls = []

    def get(self, url, params=None, headers=None):
        self.calls.append((url, params or {}))
        for host, payload in self.payload_by_host.items():
            if host in url:
                return _FakeResponse(payload)
        return _FakeResponse({}, status=404)

    def close(self):
        pass


def _client():
    return _FakeClient(
        {
            "images-api.nasa.gov": NASA_PAYLOAD,
            "commons.wikimedia.org": WIKIMEDIA_PAYLOAD,
        }
    )


# --- NASA parsing --------------------------------------------------------


def test_nasa_search_records_licence_centre_credit_and_canonical_url():
    items = nasa_search("Jupiter", client=_client())
    assert [i["source_id"] for i in items] == ["PIA01518", "PIA09231"]
    first = items[0]
    assert first["licence"] == "Public Domain (NASA)"
    assert first["credit"] == "Credit: NASA/JPL"
    assert first["media_url"] == "https://images-assets.nasa.gov/image/PIA01518/~orig.jpg"
    assert first["rights_verified"] is True
    assert first["fetch"] == "api"
    # No-centre item credits plain NASA, never secondary_creator.
    assert items[1]["credit"] == "Credit: NASA"


def test_nasa_search_excludes_logo_item():
    items = nasa_search("Jupiter", client=_client())
    assert all("logo" not in i["title"].casefold() for i in items)
    assert "LOGO1" not in {i["source_id"] for i in items}


def test_nasa_search_rejects_empty_query():
    with pytest.raises(ValueError):
        nasa_search("  ", client=_client())


def test_nasa_http_error_surfaces_as_runtime_error():
    client = _FakeClient({"images-api.nasa.gov": NASA_PAYLOAD})
    client.get = lambda url, params=None, headers=None: _FakeResponse({}, status=500)
    with pytest.raises(RuntimeError, match="HTTP 500"):
        nasa_search("Jupiter", client=client)


# --- Wikimedia parsing ---------------------------------------------------


def test_wikimedia_search_keeps_only_cc0_and_public_domain():
    items = wikimedia_search("Jupiter", client=_client())
    assert {i["source_id"] for i in items} == {
        "File:Jupiter NIRCam.jpg",
        "File:Moon CC0.png",
    }
    by_id = {i["source_id"]: i for i in items}
    assert by_id["File:Jupiter NIRCam.jpg"]["licence"] == "Public domain"
    assert by_id["File:Moon CC0.png"]["licence"] == "CC0"
    assert all(i["rights_verified"] for i in items)


def test_wikimedia_credit_strips_artist_html():
    items = wikimedia_search("Jupiter", client=_client())
    moon = next(i for i in items if i["source_id"] == "File:Moon CC0.png")
    assert moon["credit"] == "Credit: Astro via Wikimedia Commons (CC0)"
    assert "<" not in moon["credit"]


def test_wikimedia_search_rejects_empty_query():
    with pytest.raises(ValueError):
        wikimedia_search("", client=_client())


# --- Logo guard ----------------------------------------------------------


@pytest.mark.parametrize(
    "item,expected",
    [
        ({"title": "NASA meatball logo", "description": "", "keywords": []}, False),
        ({"title": "Mission patch", "description": "official insignia", "keywords": []}, False),
        ({"title": "Worm logotype sheet", "description": "", "keywords": []}, False),
        ({"title": "Earthworm in soil", "description": "a worm", "keywords": ["worm"]}, True),
        ({"title": "Jupiter Plume", "description": "Voyager view.", "keywords": ["Jupiter"]}, True),
        ({"title": "NASA seal ceremony", "description": "", "keywords": []}, False),
    ],
)
def test_logo_guard(item, expected):
    ok, reason = logo_guard(item)
    assert ok is expected
    assert (reason is None) is expected


# --- Credits -------------------------------------------------------------


def test_build_credit_per_source():
    assert build_credit("nasa", {"centre": "GSFC"}) == "Credit: NASA/GSFC"
    assert build_credit("nasa", {"centre": ""}) == "Credit: NASA"
    assert build_credit("noaa", {}) == "Credit: NOAA"
    assert build_credit("usgs", {}) == "Credit: U.S. Geological Survey"
    assert (
        build_credit("wikimedia", {"artist": "Astro", "licence": "CC0"})
        == "Credit: Astro via Wikimedia Commons (CC0)"
    )


# --- Catalogue sources ---------------------------------------------------


def test_catalogue_entries_record_licence_and_no_media_url():
    items = discover_pd_media("Jupiter", sources=("noaa", "usgs"), client=_client())
    assert len(items) == 2
    for item in items:
        assert item["media_url"] is None
        assert item["fetch"] == "catalogue"
        assert item["licence"] == "Public Domain (U.S. Government work)"
        assert item["search_url"] and "Jupiter" in item["search_url"]
        assert item["credit"].startswith("Credit: ")
    assert items[0]["source"] == "noaa"
    assert items[1]["source"] == "usgs"


def test_discover_rejects_unknown_source():
    with pytest.raises(ValueError, match="Unknown whitelist source"):
        discover_pd_media("Jupiter", sources=("pexels",), client=_client())


def test_discover_rejects_empty_query():
    with pytest.raises(ValueError):
        discover_pd_media(" ", client=_client())


# --- Music guard ---------------------------------------------------------


@pytest.mark.parametrize(
    "name,expected",
    [
        ("YouTube Audio Library", True),
        ("youtube audio library", True),
        ("Epidemic Sound", False),
        ("Artlist", False),
        ("", False),
    ],
)
def test_validate_music_source(name, expected):
    ok, reason = validate_music_source(name)
    assert ok is expected
    assert (reason is None) is expected


# --- Lane + series pack --------------------------------------------------


def test_discover_pd_media_mixes_api_and_catalogue_with_licence_per_item():
    items = discover_pd_media("Jupiter", max_results=10, client=_client())
    assert items, "lane returned nothing"
    assert {i["source"] for i in items} == {"nasa", "wikimedia", "noaa", "usgs"}
    for item in items:
        assert item["licence"], f"no licence on {item}"
        assert item["credit"].startswith("Credit: ")
        assert item["source"] in pd_whitelist.PD_SOURCES
    assert len(items) <= 10


def test_build_series_pack_guards_and_credits():
    pack = build_series_pack("Jupiter", client=_client())
    assert pack["query"] == "Jupiter"
    assert pack["music_source"] == "YouTube Audio Library"
    assert pack["guards"] == {
        "no_nasa_logos": True,
        "credit_in_description": True,
        "music_source": "YouTube Audio Library",
    }
    assert pack["credits"], "pack carries no credit lines"
    assert all(c.startswith("Credit: ") for c in pack["credits"])
    assert "Credit: NASA/JPL" in pack["credits"]
    assert set(pack["licences"]) == set(pd_whitelist.PD_SOURCES)


def test_discovery_wire_delegates_to_whitelist_lane(monkeypatch):
    seen = {}

    def fake_lane(query, max_results=10):
        seen["query"] = query
        seen["max_results"] = max_results
        return [{"source": "nasa", "licence": "Public Domain (NASA)"}]

    monkeypatch.setattr(pd_whitelist, "discover_pd_media", fake_lane)
    items = discover_space_science_media("Mars", max_results=3)
    assert items == [{"source": "nasa", "licence": "Public Domain (NASA)"}]
    assert seen == {"query": "Mars", "max_results": 3}


def test_review_discovery_observation_integrity():
    from datetime import date
    from app.services.review_discovery import review_leads

    today = date(2026, 12, 26)
    row = {
        "video_id": "abcdefghijk", "title": "Example", "channel_title": "Channel",
        "published_on": "2026-11-22", "observed_on": "2026-12-25",
        "view_count": 1000, "like_count": 50, "comment_count": 4,
        "metric_scope": "indexed_channel_statistics",
        "evidence_url": "https://example.org/channel-statistics",
        "video_format": "verified_short", "format_evidence_url": "https://example.org/shorts",
        "rights_verified": True,
    }
    ranked = review_leads([row, dict(row)], today=today)
    assert len(ranked["leads"]) == 1
    assert ranked["leads"][0]["view_count"] == 1000
    assert ranked["leads"][0]["rights_verified"] is False
    assert ranked["publication_allowed"] is False
    assert not review_leads([row, {**row, "view_count": 9000}], today=today)["leads"]
    for change in (
        {"observed_on": "2026-12-22"}, {"observed_on": "2026-12-27"},
        {"published_on": "2027-01-01"}, {"like_count": None},
        {"view_count": True}, {"comment_count": -1}, {"metric_scope": "unknown"},
        {"format_evidence_url": None}, {"evidence_url": "file:///tmp/secret"},
    ):
        assert not review_leads([{**row, **change}], today=today)["leads"]


def test_review_discovery_real_silent_asset_and_adverse(tmp_path):
    from datetime import date
    import hashlib
    import subprocess
    from app.services.review_discovery import review_leads, select_silent_preview

    silent = tmp_path / "visual.mp4"
    audible = tmp_path / "audio.mp4"
    # Synthetic video and a brief non-musical constant tone are generated only
    # as stream-validation test fixtures, not as media for the channel.
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f",
            "lavfi", "-i", "color=c=navy:s=64x64:r=10:d=1"]
    subprocess.run(base + ["-c:v", "libx264", "-pix_fmt", "yuv420p", str(silent)], check=True)
    subprocess.run(base + ["-f", "lavfi", "-i", "sine=frequency=400:duration=1",
                           "-c:v", "libx264", "-c:a", "aac", "-shortest", str(audible)], check=True)
    row = {
        "video_id": "abcdefghijk", "title": "Example", "channel_title": "Channel",
        "published_on": "2026-11-22", "observed_on": "2026-12-25",
        "view_count": 1000, "like_count": 50, "comment_count": 4,
        "metric_scope": "indexed_channel_statistics",
        "evidence_url": "https://example.org/channel-statistics",
        "video_format": "other_video",
    }
    restricted_short = {**row, "video_id": "abcdefghijz", "view_count": 1_000_000,
                        "like_count": 100_000, "video_format": "verified_short",
                        "format_evidence_url": "https://example.org/shorts"}
    ranked = review_leads([row, restricted_short], today=date(2026, 12, 26))
    grant = {
        "video_id": row["video_id"], "rights_decision": "public_domain_visuals",
        "scope": "silent_internal_remix_preview", "credit": "Example credit",
        "rights_evidence_url": "https://example.org/rights",
        "asset_provenance_url": "https://example.org/visual",
        "local_path": str(silent), "sha256": hashlib.sha256(silent.read_bytes()).hexdigest(),
    }
    assert select_silent_preview(ranked, [])["selection"] is None
    result = select_silent_preview(ranked, [grant])
    assert result["selection"]["lead"]["video_id"] == row["video_id"]
    assert result["selection"]["lead_is_verified_short"] is False
    assert result["selection"]["asset_is_exact_short_edit"] is False
    assert result["selection"]["credit"] == "Example credit"
    assert not result["publication_allowed"] and not result["music_authorized"]
    assert result["rejected"][restricted_short["video_id"]] == "no_unique_independent_grant"
    for change in (
        {"sha256": "0" * 64}, {"credit": ""}, {"scope": "public_upload"},
        {"local_path": str(audible), "sha256": hashlib.sha256(audible.read_bytes()).hexdigest()},
    ):
        assert select_silent_preview(ranked, [{**grant, **change}])["selection"] is None
    # A popular Short plus a local media grant still does not prove the
    # local visual was actually part of that Short.
    short_grant = {**grant, "video_id": restricted_short["video_id"]}
    held = select_silent_preview(ranked, [grant, short_grant])
    assert held["selection"]["lead"]["video_id"] == row["video_id"]
    assert held["rejected"][restricted_short["video_id"]] == "short_visual_relationship_unverified"
    linked_short = {**short_grant, "visual_relationship": "shared_visual_excerpt",
                    "visual_match_receipt_sha256": "a" * 64}
    chosen = select_silent_preview(ranked, [grant, linked_short])["selection"]
    assert chosen["lead"]["video_id"] == restricted_short["video_id"]
    assert chosen["lead_is_verified_short"] is True
    assert chosen["asset_is_exact_short_edit"] is False
    assert chosen["visual_relationship"] == "shared_visual_excerpt"
    assert chosen["visual_match_receipt_sha256"] == "a" * 64
    assert select_silent_preview(ranked, [grant, grant])["selection"] is None
    link = tmp_path / "link.mp4"
    link.symlink_to(silent)
    assert select_silent_preview(ranked, [{**grant, "local_path": str(link)}])["selection"] is None


def test_review_discovery_rejects_container_references(tmp_path, monkeypatch):
    import hashlib
    from app.services import review_discovery

    calls = []
    def forbidden_probe(*args, **kwargs):
        calls.append(args)
        raise AssertionError("a reference format reached ffprobe")

    monkeypatch.setattr(review_discovery.subprocess, "run", forbidden_probe)
    for payload in (
        b"#EXTM3U\nhttps://example.org/stream.mp4\n",
        b"ffconcat version 1.0\nfile /tmp/reference.mp4\n",
        b"<!doctype html><video src='https://example.org/stream.mp4'>",
        b"\x1a\x45\xdf\xa3not-a-webm-header",
    ):
        path = tmp_path / "not-a-video.mp4"
        path.write_bytes(payload)
        assert not review_discovery.inspect_silent_asset(path, hashlib.sha256(payload).hexdigest())
    assert calls == []


def test_review_discovery_rejects_malformed_allowed_container(tmp_path):
    import hashlib
    from app.services.review_discovery import inspect_silent_asset

    # ftyp magic alone does not establish a real decodable video.
    payload = b"\x00\x00\x00\x14ftypisom\x00\x00\x00\x00isom"
    path = tmp_path / "malformed.mp4"
    path.write_bytes(payload)
    assert not inspect_silent_asset(path, hashlib.sha256(payload).hexdigest())


def test_review_discovery_index_reader_and_cli(tmp_path, monkeypatch, capsys):
    from datetime import datetime, timezone
    import json
    import sys
    from app.services.review_discovery import observations_from_public_index, main

    channel = "UC" + "x" * 22
    url = f"https://digitalcreators.jp/en/channel/en/{channel}/popular-videos/"
    today = datetime.now(timezone.utc).date().isoformat().replace("-", "/")
    def row(video_id, visible_views="5,000", data_views="5000"):
        return f"""
        <tr><td><a href="/en/channel/en/{channel}/videos/{video_id}/"><img></a></td>
        <td><a href="/en/channel/en/{channel}/videos/{video_id}/">A &amp; B</a></td>
        <td>2025/01/01 12:00</td><td>00:00:30</td>
        <td data-value="{data_views}">{visible_views}</td>
        <td data-value="50">50</td><td data-value="0">0</td><td>1%</td></tr>"""
    def page(rows):
        return f'<h1 class="creatorh1"> Example – Popular Videos </h1><span>Last Updated: {today}</span><table class="video-list-table"><tbody>{rows}</tbody></table>'
    html = page(row("abcdefghijk") + row("abcdefghijz", "6,000"))
    proof = {"abcdefghijk":{"video_format":"verified_short","format_evidence_url":"https://example.org/short"}}
    rows = observations_from_public_index(html, url, trusted_format_proofs=proof)
    assert len(rows) == 1
    assert rows[0]["title"] == "A & B" and rows[0]["view_count"] == 5000
    assert rows[0]["comment_count"] == 0 and rows[0]["video_format"] == "verified_short"
    no_proof = observations_from_public_index(page(row("abcdefghijk")), url, trusted_format_proofs={})
    assert no_proof[0]["video_format"] == "unverified"  # 30s does not prove a Short
    for invalid_url in ("https://example.org" + url.split("digitalcreators.jp")[1], url.replace("popular-videos", "videos")):
        with pytest.raises(ValueError, match="approved public channel index"):
            observations_from_public_index(html, invalid_url, trusted_format_proofs=proof)
    index = tmp_path / "index.html"
    index.write_text(html, encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"index_pages":[{"path":str(index),"evidence_url":url}],"format_proofs":proof}))
    grants = tmp_path / "grants.json"
    grants.write_text("[]")
    monkeypatch.setattr(sys, "argv", ["review_discovery", "--manifest", str(manifest), "--trusted-grants", str(grants)])
    assert main() == 0
    result = json.loads(capsys.readouterr().out)
    assert len(result["ranked"]["leads"]) == 1
    assert result["review"]["selection"] is None
    assert result["review"]["publication_allowed"] is False


def test_x12_review_discovery_malformed_shapes_fail_closed(tmp_path, monkeypatch):
    # Regression (PR #4953 NEEDS): malformed manifest/page/grant
    # shapes tracebacked raw instead of typed fail-closed refusal.
    import json
    import sys
    from app.services.review_discovery import (
        main, observations_from_public_index, select_silent_preview)

    # Malformed ranked/grants: typed refusal, no selection.
    for ranked, grants in (
            (None, []), ([], []), ({"leads": "x"}, []),
            ({"leads": [None, "x", {"video_id": 1}]}, []),
            ({"leads": [{"video_id": "abcdefghijk",
                         "video_format": "verified_short"}]},
             [None, "x", {"video_id": "abcdefghijk"}]),
            ({"leads": []}, "not-a-list")):
        result = select_silent_preview(ranked, grants)
        assert result["selection"] is None
        assert result["publication_allowed"] is False
    # Malformed proofs container: typed ValueError.
    with pytest.raises(ValueError, match="invalid trusted format proofs"):
        observations_from_public_index(
            "<html></html>",
            "https://digitalcreators.jp/en/channel/en/"
            + "UC" + "x" * 22 + "/popular-videos/",
            trusted_format_proofs=[])
    # Malformed manifest/page shapes via CLI: typed ValueError.
    grants = tmp_path / "grants.json"
    grants.write_text("[]")
    for manifest_body in (
            "[]", "{}", '{"index_pages": [[]], "format_proofs": {}}',
            '{"index_pages": [{"path": 1}], "format_proofs": {}}',
            '{"index_pages": [{"path": "x", "evidence_url": "y"}],'
            ' "format_proofs": []}'):
        manifest = tmp_path / "manifest.json"
        manifest.write_text(manifest_body)
        monkeypatch.setattr(sys, "argv", [
            "review_discovery", "--manifest", str(manifest),
            "--trusted-grants", str(grants)])
        with pytest.raises(ValueError, match="invalid bounded review inputs"):
            main()
