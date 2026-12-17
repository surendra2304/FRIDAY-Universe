import json
import pytest
from app.services import october_draft as draft


def test_evidence_stress():
    for n in range(1000):
        reports = draft.evidence()
        key = list(reports[0])[n % 5]
        reports[n % 3][key] = str(n)
        with pytest.raises(ValueError):
            draft.storyboard({"reports": reports})
    for reports in ([], draft.evidence()[:2], draft.evidence()[1:] * 2):
        with pytest.raises(ValueError):
            draft.storyboard(reports)


def test_caption_overflow():
    with pytest.raises(ValueError, match="unsafe"):
        draft.frame(0, 0, dict(day=2, lines=["W" * 100]))


def test_real_draft(tmp_path):
    out = tmp_path / "review"
    draft.build(out, {"items": draft.evidence()})
    review = json.loads((out / "review.json").read_text())
    assert review["status"] == "owner_review"
    assert review["publish_allowed"] is False
    assert review["verified_frames"] == 384
    assert review["storyboard"][-1]["sources"] == ["3.12.0", "3.13.0", "3.14.0"]
    for name in ["short.mp4", "pulse.wav", "cover.png"]:
        assert review["sha256"][name] == draft.digest((out / name).read_bytes())
    with pytest.raises(FileExistsError):
        draft.build(out, draft.evidence())
