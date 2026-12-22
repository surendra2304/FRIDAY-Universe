import hashlib

from app.services import viral_repurposer as remix


def test_discovery_ranks_short_length_leads_without_granting_rights(monkeypatch):
    def discover(query, *, max_results, order):
        assert order == "viewCount"
        return [
            {"video_id": "aaaaaaaaaaa", "duration": "PT1M20S", "view_count": 900},
            {"video_id": "bbbbbbbbbbb", "duration": "", "view_count": 800},
            {"video_id": "ccccccccccc", "duration": "PT23S", "view_count": 100},
            {"video_id": "ddddddddddd", "duration": "PT58S", "view_count": 200},
            {"video_id": "ddddddddddd", "duration": "PT58S", "view_count": 150},
        ]

    monkeypatch.setattr(remix, "discover_youtube_videos", discover)
    items = remix.search_top_viral_shorts(query="science")
    assert [x["video_id"] for x in items] == ["ddddddddddd", "ccccccccccc"]
    assert all(not x["rights_verified"] and not x["format_verified"] for x in items)


def test_source_matches_the_video_not_a_similar_url():
    assert remix.youtube_video_id("https://www.youtube.com/watch?v=ddddddddddd") == "ddddddddddd"
    assert remix.youtube_video_id("https://youtu.be/ddddddddddd") == "ddddddddddd"
    assert remix.youtube_video_id("https://www.youtube.com/shorts/ddddddddddd") == "ddddddddddd"
    assert remix.youtube_video_id("https://www.youtube.com.example/watch?v=ddddddddddd") is None


def test_publish_recheck_refuses_replaced_file(tmp_path):
    clip = tmp_path / "fixture.mp4"
    clip.write_bytes(b"reviewed")
    options = {"remix_source_video_id": "ddddddddddd",
               "remix_render_sha256": hashlib.sha256(b"reviewed").hexdigest()}
    assert remix.remix_file_matches_review(clip, options)
    clip.write_bytes(b"changed")
    assert not remix.remix_file_matches_review(clip, options)
    assert not remix.remix_file_matches_review(clip, {"remix_source_video_id": "ddddddddddd"})
