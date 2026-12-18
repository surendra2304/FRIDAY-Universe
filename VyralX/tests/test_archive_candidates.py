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
