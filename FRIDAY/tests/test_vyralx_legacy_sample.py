"""Actual configured typed reader over mock transport; no provider/media/DB."""
import copy
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest

from friday.agent import specialist_result_reads as reads


def row(v, l, c, tier):
    return {"youtube_video_id": "private-video-id", "publish_job_id": 7,
            "title": "PRIVATE TITLE MUST NOT ESCAPE", "view_count": v,
            "like_count": l, "comment_count": c,
            "engagement_rate": round(min(100.0, (l+c)/v*100), 2) if v else 0.0,
            "performance_tier": tier}


def legacy():
    # Repeated IDs intentional: row count is not distinct-video count.
    return {"total_videos_tracked": 2, "total_views": 120, "total_likes": 7,
            "total_comments": 1, "aggregate_engagement_rate": 6.67,
            "cohorts": {"breakout": 0, "strong": 1, "healthy": 1, "underperforming": 0},
            "top_performers": [row(100, 6, 1, "strong"), row(20, 1, 0, "healthy")],
            "bottom_performers": []}


async def via_reader(payload, *, allowed=True, key="fixture-peer-key", channel=None, latest=False):
    calls = []
    real = httpx.AsyncClient
    def handler(req):
        calls.append((req.method, req.url.path))
        assert req.url.host == "vyralx.invalid"
        if key:
            assert req.headers["X-API-Key"] == key
        if req.url.path == "/api/analytics/summary":
            return httpx.Response(200, json=payload)
        if req.url.path == "/api/analytics/channel-current" and channel:
            return httpx.Response(200, json=channel)
        return httpx.Response(404, json={})
    fleet = SimpleNamespace(vyralx_url="https://vyralx.invalid", vyralx_key=key)
    with patch.object(reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
        result = await reads.reply_single_read(fleet, "vyralx", allowed, include_latest=latest)
    return result, calls


@pytest.mark.asyncio
async def test_verified_legacy_sample_returns_only_partial_scope():
    result, calls = await via_reader(legacy())
    assert result["metadata"]["partial_evidence"] is True
    assert result["metadata"]["specialist_result_confirmed"] is False
    text = result["reply"]
    assert "2 metric row(s)" in text and "120 sampled views" in text
    assert "7 sampled likes" in text and "6.67% sampled engagement" in text
    assert "Rows may repeat videos" in text and "freshness, channel ownership" in text
    assert "live channel-wide totals are unknown" in text
    assert "Current YouTube channel statistics unavailable" in text
    assert "PRIVATE TITLE" not in text and "private-video-id" not in text
    assert sorted(calls) == sorted([("GET","/api/analytics/summary"),("GET","/api/analytics/channel-current")])


@pytest.mark.asyncio
@pytest.mark.parametrize("change", [
    {"total_videos_tracked":True}, {"total_videos_tracked":101},
    {"total_views":-1}, {"total_likes":1.0}, {"total_comments":False},
    {"aggregate_engagement_rate":6.66}, {"aggregate_engagement_rate":1000},
    {"aggregate_engagement_rate":True}, {"total_views":121},
    {"source":"stored_video_metrics"}, {"checked_at":"2026-12-25T14:00:00Z"},
    {"channel_totals_verified":True}, {"cohorts":{"breakout":0,"strong":0,"healthy":2,"underperforming":0}},
    {"top_performers":[]}, {"bottom_performers":[row(20,1,0,"healthy")]},
])
async def test_malformed_or_mixed_legacy_never_becomes_partial(change):
    data = legacy(); data.update(change)
    result, calls = await via_reader(data)
    assert result["metadata"]["partial_evidence"] is False
    assert result["metadata"]["specialist_result_confirmed"] is False
    assert "sampled views" not in result["reply"]
    assert len(calls)==2 and all(method=="GET" for method,_ in calls)


@pytest.mark.asyncio
async def test_legacy_row_contradiction_and_missing_owner_credential():
    bad = legacy(); bad["top_performers"][0]["like_count"] = 9
    result,_ = await via_reader(bad)
    assert not result["metadata"]["partial_evidence"]
    result,_ = await via_reader(legacy(),key="")
    assert not result["metadata"]["partial_evidence"]
    result,calls = await via_reader(legacy(),allowed=False)
    assert not result["metadata"].get("partial_evidence", False)
    assert calls==[]


@pytest.mark.asyncio
async def test_legacy_zero_without_claiming_zero_channel_or_latest_short():
    data=legacy()
    data.update(total_videos_tracked=0,total_views=0,total_likes=0,total_comments=0,
                aggregate_engagement_rate=0.0,cohorts=dict.fromkeys(data["cohorts"],0),top_performers=[])
    result,calls=await via_reader(data,latest=True)
    assert result["metadata"]["partial_evidence"] is True
    assert "0 metric row(s)" in result["reply"] and "live channel-wide totals are unknown" in result["reply"]
    assert "Most recent published Short specifically: unavailable" in result["reply"]
    assert len(calls)==3 and all(method=="GET" for method,_ in calls)


@pytest.mark.asyncio
async def test_typed_contract_preserved_and_legacy_always_partial_even_when_channel_current():
    now=datetime.now(timezone.utc).isoformat()
    channel={"status":"ok","source":"youtube_data_api_v3","channel_basis":"configured_channel",
             "owner_identity_verified":False,"checked_at":now,"public_video_count":9,
             "channel_view_count":1000,"subscriber_count":3,"subscriber_count_hidden":False}
    data={"source":"stored_video_metrics","scope":"latest_snapshot_per_distinct_tracked_video_id",
          "channel_totals_verified":False,"channel_totals":None,"checked_at":now,"data_status":"ok",
          "latest_row_limit":100,"total_videos_tracked":2,"total_views":120,"total_likes":7,
          "total_comments":1,"observation_start":now,"observation_end":now}
    valid,_=await via_reader(data,channel=channel)
    assert valid["metadata"]["specialist_result_confirmed"] is True
    assert "distinct tracked video(s)" in valid["reply"]
    partial,_=await via_reader(legacy(),channel=channel)
    assert partial["metadata"]["partial_evidence"] is True
    assert partial["metadata"]["specialist_result_confirmed"] is False
    assert "sampled views" in partial["reply"] and "channel views" in partial["reply"]
    stale=copy.deepcopy(data);stale["checked_at"]="2020-01-01T00:00:00Z"
    result,_=await via_reader(stale,channel=channel)
    assert result["metadata"]["partial_evidence"] is True and "sampled views" not in result["reply"] and "Stored performance unavailable" in result["reply"]

    unavailable,_=await via_reader(stale)
    assert unavailable["metadata"]["partial_evidence"] is False
    assert "sampled views" not in unavailable["reply"]
