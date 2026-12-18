from unittest.mock import Mock

from app.services.youtube_api_discovery import popular_archive_candidates


def test_only_unused_matched_footage_from_source_channel():
    service = Mock()
    service.search.return_value.list.return_value.execute.return_value = {
        "items": [{"id": {"videoId": k}} for k in "abcdefg"]
    }
    service.videos.return_value.list.return_value.execute.return_value = {
        "items": [
            {
                "id": k,
                "snippet": {"channelId": "other" if k == "c" else "source"},
                "statistics": {"viewCount": str(i)},
                "contentDetails": {"duration": "PT2S" if k == "g" else "PT3M"},
            }
            for i, k in enumerate("abcdefg", 1)
        ]
    }
    matches = {k: "asset-" + k for k in "abcdeg"}
    hits = popular_archive_candidates(service, "source", matches, {"e"})
    assert [h["archive_id"] for h in hits] == ["asset-d", "asset-b", "asset-a"]
    assert service.search.return_value.list.call_args.kwargs["order"] == "viewCount"
    assert popular_archive_candidates(service, "source", {}, set()) == []


def test_chart_rejects_old_hits_and_prioritizes_velocity():
    from datetime import datetime, timezone
    from app.services.youtube_api_discovery import chart_opportunities

    service = Mock()
    service.videos.return_value.list.return_value.execute.return_value = {"items": [
        {"id": k, "snippet": {"publishedAt": f"2026-12-{day}T00:00:00Z"},
         "statistics": {"viewCount": views}}
        for k, day, views in [("old", 10, 900000), ("fast", 17, 800), ("slow", 16, 900)]
    ]}
    hits = chart_opportunities(service, "IN", set(), now=datetime(2026, 12, 18, tzinfo=timezone.utc))
    assert [h["video_id"] for h in hits] == ["fast", "slow"]
    assert all(h["rights_review_required"] for h in hits)


def test_active_word_follows_speech(tmp_path):
    from app.services.captions import write_ass

    doc = write_ass([dict(start_seconds=0, end_seconds=2, text="Watch this",
                          words=[dict(word="Watch", start=0), dict(word="this", start=1.25)])],
                    tmp_path / "test.ass", style="CapCutViral").read_text()
    assert doc.count("Dialogue:") == 2
    assert doc.count("0:00:01.25") == 2
    assert "52F1BD&}this" in doc


def test_excerpt_retains_measured_word_offsets(tmp_path):
    from app.services import viral_framing as framing, viral_remix as remix

    source = remix._cues_from_words([
        dict(text="Watch", start=12.1, end=12.5),
        dict(text="this", start=12.7, end=13.0),
    ])
    cues = framing.framed_cues(source, excerpt_start=12, excerpt_seconds=3,
                               hook="", hook_seconds=0, payoff="", payoff_seconds=0)
    doc = remix._write_ass(cues, tmp_path / "cut.ass").read_text()
    assert doc.count("Dialogue:") == 1
    assert r"\t(600,630," in doc
    assert source[0]["words"][1]["start"] == 12.7


def test_source_word_times_survive_to_final_ass(tmp_path):
    from types import SimpleNamespace as Obj
    from app.services import source_analysis, viral_framing, viral_remix

    segment = Obj(text="Wait for it now", start=8, end=11, words=[
        Obj(word=" " + word, start=a, end=b)
        for word, a, b in [("Wait", 8, 8.4), ("for", 9, 9.2),
                           ("it", 9.2, 9.5), ("now", 10, 11)]
    ])
    source = source_analysis.cues_from_segments([segment])
    cues = viral_framing.framed_cues(source, excerpt_start=7, excerpt_seconds=5,
                                     hook="", hook_seconds=0, payoff="", payoff_seconds=0)
    doc = viral_remix._write_ass(cues, tmp_path / "final.ass").read_text()
    assert r"\t(1000,1030," in doc
    assert doc.count("Dialogue:") == 2
    segment.words[1].start = 8.1
    assert "words" not in source_analysis.cues_from_segments([segment])[0]
