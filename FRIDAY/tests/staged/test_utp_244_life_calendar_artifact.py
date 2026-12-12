"""UTP-244 synthetic local calendar artifact; no device or delivery access."""
from __future__ import annotations

from pathlib import Path

import pytest

from friday.proactive.life_calendar_artifact import (
    create_life_calendar_artifact,
    render_life_calendar_svg,
)


def test_two_fixture_dates_render_distinct_artifacts_while_sink_is_unavailable(tmp_path):
    first = create_life_calendar_artifact(
        as_of="2026-12-10", completed=100, total=400, output_dir=tmp_path,
        delivery_available=False,
    )
    second = create_life_calendar_artifact(
        as_of="2026-12-11", completed=101, total=400, output_dir=tmp_path,
        delivery_available=False,
    )
    assert first.generated and second.generated
    assert first.delivery_status == second.delivery_status == "unavailable"
    assert first.path != second.path
    assert first.sha256 != second.sha256
    assert Path(first.path).read_bytes().startswith(b"<svg")
    assert b'data-as-of="2026-12-11"' in Path(second.path).read_bytes()
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "life-calendar-2026-12-10.svg", "life-calendar-2026-12-11.svg"
    ]


def test_replay_is_idempotent_and_does_not_replace_completed_bytes(tmp_path):
    original = create_life_calendar_artifact(
        as_of="2026-12-11", completed=101, total=400, output_dir=tmp_path,
    )
    original_bytes = Path(original.path).read_bytes()
    replay = create_life_calendar_artifact(
        as_of="2026-12-11", completed=101, total=400, output_dir=tmp_path,
    )
    assert replay.replayed is True
    assert replay.generation_status == "replayed"
    assert replay.sha256 == original.sha256
    assert Path(original.path).read_bytes() == original_bytes
    assert len(list(tmp_path.iterdir())) == 1

    with pytest.raises(ValueError, match="different content"):
        create_life_calendar_artifact(
            as_of="2026-12-11", completed=102, total=400, output_dir=tmp_path,
        )
    assert Path(original.path).read_bytes() == original_bytes


def test_invalid_fixture_inputs_are_rejected_before_artifact_creation(tmp_path):
    with pytest.raises(ValueError, match="valid ISO date"):
        render_life_calendar_svg("not-a-date", 1, 10)
    with pytest.raises(ValueError, match="between 0 and total"):
        create_life_calendar_artifact(
            as_of="2026-12-11", completed=11, total=10, output_dir=tmp_path,
        )
    assert list(tmp_path.iterdir()) == []


def test_available_destination_is_still_not_reported_as_delivered(tmp_path):
    result = create_life_calendar_artifact(
        as_of="2026-12-11", completed=101, total=400, output_dir=tmp_path,
        delivery_available=True,
    )
    assert result.generated is True
    assert result.delivery_status == "unverified"
