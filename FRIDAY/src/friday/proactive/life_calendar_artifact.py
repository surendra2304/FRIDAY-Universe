"""Create deterministic synthetic life-calendar artwork in a local directory.

The renderer accepts fixture dates and counters only; it never reads owner
profile data, a device, or a calendar. Delivery is represented separately and
is never attempted by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import hashlib
import os
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class CalendarArtifactResult:
    generated: bool
    replayed: bool
    path: str
    sha256: str
    generation_status: str
    delivery_status: str


def _validated_counts(completed: int, total: int) -> tuple[int, int]:
    if isinstance(completed, bool) or not isinstance(completed, int):
        raise ValueError("completed must be an integer")
    if isinstance(total, bool) or not isinstance(total, int):
        raise ValueError("total must be an integer")
    if total < 1 or total > 1000:
        raise ValueError("total must be between 1 and 1000")
    if completed < 0 or completed > total:
        raise ValueError("completed must be between 0 and total")
    return completed, total


def render_life_calendar_svg(as_of: str, completed: int, total: int) -> bytes:
    """Render a fixture-only SVG; `as_of` must be an ISO local date."""
    try:
        artifact_date = date.fromisoformat(as_of)
    except (TypeError, ValueError) as exc:
        raise ValueError("as_of must be a valid ISO date") from exc
    completed, total = _validated_counts(completed, total)
    columns = 25
    cell = 12
    gap = 4
    rows = (total + columns - 1) // columns
    width = 36 + columns * (cell + gap)
    height = 112 + rows * (cell + gap)
    progress = completed / total
    blocks = []
    for index in range(total):
        x = 18 + (index % columns) * (cell + gap)
        y = 94 + (index // columns) * (cell + gap)
        color = "#b6f36a" if index < completed else "#27312d"
        blocks.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{color}"/>')
    markup = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" '
        f'data-as-of="{artifact_date.isoformat()}" data-completed="{completed}" data-total="{total}">'
        '<title id="title">Synthetic life calendar</title>'
        f'<desc id="desc">Fixture progress: {completed} of {total} units, {progress:.1%}.</desc>'
        '<rect width="100%" height="100%" fill="#111815" rx="16"/>'
        '<text x="18" y="34" fill="#eff7ed" font-family="sans-serif" font-size="16">'
        'SYNTHETIC LIFE CALENDAR</text>'
        f'<text x="18" y="61" fill="#aab8ae" font-family="sans-serif" font-size="12">'
        f'As of {artifact_date.isoformat()} · {completed}/{total} units</text>'
        + "".join(blocks)
        + "</svg>"
    )
    return markup.encode("utf-8")


def create_life_calendar_artifact(
    *, as_of: str, completed: int, total: int, output_dir: str | Path,
    delivery_available: bool | None = None,
) -> CalendarArtifactResult:
    """Write a deterministic SVG atomically; never deliver it externally.

    `delivery_available` is a fixture observation only. Even `True` does not
    mean an artifact was delivered; a real acknowledgement is never inferred.
    """
    payload = render_life_calendar_svg(as_of, completed, total)
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    destination = root / f"life-calendar-{date.fromisoformat(as_of).isoformat()}.svg"
    digest = hashlib.sha256(payload).hexdigest()
    replayed = False

    fd, temporary_name = tempfile.mkstemp(prefix=".life-calendar-", suffix=".tmp", dir=str(root))
    try:
        with os.fdopen(fd, "wb") as temporary:
            temporary.write(payload)
            temporary.flush()
            os.fsync(temporary.fileno())
        try:
            # A same-directory hard link atomically publishes complete bytes
            # without replacing a previous artifact if the date already exists.
            os.link(temporary_name, destination)
        except FileExistsError:
            existing = destination.read_bytes()
            if existing != payload:
                raise ValueError("an artifact for this date already exists with different content")
            replayed = True
    finally:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass

    delivery_status = "unverified"
    if delivery_available is False:
        delivery_status = "unavailable"
    return CalendarArtifactResult(
        generated=True,
        replayed=replayed,
        path=str(destination),
        sha256=digest,
        generation_status="replayed" if replayed else "generated",
        delivery_status=delivery_status,
    )
